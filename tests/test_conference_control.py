import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


SOURCE = Path(__file__).resolve().parents[1] / "src" / "conference_control.py"


class SipRoutingTests(unittest.TestCase):
    def setUp(self):
        self.ksr = Mock()
        self.headers = {}
        self.values = {
            "$fd": "acme.operador",
            "$td": "acme.operador",
            "$fu": "sip:alice@acme.operador",
            "$tu": "sip:bob@acme.operador",
            "$ru": "sip:acme.operador",
        }
        self.ksr.hdr.get.side_effect = self.headers.get
        self.ksr.hdr.get_idx.side_effect = lambda name, index: (
            self.headers.get(name) if index == 0 else None
        )
        self.ksr.pv.get.side_effect = self.values.get
        with patch.dict("sys.modules", {"KSR": self.ksr}):
            with patch.dict("os.environ", {"SIP_DOMAIN": "acme.operador"}):
                module = runpy.run_path(str(SOURCE))
        self.router = module["kamailio"]()

    def route(self, method):
        self.assertEqual(self.router.ksr_request_route(SimpleNamespace(Method=method)), 1)

    def test_register_saves_contact(self):
        self.headers["Contact"] = "<sip:bob@172.21.0.3:5090>;expires=3600"
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_register_with_positive_expiry_starting_with_zero(self):
        self.headers["Contact"] = "<sip:bob@172.21.0.3:5090>;expires=0360"
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_contact_expiration_overrides_expires_header(self):
        self.headers.update({
            "Contact": "<sip:bob@172.21.0.3:5090>;expires=3600",
            "Expires": "0",
        })
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_contact_uri_and_display_name_do_not_set_expiry(self):
        self.headers["Contact"] = '"Bob;expires=0;ext" <sip:bob@host;expires=0;transport=udp>'
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_mixed_contact_expirations_go_to_registrar(self):
        self.headers["Contact"] = "<sip:bob@host1>;expires=0, <sip:bob@host2>;expires=3600"
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_mixed_expirations_in_separate_contact_headers(self):
        self.ksr.hdr.get_idx.side_effect = [
            "<sip:bob@host1>;expires=0", "<sip:bob@host2>;expires=3600", None
        ]
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_register_without_contact_queries_registrar(self):
        self.headers["Expires"] = "0"
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_not_called()
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_wildcard_with_zero_expiration_deregisters(self):
        self.headers.update({"Contact": "*", "Expires": "0"})
        self.ksr.registrar.registered.return_value = -1
        self.route("REGISTER")
        self.ksr.sl.send_reply.assert_called_once_with(404, "Not Found")
        self.ksr.registrar.save.assert_not_called()

    def test_deregister_removes_registered_contact(self):
        self.headers["Contact"] = "<sip:bob@172.21.0.3:5090>;expires=0;q=0.5"
        self.ksr.registrar.registered.return_value = 1
        self.route("REGISTER")
        self.ksr.registrar.registered.assert_called_once_with("location")
        self.ksr.registrar.save.assert_called_once_with("location", 0)

    def test_deregister_unknown_contact_returns_404(self):
        self.headers.update({"Contact": "<sip:bob@host>", "Expires": "0"})
        self.ksr.registrar.registered.return_value = -1
        self.route("REGISTER")
        self.ksr.sl.send_reply.assert_called_once_with(404, "Not Found")
        self.ksr.registrar.save.assert_not_called()

    def test_register_from_external_domain_returns_403(self):
        self.values["$fd"] = "outro.operador"
        self.route("REGISTER")
        self.ksr.sl.send_reply.assert_called_once_with(403, "Forbidden - Domain Not Allowed")
        self.ksr.registrar.save.assert_not_called()

    def test_invite_to_registered_user_is_forwarded(self):
        self.ksr.registrar.lookup.return_value = 1
        self.route("INVITE")
        self.ksr.registrar.lookup.assert_called_once_with("location")
        self.ksr.rr.record_route.assert_called_once_with()
        self.ksr.tm.t_on_failure.assert_called_once_with("ksr_failure_route_INVITE")
        self.ksr.tm.t_relay.assert_called_once_with()

    def test_invite_to_unknown_user_returns_404(self):
        self.ksr.registrar.lookup.return_value = -1
        self.route("INVITE")
        self.ksr.sl.send_reply.assert_called_once_with(404, "Not Found")
        self.ksr.tm.t_relay.assert_not_called()

    def test_bye_inside_dialog_is_forwarded(self):
        self.ksr.rr.loose_route.return_value = 1
        self.route("BYE")
        self.ksr.rr.loose_route.assert_called_once_with()
        self.ksr.registrar.lookup.assert_not_called()
        self.ksr.tm.t_relay.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
