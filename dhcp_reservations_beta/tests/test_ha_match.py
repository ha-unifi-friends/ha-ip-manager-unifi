"""Unit tests for server.ha_match (python3 -m unittest discover dhcp_reservations_beta/tests)."""
import importlib.util
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("server", os.path.join(HERE, "..", "app", "server.py"))
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
with open(os.path.join(HERE, "ha_match_cases.json"), encoding="utf-8") as f:
    CASES = json.load(f)


class HaMatch(unittest.TestCase):
    def test_cases(self):
        for case in CASES:
            with self.subTest(case["name"]):
                got = server.ha_match(case["clients"], case["devs"])
                for mac, want in case["expect"].items():
                    m = got.get(mac)
                    self.assertEqual([m["via"], [d["id"] for d in m["devs"]]] if m else None, want, mac)
                ids = [d["id"] for m in got.values() for d in m["devs"]]
                self.assertEqual(len(ids), len(set(ids)), "a HA device belongs to two clients")


if __name__ == "__main__":
    unittest.main()
