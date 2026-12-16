import unittest
from payveil import ShieldedPool, privacy_report

class TestPayVeil(unittest.TestCase):
    def setUp(self):
        self.p = ShieldedPool(); self.p.mint("alice", 1000)

    def test_mint_and_balance(self):
        self.assertEqual(self.p.balance("alice"), 1000)

    def test_split_with_change_back(self):
        self.p.split_transfer("alice", [("bob", 300), ("carol", 250)])
        self.assertEqual((self.p.balance("alice"), self.p.balance("bob"),
                          self.p.balance("carol")), (450, 300, 250))

    def test_conservation(self):
        self.p.split_transfer("alice", [("bob", 1), ("carol", 999)])
        total = sum(self.p.balance(x) for x in ("alice", "bob", "carol"))
        self.assertEqual(total, 1000)

    def test_insufficient_funds_atomic(self):
        with self.assertRaises(ValueError):
            self.p.split_transfer("alice", [("bob", 1001)])
        self.assertEqual(self.p.balance("alice"), 1000)  # nothing spent
        self.assertEqual(self.p.balance("bob"), 0)

    def test_public_view_hides_parties_and_amounts(self):
        self.p.split_transfer("alice", [("bob", 300)])
        shielded = [e for e in self.p.public_log if e["op"] in ("create", "consume")]
        blob = str(shielded)
        self.assertNotIn("alice", blob); self.assertNotIn("bob", blob)
        self.assertNotIn("300", blob)

    def test_receipt_selective_disclosure(self):
        created = self.p.split_transfer("alice", [("bob", 300), ("carol", 200)])
        bob = [n for n in created if n.owner == "bob"][0]
        r = self.p.make_receipt(bob, "auditor-key")
        self.assertTrue(ShieldedPool.verify_receipt(r, "auditor-key"))
        self.assertFalse(ShieldedPool.verify_receipt(r, "wrong-key"))
        r2 = dict(r, amount=999)
        self.assertFalse(ShieldedPool.verify_receipt(r2, "auditor-key"))

    def test_burn(self):
        self.p.burn("alice", 400)
        self.assertEqual(self.p.balance("alice"), 600)

    def test_privacy_report(self):
        rep = privacy_report(self.p)
        self.assertIn("edge", rep["edge_leaks"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
