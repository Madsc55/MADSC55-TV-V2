import unittest
from unittest.mock import Mock
from v2.production_runtime_check import check, PROFILES

class ProductionRuntimeTests(unittest.TestCase):
    def test_every_profile_checks_all_declared_imports(self):
        for profile, modules in PROFILES.items():
            loader=Mock()
            self.assertEqual(check(profile,loader),len(modules))
            self.assertEqual([x.args[0] for x in loader.call_args_list],list(modules))
    def test_missing_cryptography_fails_closed(self):
        def loader(name):
            if name.startswith("cryptography"):
                raise ModuleNotFoundError(name)
        with self.assertRaisesRegex(RuntimeError,"cryptography"):
            check("active-audit",loader)
    def test_network_is_forbidden(self):
        import socket
        with self.assertRaisesRegex(RuntimeError,"Runtime import failure"):
            check("parts",lambda _:socket.getaddrinfo("example.invalid",443))
    def test_unknown_profile_rejected(self):
        with self.assertRaises(ValueError):
            check("unknown")
    def test_real_active_audit_core_imports(self):
        import importlib
        for module in ("cryptography.hazmat.primitives.ciphers.aead",
                       "v2.active_audit_media","v2.active_target_tv_audit",
                       "v2.final_ibo_identity_audit"):
            importlib.import_module(module)
