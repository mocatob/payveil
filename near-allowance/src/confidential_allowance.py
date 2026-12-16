"""Confidential Agent Allowance — NEAR Intents-style MVP (testnet simulation only).

Idea: an owner gives an AI agent a capped spending allowance. The agent
expresses a payment as an *intent* (desired outcome), not a raw transfer.
Public observers see only a hash commitment, a one-time nullifier and a
coarse amount bucket. The exact amount/recipient are opened only to the
verifier (in production: a confidential solver / TEE on NEAR Intents).
No real funds, no signing, no mainnet: this is a local policy engine that
mirrors the NEAR testnet account model (named accounts, yoctoNEAR units).
"""
import hashlib, hmac, time
from dataclasses import dataclass, field

YOCTO = 10**24

def _h(*parts: str) -> str:
    return hashlib.sha256("|".join(parts).encode()).hexdigest()

@dataclass
class Allowance:
    owner: str            # e.g. alice.testnet
    agent: str            # e.g. agent.alice.testnet
    daily_cap_yocto: int
    allowed_categories: set
    expires_at: int
    spent_today_yocto: int = 0
    day: int = field(default_factory=lambda: int(time.time()) // 86400)

@dataclass
class Intent:
    commitment: str       # public: hash(amount|recipient|salt)
    nullifier: str        # public: one-time replay guard
    bucket: str           # public: coarse size bucket only
    category: str
    # private opening, revealed only to the verifier/solver:
    _amount: int = 0
    _recipient: str = ""
    _salt: str = ""

def bucket_of(amount_yocto: int) -> str:
    near = amount_yocto / YOCTO
    return "micro<0.1" if near < 0.1 else "small<1" if near < 1 else "medium<10" if near < 10 else "large>=10"

class Verifier:
    """Simulates the confidential solver: checks policy, never publishes openings."""
    def __init__(self, allowance: Allowance):
        self.a = allowance
        self.used_nullifiers: set = set()
        self.public_ledger: list = []   # what the world sees

    def make_intent(self, amount_yocto: int, recipient: str, category: str, salt: str) -> Intent:
        return Intent(
            commitment=_h(str(amount_yocto), recipient, salt),
            nullifier=_h("null", self.a.agent, salt),
            bucket=bucket_of(amount_yocto),
            category=category,
            _amount=amount_yocto, _recipient=recipient, _salt=salt,
        )

    def settle(self, intent: Intent, now: int | None = None) -> dict:
        now = int(time.time()) if now is None else now
        a = self.a
        # opening must match the public commitment (tamper-proof)
        if not hmac.compare_digest(intent.commitment, _h(str(intent._amount), intent._recipient, intent._salt)):
            return {"ok": False, "reason": "commitment_mismatch"}
        if intent.nullifier in self.used_nullifiers:
            return {"ok": False, "reason": "replay_nullifier_used"}
        if now > a.expires_at:
            return {"ok": False, "reason": "allowance_expired"}
        if intent.category not in a.allowed_categories:
            return {"ok": False, "reason": "category_not_allowed"}
        if intent._amount <= 0:
            return {"ok": False, "reason": "non_positive_amount"}
        today = now // 86400
        if today != a.day:
            a.day, a.spent_today_yocto = today, 0
        if a.spent_today_yocto + intent._amount > a.daily_cap_yocto:
            return {"ok": False, "reason": "daily_cap_exceeded"}
        # settle: consume nullifier, debit cap, publish ONLY redacted record
        self.used_nullifiers.add(intent.nullifier)
        a.spent_today_yocto += intent._amount
        record = {"agent": a.agent, "commitment": intent.commitment[:16] + "…",
                  "nullifier": intent.nullifier[:16] + "…", "bucket": intent.bucket,
                  "category": intent.category, "status": "settled"}
        self.public_ledger.append(record)
        return {"ok": True, "public_record": record,
                "remaining_cap_near": (a.daily_cap_yocto - a.spent_today_yocto) / YOCTO}

if __name__ == "__main__":
    now = int(time.time())
    v = Verifier(Allowance("alice.testnet", "agent.alice.testnet",
                           daily_cap_yocto=2 * YOCTO,
                           allowed_categories={"api", "data"},
                           expires_at=now + 86400))
    print(v.settle(v.make_intent(YOCTO // 2, "api-provider.testnet", "api", "s1"), now))
    print("public ledger (no amount/recipient leaked):", v.public_ledger)
