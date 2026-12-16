import sys, time
sys.path.insert(0, "src")
from confidential_allowance import Allowance, Verifier, YOCTO

NOW = int(time.time())
def fresh(cap=2):
    return Verifier(Allowance("alice.testnet", "agent.alice.testnet", cap*YOCTO,
                              {"api", "data"}, NOW + 86400))

def test_settle_ok_and_redacted():
    v = fresh(); r = v.settle(v.make_intent(YOCTO//2, "api.testnet", "api", "a"), NOW)
    assert r["ok"] and r["remaining_cap_near"] == 1.5
    blob = str(v.public_ledger)
    assert "api.testnet" not in blob and str(YOCTO//2) not in blob  # privacy: no leak
    print("PASS settle_ok_and_redacted")

def test_cap_enforced():
    v = fresh(); v.settle(v.make_intent(2*YOCTO, "x.testnet", "api", "a"), NOW)
    assert v.settle(v.make_intent(1, "x.testnet", "api", "b"), NOW)["reason"] == "daily_cap_exceeded"
    print("PASS cap_enforced (exact-amount, no unlimited)")

def test_replay_blocked():
    v = fresh(); i = v.make_intent(YOCTO//10, "x.testnet", "data", "same")
    assert v.settle(i, NOW)["ok"]
    assert v.settle(i, NOW)["reason"] == "replay_nullifier_used"
    print("PASS replay_blocked")

def test_tamper_and_category_and_expiry():
    v = fresh(); i = v.make_intent(YOCTO//10, "x.testnet", "api", "t"); i._amount = 99*YOCTO
    assert v.settle(i, NOW)["reason"] == "commitment_mismatch"
    assert v.settle(v.make_intent(1, "x.testnet", "gambling", "c"), NOW)["reason"] == "category_not_allowed"
    assert v.settle(v.make_intent(1, "x.testnet", "api", "e"), NOW + 90000)["reason"] == "allowance_expired"
    print("PASS tamper/category/expiry rejected")

if __name__ == "__main__":
    test_settle_ok_and_redacted(); test_cap_enforced(); test_replay_blocked(); test_tamper_and_category_and_expiry()
    print("ALL TESTS PASS (4/4)")
