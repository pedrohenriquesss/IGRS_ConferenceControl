import os
import KSR as KSR
import time
import threading
from itertools import count
import re

ALLOWED_USER_DOMAIN = os.getenv("SIP_DOMAIN", "acme.operador")
CONFERENCE_DOMAIN = "acme.operator"

COMMON_ROOM = "sip:common@acme.operator"
TEAM_ROOM = "sip:team@acme.operator"
LEADER_AOR = "sip:leadear@acme.operador"

# estado das salas
rooms = {
    "common": {
        "open": True,
        "participants": set()
    },
    "team": {
        "open": False,
        "leader": None,
        "participants": set(),
        "pending": {}
    }
}

room_lock = threading.Lock()

def mod_init():
    KSR.info("===== ConferenceControl 2.0: mod_init\n")
    return kamailio()

class kamailio:
    def __init__(self):
        KSR.info("===== ConferenceControl 2.0: __init__\n")

    def child_init(self, rank):
        KSR.info(f"===== ConferenceControl 2.0: child_init({rank})\n")
        return 0

    def _is_deregister(self):
        default_expiry = str(KSR.hdr.get("Expires") or "").strip()
        contact_headers = []
        for index in count():
            contact = KSR.hdr.get_idx("Contact", index)
            if contact is None:
                break
            contact_headers.append(contact.strip())
        if not contact_headers:
            return False

        # Ignore delimiters inside quoted values and bracketed contact URIs.
        contact_hdr = ",".join(contact_headers)
        contact_values = re.sub(r'"(?:\\.|[^"\\])*"|<[^<>]*>', "x", contact_hdr)
        contacts = contact_values.split(",")
        if any(not contact.strip() for contact in contacts):
            return False
        if any(contact.strip().startswith("*") for contact in contacts):
            return contact_values == "*" and default_expiry == "0"

        # Mixed updates go through save() without the deregistration-only check.
        for contact in contacts:
            expires = re.search(r";\s*expires\s*=\s*([^;\s]+)\s*(?=;|$)", contact, re.IGNORECASE)
            expiry = expires.group(1) if expires else default_expiry
            if re.fullmatch(r"0+", expiry) is None:
                return False
        return True

    def ksr_request_route(self, msg):
        method = msg.Method
        from_uri = KSR.pv.get("$fu") or ""
        to_uri = KSR.pv.get("$tu") or ""
        from_domain = KSR.pv.get("$fd") or ""
        to_domain = KSR.pv.get("$td") or ""

        KSR.info(f"[{method}] From={from_uri} To={to_uri} R-URI={KSR.pv.get('$ru')}\n")

        # 1. Bloquear qualquer utilizador fora de acme.operador
        if from_domain != ALLOWED_USER_DOMAIN:
            KSR.info(f"Domínio não autorizado: {from_domain}\n")
            KSR.sl.send_reply(403, "Forbidden - Domain Not Allowed")
            return 1

        # 2. Responder a mensagens OPTIONS dos terminais Twinkle
        if method == "OPTIONS":
            KSR.sl.send_reply(200, "OK")
            return 1

        # 3. Registo (REGISTER) e Deregisto (Expires: 0)
        if method == "REGISTER":
            if to_domain != ALLOWED_USER_DOMAIN:
                KSR.sl.send_reply(403, "Forbidden - Invalid Registrar Domain")
                return 1

            if self._is_deregister():
                orig_ru = KSR.pv.get("$ru")
                KSR.pv.sets("$ru", to_uri)
                is_registered = KSR.registrar.registered("location")
                KSR.pv.sets("$ru", orig_ru)

                if is_registered != 1:
                    KSR.info(f"Deregisto falhou (não registado): {to_uri}\n")
                    KSR.sl.send_reply(404, "Not Found")
                    return 1

                KSR.registrar.save("location", 0)
                KSR.info(f"Utilizador desregistado: {to_uri}\n")
                return 1

            KSR.registrar.save("location", 0)
            KSR.info(f"Utilizador registado: {to_uri}\n")
            return 1

        # 3.1 Entrada nas salas de conferência
        if method == "INVITE":

            if to_uri.lower() == COMMON_ROOM.lower():
                return self._join_common_room(from_uri)

            if to_uri.lower() == TEAM_ROOM.lower():
                return self._join_team_room(from_uri)

        # 4. Chamadas ponto-a-ponto (INVITE)
        if method == "INVITE":
            if to_domain == CONFERENCE_DOMAIN:
                KSR.sl.send_reply(501, "Conference Rooms Not Implemented Yet")
                return 1

            if to_domain != ALLOWED_USER_DOMAIN:
                KSR.sl.send_reply(403, "Forbidden - Target Domain Not Allowed")
                return 1

            if KSR.registrar.lookup("location") == 1:
                KSR.rr.record_route()
                KSR.tm.t_on_failure("ksr_failure_route_INVITE")
                KSR.tm.t_relay()
                return 1
            else:
                KSR.info(f"Destinatário não registado: {to_uri}\n")
                KSR.sl.send_reply(404, "Not Found")
                return 1

        # 5. Mensagens de controlo da chamada (ACK, BYE, CANCEL)
        if method in ("ACK", "BYE", "CANCEL"):

            if method == "BYE":
                self._leave_team_room(from_uri)

            if KSR.rr.loose_route() != 1:
                KSR.registrar.lookup("location")

            KSR.tm.t_relay()
            return 1

        # 6. Mensagens SIP de controlo
        if method == "MESSAGE":
            body = str(KSR.pv.get("$rb") or "").strip()

            if from_uri.lower() == LEADER_AOR.lower():
                return self._handle_team_decision(from_uri, body)

            KSR.sl.send_reply(200, "Message Received")
            return 1

        KSR.sl.send_reply(405, "Method Not Allowed")
        return 1

    def ksr_reply_route(self, msg):
        KSR.info(f"===== Reply SIP: status={KSR.pv.get('$rs')}\n")
        return 1

    def ksr_onsend_route(self, msg):
        return 1

    def ksr_failure_route_INVITE(self, msg):
        KSR.info(f"===== Falha no INVITE: status={KSR.pv.get('$T_reply_code')}\n")
        return 1

    def _send_message(self, destination, message):
        """
        Envia uma mensagem SIP MESSAGE.
        """
        KSR.pv.sets("$ru", destination)
        KSR.pv.sets("$du", destination)
        KSR.pv.sets("$var(message)", message)

        KSR.uac.uac_send(
            "MESSAGE",
            destination,
            "ConferenceControl",
            "text/plain",
            message
        )

    def _get_user(self, uri):
        """
        Obtém o identificador do utilizador a partir do SIP URI.
        """
        return uri.split(":")[-1].split("@")[0]

    def _is_leader(self, uri):
        return uri.lower() == LEADER_AOR.lower()

    def _join_common_room(self, from_uri):
        """
        Adiciona um utilizador à sala comum.
        """
        with room_lock:
            rooms["common"]["participants"].add(from_uri)

        KSR.info(f"Utilizador {from_uri} entrou na sala comum\n")
        KSR.sl.send_reply(200, "Joined Common Room")
        return 1

    def _join_team_room(self, from_uri):
        """
        Gere a entrada na sala de equipa.
        """
        with room_lock:
            team = rooms["team"]

            # O líder abre a sala
            if self._is_leader(from_uri):
                if not team["open"]:
                    team["open"] = True
                    team["leader"] = from_uri
                    team["participants"].add(from_uri)

                    KSR.info("Sala de equipa aberta pelo líder\n")
                    KSR.sl.send_reply(200, "Team Room Opened")
                    return 1

                KSR.sl.send_reply(200, "Leader Already In Team Room")
                return 1

            # A sala ainda não foi aberta
            if not team["open"]:
                KSR.sl.send_reply(480, "Team Room Not Available")
                return 1

            # Registar pedido de entrada
            team["pending"][from_uri] = time.time()

        self._send_message(
            LEADER_AOR,
            f"Pedido de entrada na sala de equipa: {from_uri}\n"
            "Responde com # para aceitar ou * para rejeitar."
        )

        KSR.info(f"Pedido de entrada enviado ao líder: {from_uri}\n")
        KSR.sl.send_reply(202, "Access Request Sent To Leader")
        return 1

    def _handle_team_decision(self, from_uri, message):
        """
        Processa a decisão do líder sobre um pedido de entrada.
        """
        if not self._is_leader(from_uri):
            KSR.sl.send_reply(403, "Only Leader Can Decide")
            return 1

        message = message.strip()

        with room_lock:
            team = rooms["team"]

            if not team["pending"]:
                KSR.sl.send_reply(404, "No Pending Requests")
                return 1

            if message == "#":
                user = next(iter(team["pending"]))
                team["participants"].add(user)
                del team["pending"][user]
                decision = "APPROVED"

            elif message == "*":
                user = next(iter(team["pending"]))
                del team["pending"][user]
                decision = "REJECTED"

            else:
                KSR.sl.send_reply(400, "Invalid Decision")
                return 1

        self._send_message(
            user,
            f"TEAM_ROOM_{decision}"
        )

        KSR.info(f"Pedido de {user}: {decision}\n")
        KSR.sl.send_reply(200, decision)
        return 1

    def _leave_team_room(self, from_uri):
        """
        Gere a saída da sala de equipa.
        O líder só pode sair quando for o último participante.
        """
        with room_lock:
            team = rooms["team"]

            if from_uri not in team["participants"]:
                KSR.sl.send_reply(404, "User Not In Team Room")
                return 1

            if self._is_leader(from_uri):
                if len(team["participants"]) > 1:
                    KSR.sl.send_reply(
                        403,
                        "Leader Must Be Last To Leave"
                    )
                    return 1

                team["open"] = False
                team["leader"] = None
                team["participants"].clear()
                team["pending"].clear()

                KSR.info("Sala de equipa encerrada pelo líder\n")
                KSR.sl.send_reply(200, "Team Room Closed")
                return 1

            team["participants"].remove(from_uri)

        KSR.info(f"Utilizador saiu da sala de equipa: {from_uri}\n")
        KSR.sl.send_reply(200, "Left Team Room")