from itertools import count
import os
import re
import KSR as KSR

ALLOWED_USER_DOMAIN = os.getenv("SIP_DOMAIN", "acme.operador")
CONFERENCE_DOMAIN = "acme.operator"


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
            if KSR.rr.loose_route() != 1:
                KSR.registrar.lookup("location")
            KSR.tm.t_relay()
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