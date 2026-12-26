import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from generate_logs import USERS, generate


class GeneratorTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(generate(7), generate(7))
        self.assertNotEqual(generate(7), generate(8))

    def test_scenario_counts(self):
        c = Counter(e["label"] for e in generate())
        self.assertEqual((c["benign"], c["brute_force"], c["password_spray"], c["idor_probe"]),
                         (500, 40, 20, 29))

    def test_benign_users_stay_in_own_account(self):
        for e in generate():
            if e["label"] == "benign" and e["event_type"] == "api":
                self.assertEqual(int(e["path"].split("/")[3]), USERS[e["user"]])


if __name__ == "__main__":
    unittest.main()
