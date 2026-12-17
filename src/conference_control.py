import os
import json
import time
import socket
import threading
import re
from itertools import count
import KSR as KSR

try:
    import fcntl
except ImportError:
    fcntl = None  # Fallback no Windows durante testes locais

ALLOWED_USER_DOMAIN = os.getenv("SIP_DOMAIN", "acme.operador")
CONFERENCE_DOMAIN = "acme.operator"

COMMON_ROOM = "sip:common@acme.operator"
TEAM_ROOM = "sip:team@acme.operator"
LEADER_AOR = "sip:leadear@acme.operador"
VALIDATE_PIN_URI = "sip:validar@acme.operador"
VALID_PIN = "0000"

STATE_FILE = "/tmp/conference_control_rooms.json"

# Fallback em memória para ambientes sem /tmp (ex.: Windows pytest)
_memory_rooms = {
    "common": {
        "open": True,
        "participants": []
    },
    "team": {
        "open": False,
        "leader": None,
        "participants": [],
        "pending": {}
    },
    "validated_pins": [],
    "metrics": {
        "completed_conferences": 0,
        "failed_conference_attempts": 0
    }
}

room_lock = threading.Lock()


def mod_init():
    KSR.info("===== ConferenceControl 2.0: mod_init\n")
    return kamailio()


class kamailio:
    def __init__(self):
        KSR.info("===== ConferenceControl 2.0: __init__\n")
        self._ensure_state_file()

    def child_init(self, rank):
        KSR.info(f"===== ConferenceControl 2.0: child_init({rank})\n")
        return 0

    # ------------------------------------------------------------------
    # Persistência de estado entre processos Kamailio sem alterar app.cfg
    # ------------------------------------------------------------------
    def _default_state(self):
        return {
            "common": {"open": True, "participants": []},
            "team": {"open": False, "leader": None, "participants": [], "pending": {}},
            "validated_pins": [],
            "metrics": {
                "completed_conferences": 0,
                "failed_conference_attempts": 0
            }
        }

    def _ensure_state_file(self):
        if fcntl is None:
            return
        try:
            if not os.path.exists(STATE_FILE):
                with open(STATE_FILE, "w", encoding="utf-8") as f:
                    json.dump(self._default_state(), f)
        except Exception as exc:
            KSR.warn(f"Aviso ao inicializar ficheiro de estado: {exc}\n")

    def _with_rooms(self, mutator_fn):
        """
        Executa mutator_fn(state) de forma atómica entre threads e processos Kamailio.
        mutator_fn deve devolver (save_changes: bool, result).
        """
        global _memory_rooms
        with room_lock:
            if fcntl is not None:
                try:
                    self._ensure_state_file()
                    with open(STATE_FILE, "r+", encoding="utf-8") as f:
                        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
                        try:
                            content = f.read().strip()
                            state = json.loads(content) if content else self._default_state()
                            # Garantir chaves novas caso o ficheiro já exista de execução anterior
                            state.setdefault("validated_pins", [])
                            state.setdefault("metrics", {
                                "completed_conferences": 0,
                                "failed_conference_attempts": 0
                            })
                            changed, result = mutator_fn(state)
                            if changed:
                                f.seek(0)
                                f.truncate()
                                json.dump(state, f)
                                f.flush()
                            return result
                        finally:
                            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
                except Exception as exc:
                    KSR.warn(f"Fallback para estado em memória: {exc}\n")

            changed, result = mutator_fn(_memory_rooms)
            return result

    # ------------------------------------------------------------------
    # Utilitários SIP
    # ------------------------------------------------------------------
    def _normalize_uri(self, uri):
        """Extrai sip:user@domain limpo sem display name, < > ou parâmetros."""
        if not uri:
            return ""
        clean = str(uri).strip()
        if "<" in clean and ">" in clean:
            clean = clean.split("<", 1)[1].split(">", 1)[0]
        if ";" in clean:
            clean = clean.split(";", 1)[0]
        return clean.strip().lower()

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

    def _send_message(self, destination, message):
        """
        Envia um SIP MESSAGE sem exigir módulos extra no app.cfg:
        - Usa KSR.uac.uac_req_send() se o módulo uac estiver carregado;
        - Caso contrário, injeta o SIP MESSAGE via loopback UDP (127.0.0.1:5060)
          para que o próprio Kamailio o encaminhe ao destinatário registado.
        """
        if hasattr(KSR, "uac") and hasattr(KSR.uac, "uac_req_send"):
            try:
                KSR.pv.sets("$uac_req(method)", "MESSAGE")
                KSR.pv.sets("$uac_req(ruri)", destination)
                KSR.pv.sets("$uac_req(furi)", TEAM_ROOM)
                KSR.pv.sets("$uac_req(turi)", destination)
                KSR.pv.sets("$uac_req(hdrs)", "Content-Type: text/plain\r\n")
                KSR.pv.sets("$uac_req(body)", message)
                rc = KSR.uac.uac_req_send()
                KSR.info(f"SIP MESSAGE enviado via UAC para {destination} (rc={rc})\n")
                return rc >= 0
            except Exception as exc:
                KSR.warn(f"Falha no UAC, a usar fallback UDP: {exc}\n")

        try:
            call_id = f"cc-msg-{int(time.time() * 1000)}@conference.local"
            body_bytes = message.encode("utf-8")
            sip_pkt = (
                f"MESSAGE {destination} SIP/2.0\r\n"
                f"Via: SIP/2.0/UDP 127.0.0.1:5060;branch=z9hG4bK-{int(time.time() * 1000000)}\r\n"
                f"Max-Forwards: 70\r\n"
                f"From: <{TEAM_ROOM}>;tag=cc-{int(time.time())}\r\n"
                f"To: <{destination}>\r\n"
                f"Call-ID: {call_id}\r\n"
                f"CSeq: 1 MESSAGE\r\n"
                f"Content-Type: text/plain\r\n"
                f"Content-Length: {len(body_bytes)}\r\n\r\n"
            ).encode("utf-8") + body_bytes

            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.sendto(sip_pkt, ("127.0.0.1", 5060))

            KSR.info(f"SIP MESSAGE injetado via UDP para {destination}\n")
            return True
        except Exception as exc:
            KSR.err(f"Erro ao enviar SIP MESSAGE para {destination}: {exc}\n")
            return False

    def _get_user(self, uri):
        clean = self._normalize_uri(uri)
        return clean.split(":")[-1].split("@")[0]

    def _is_leader(self, uri):
        return self._normalize_uri(uri) == self._normalize_uri(LEADER_AOR)

    def _is_authorized_user(self, from_uri, from_domain):
        """
        Verifica se o utilizador pertence a acme.operador OU validou o PIN 0000
        via SIP MESSAGE para sip:validar@acme.operador (conforme Secção 2 do enunciado).
        """
        if from_domain == ALLOWED_USER_DOMAIN:
            return True

        def check(state):
            return False, (from_uri in state.get("validated_pins", []))

        return self._with_rooms(check)

    # ------------------------------------------------------------------
    # Rota Principal SIP
    # ------------------------------------------------------------------
    def ksr_request_route(self, msg):
        method = msg.Method
        from_uri = self._normalize_uri(KSR.pv.get("$fu"))
        to_uri = self._normalize_uri(KSR.pv.get("$tu"))
        ruri = self._normalize_uri(KSR.pv.get("$ru"))
        from_domain = (KSR.pv.get("$fd") or "").lower()
        to_domain = (KSR.pv.get("$td") or "").lower()

        KSR.info(f"[{method}] From={from_uri} To={to_uri} R-URI={ruri}\n")

        # 0. Encaminhar SIP MESSAGE interno gerado pela sala de equipa (From: sip:team@acme.operator)
        if method == "MESSAGE" and from_uri == TEAM_ROOM:
            if KSR.registrar.lookup("location") == 1:
                KSR.tm.t_relay()
            else:
                KSR.sl.send_reply(404, "Not Found")
            return 1

        # 0.1 Validação alternativa por PIN via SIP MESSAGE para sip:validar@acme.operador
        if method == "MESSAGE" and (to_uri == VALIDATE_PIN_URI or ruri == VALIDATE_PIN_URI):
            body = str(KSR.pv.get("$rb") or "").strip()
            return self._handle_pin_validation(from_uri, body)

        # 1. Bloquear qualquer utilizador não autorizado (fora de acme.operador e sem PIN validado)
        if not self._is_authorized_user(from_uri, from_domain):
            KSR.info(f"Acesso não autorizado: {from_uri} (domínio={from_domain})\n")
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

        # 4. Entrada nas salas de conferência (INVITE)
        if method == "INVITE":
            target = ruri if ruri in (COMMON_ROOM, TEAM_ROOM) else to_uri

            if target == COMMON_ROOM:
                return self._join_common_room(from_uri)

            if target == TEAM_ROOM:
                return self._join_team_room(from_uri)

            if to_domain == CONFERENCE_DOMAIN:
                self._increment_metric("failed_conference_attempts")
                KSR.sl.send_reply(404, "Not Found - Unknown Conference Room")
                return 1

            # Chamadas ponto-a-ponto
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
            target = ruri if ruri in (COMMON_ROOM, TEAM_ROOM) else to_uri

            if target == COMMON_ROOM:
                if method == "BYE":
                    self._leave_common_room(from_uri)
                    KSR.sl.send_reply(200, "Left Common Room")
                return 1

            if target == TEAM_ROOM:
                if method == "BYE":
                    if not self._leave_team_room(from_uri):
                        KSR.sl.send_reply(403, "Leader Must Be Last To Leave")
                        return 1
                    KSR.sl.send_reply(200, "Left Team Room")
                return 1

            if method == "CANCEL":
                if KSR.tm.t_check_trans() > 0:
                    KSR.tm.t_relay()
                return 1

            if KSR.rr.loose_route() != 1:
                KSR.registrar.lookup("location")

            KSR.tm.t_relay()
            return 1

        # 6. Mensagens SIP de controlo (MESSAGE e INFO para decisão do líder)
        if method in ("MESSAGE", "INFO"):
            body = str(KSR.pv.get("$rb") or "").strip()
            dtmf_match = re.search(r"signal\s*=\s*([#*])", body, re.IGNORECASE)
            if dtmf_match:
                body = dtmf_match.group(1)

            if self._is_leader(from_uri) and (to_uri == TEAM_ROOM or ruri == TEAM_ROOM or body in ("#", "*")):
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

    # ------------------------------------------------------------------
    # Validação PIN e Métricas
    # ------------------------------------------------------------------
    def _handle_pin_validation(self, from_uri, pin_body):
        if pin_body == VALID_PIN:
            def mutate(state):
                pins = state.setdefault("validated_pins", [])
                if from_uri not in pins:
                    pins.append(from_uri)
                    return True, True
                return False, True

            self._with_rooms(mutate)
            KSR.info(f"PIN validado com sucesso para {from_uri}\n")
            KSR.sl.send_reply(200, "OK - PIN Validated")
            return 1

        KSR.info(f"PIN inválido recebido de {from_uri}\n")
        KSR.sl.send_reply(403, "Forbidden - Invalid PIN")
        return 1

    def _increment_metric(self, metric_name):
        def mutate(state):
            metrics = state.setdefault("metrics", {
                "completed_conferences": 0,
                "failed_conference_attempts": 0
            })
            metrics[metric_name] = int(metrics.get(metric_name, 0)) + 1
            return True, metrics[metric_name]

        self._with_rooms(mutate)

    # ------------------------------------------------------------------
    # Lógica das Salas
    # ------------------------------------------------------------------
    def _add_reply_contact(self, uri):
        if hasattr(KSR, "hdr") and hasattr(KSR.hdr, "append_to_reply"):
            KSR.hdr.append_to_reply(f"Contact: <{uri}>\r\n")
        else:
            KSR.warn("KSR.hdr.append_to_reply não disponível neste ambiente\n")

    def _add_reply_sdp(self):
        if hasattr(KSR, "textops") and hasattr(KSR.textops, "set_reply_body"):
            media_ip = KSR.pv.get("$Ri") or "172.21.0.2"
            sdp = (
                "v=0\r\n"
                f"o=- 0 0 IN IP4 {media_ip}\r\n"
                "s=ConferenceControl\r\n"
                f"c=IN IP4 {media_ip}\r\n"
                "t=0 0\r\n"
                "m=audio 40000 RTP/AVP 0\r\n"
                "a=rtpmap:0 PCMU/8000\r\n"
                "a=inactive\r\n"
            )
            KSR.textops.set_reply_body(sdp, "application/sdp")
        else:
            KSR.warn("KSR.textops.set_reply_body não disponível neste ambiente\n")

    def _join_common_room(self, from_uri):
        """Adiciona um utilizador à sala comum."""
        def mutate(state):
            participants = state["common"]["participants"]
            if from_uri not in participants:
                participants.append(from_uri)
                return True, len(participants)
            return False, len(participants)

        total = self._with_rooms(mutate)
        KSR.info(f"Utilizador {from_uri} entrou na sala comum. Total={total}\n")
        self._add_reply_contact(COMMON_ROOM)
        self._add_reply_sdp()
        KSR.sl.send_reply(200, "Joined Common Room")
        return 1

    def _leave_common_room(self, from_uri):
        """Remove um utilizador da sala comum."""
        def mutate(state):
            participants = state["common"]["participants"]
            was_in = from_uri in participants
            if was_in:
                participants.remove(from_uri)
                # Quando o último participante sai da sala comum, contabiliza conferência concluída
                if len(participants) == 0:
                    metrics = state.setdefault("metrics", {
                        "completed_conferences": 0,
                        "failed_conference_attempts": 0
                    })
                    metrics["completed_conferences"] = int(metrics.get("completed_conferences", 0)) + 1
                return True, len(participants)
            return False, len(participants)

        remaining = self._with_rooms(mutate)
        KSR.info(f"Utilizador {from_uri} saiu da sala comum. Restantes={remaining}\n")
        return True

    def _join_team_room(self, from_uri):
        """Gere a entrada na sala de equipa."""
        def mutate(state):
            team = state["team"]

            if self._is_leader(from_uri):
                if not team["open"]:
                    team["open"] = True
                    team["leader"] = from_uri
                    if from_uri not in team["participants"]:
                        team["participants"].append(from_uri)
                    return True, ("OPENED", None)
                return False, ("ALREADY_OPEN", None)

            if not team["open"]:
                # Tentativa falhada porque o serviço/sala está indisponível (480)
                metrics = state.setdefault("metrics", {
                    "completed_conferences": 0,
                    "failed_conference_attempts": 0
                })
                metrics["failed_conference_attempts"] = int(metrics.get("failed_conference_attempts", 0)) + 1
                return True, ("CLOSED", None)

            team["pending"][from_uri] = time.time()
            return True, ("PENDING", from_uri)

        status, target_user = self._with_rooms(mutate)

        if status == "OPENED":
            KSR.info("Sala de equipa aberta pelo líder\n")
            self._add_reply_contact(TEAM_ROOM)
            self._add_reply_sdp()
            KSR.sl.send_reply(200, "Team Room Opened")
            return 1

        if status == "ALREADY_OPEN":
            self._add_reply_contact(TEAM_ROOM)
            self._add_reply_sdp()
            KSR.sl.send_reply(200, "Leader Already In Team Room")
            return 1

        if status == "CLOSED":
            KSR.sl.send_reply(480, "Team Room Not Available")
            return 1

        self._send_message(
            LEADER_AOR,
            f"Pedido de entrada na sala de equipa: {target_user}\n"
            "Responde com # para aceitar ou * para rejeitar."
        )

        KSR.info(f"Pedido de entrada enviado ao líder: {target_user}\n")
        self._add_reply_contact(TEAM_ROOM)
        self._add_reply_sdp()
        KSR.sl.send_reply(202, "Access Request Sent To Leader")
        return 1
    def _handle_team_decision(self, from_uri, message):
        """Processa a decisão do líder sobre um pedido de entrada."""
        if not self._is_leader(from_uri):
            KSR.sl.send_reply(403, "Only Leader Can Decide")
            return 1

        message = message.strip()

        def mutate(state):
            team = state["team"]
            if not team["pending"]:
                return False, ("NO_PENDING", None)

            user = next(iter(team["pending"]))

            if message == "#":
                if user not in team["participants"]:
                    team["participants"].append(user)
                del team["pending"][user]
                return True, ("APPROVED", user)

            if message == "*":
                del team["pending"][user]
                # Rejeição funcional pelo líder (não incrementa failed_conference_attempts)
                return True, ("REJECTED", user)

            return False, ("INVALID", None)

        outcome, user = self._with_rooms(mutate)

        if outcome == "NO_PENDING":
            KSR.sl.send_reply(404, "No Pending Requests")
            return 1

        if outcome == "INVALID":
            KSR.sl.send_reply(400, "Invalid Decision")
            return 1

        self._send_message(user, f"TEAM_ROOM_{outcome}")
        KSR.info(f"Pedido de {user}: {outcome}\n")
        KSR.sl.send_reply(200, outcome)
        return 1

    def _leave_team_room(self, from_uri):
        """
        Gere a saída da sala de equipa.
        O líder só pode sair quando for o último participante.
        """
        def mutate(state):
            team = state["team"]

            if from_uri not in team["participants"]:
                return False, "NOT_IN_ROOM"

            if self._is_leader(from_uri):
                if len(team["participants"]) > 1:
                    return False, "LEADER_BLOCKED"

                team["open"] = False
                team["leader"] = None
                team["participants"] = []
                team["pending"] = {}
                # Conferência de equipa encerrada com sucesso
                metrics = state.setdefault("metrics", {
                    "completed_conferences": 0,
                    "failed_conference_attempts": 0
                })
                metrics["completed_conferences"] = int(metrics.get("completed_conferences", 0)) + 1
                return True, "TEAM_CLOSED"

            team["participants"].remove(from_uri)
            return True, "USER_LEFT"

        outcome = self._with_rooms(mutate)

        if outcome == "LEADER_BLOCKED":
            return False

        if outcome == "TEAM_CLOSED":
            KSR.info("Sala de equipa encerrada pelo líder\n")
        elif outcome == "USER_LEFT":
            KSR.info(f"Utilizador saiu da sala de equipa: {from_uri}\n")

        return True
