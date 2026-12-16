#!/usr/bin/env python3
"""PayVeil - make shielded payments easy to use and understand.

Original local MVP for the BNB Chain Privacy Hackathon, AnomaPay track
("Onchain Privacy Made Easy"). No funds, no mainnet, no signing.

Idea: most people do not understand what a shielded payment hides.
PayVeil models the AnomaPay flow (mint -> shielded transfer -> burn,
per docs.anoma.net/transfers) with three user-facing tools:

1. Splitter  - split one shielded balance to many receivers atomically
               (mirrors SDK multi-receiver transfers), with change-back.
2. Two views - show exactly what the public sees (commitments only)
               vs what the owner sees (amounts, parties).
3. Receipts  - selective disclosure: reveal ONE payment to an auditor
               with a viewing key, without exposing the rest.

Commitments are SHA-256 over (owner, amount, blinding) - a teaching
model of a resource commitment, NOT production cryptography and NOT
a ZK proof. The real AnomaPay SDK (@anomaorg/anoma-app-sdk) does the
actual proving; PayVeil is the UX/explainer layer on top of it.
"""
import hashlib, hmac, json, secrets
from dataclasses import dataclass, field

def _h(*parts):
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()

@dataclass
class Note:
    owner: str
    amount: int            # smallest unit, integer only
    token: str = "USDT"
    blinding: str = field(default_factory=lambda: secrets.token_hex(16))
    spent: bool = False
    @property
    def commitment(self):
        return _h("note", self.owner, self.amount, self.token, self.blinding)
    @property
    def nullifier(self):
        return _h("null", self.commitment, self.blinding)

class ShieldedPool:
    """Teaching model of the shielded resource pool."""
    def __init__(self):
        self.notes = []            # private state (owner view)
        self.public_log = []       # what an outside observer sees
        self._nullifiers = set()

    def mint(self, owner, amount, token="USDT"):
        """EVM -> shielded pool (deposit). Amount is public at the edge."""
        if amount <= 0: raise ValueError("amount must be positive")
        n = Note(owner, amount, token); self.notes.append(n)
        self.public_log.append({"op": "mint", "commitment": n.commitment[:16] + "…",
                                "edge_amount_public": amount, "token": token})
        return n

    def balance(self, owner, token="USDT"):
        return sum(n.amount for n in self.notes
                   if n.owner == owner and n.token == token and not n.spent)

    def split_transfer(self, sender, receivers, token="USDT"):
        """Shielded -> shielded, many receivers, atomic, with change-back.
        receivers: list of (name, amount). Returns created notes."""
        total = sum(a for _, a in receivers)
        if total <= 0 or any(a <= 0 for _, a in receivers):
            raise ValueError("receiver amounts must be positive")
        # select sender notes (greedy), check funds before mutating (atomic)
        avail = [n for n in self.notes if n.owner == sender
                 and n.token == token and not n.spent]
        picked, acc = [], 0
        for n in avail:
            if acc >= total: break
            picked.append(n); acc += n.amount
        if acc < total:
            raise ValueError(f"insufficient shielded balance: have {acc}, need {total}")
        created = []
        for n in picked:
            if n.nullifier in self._nullifiers: raise ValueError("double spend")
            self._nullifiers.add(n.nullifier); n.spent = True
            self.public_log.append({"op": "consume", "nullifier": n.nullifier[:16] + "…"})
        for name, amt in receivers:
            rn = Note(name, amt, token); self.notes.append(rn); created.append(rn)
            self.public_log.append({"op": "create", "commitment": rn.commitment[:16] + "…"})
        change = acc - total
        if change > 0:
            cn = Note(sender, change, token); self.notes.append(cn); created.append(cn)
            self.public_log.append({"op": "create", "commitment": cn.commitment[:16] + "…"})
        return created

    def burn(self, owner, amount, token="USDT"):
        """Shielded pool -> EVM wallet (withdraw). Amount public at edge."""
        self.split_transfer(owner, [("__burn__", amount)], token)
        self.public_log.append({"op": "burn", "edge_amount_public": amount, "token": token})
        return amount

    # --- selective disclosure receipt ---
    def make_receipt(self, note, viewing_key):
        """Owner reveals exactly one note to whoever holds viewing_key."""
        payload = {"owner": note.owner, "amount": note.amount, "token": note.token,
                   "commitment": note.commitment}
        mac = hmac.new(viewing_key.encode(), json.dumps(payload, sort_keys=True).encode(),
                       hashlib.sha256).hexdigest()
        return {**payload, "mac": mac}

    @staticmethod
    def verify_receipt(receipt, viewing_key):
        payload = {k: receipt[k] for k in ("owner", "amount", "token", "commitment")}
        expect = hmac.new(viewing_key.encode(),
                          json.dumps(payload, sort_keys=True).encode(),
                          hashlib.sha256).hexdigest()
        return hmac.compare_digest(expect, receipt["mac"])

def privacy_report(pool):
    """Plain-language explainer: what leaks, what does not."""
    leaks = [e for e in pool.public_log if "edge_amount_public" in e]
    return {
        "public_sees": "commitments + nullifiers only for shielded transfers",
        "public_cannot_see": "sender, receiver, or amount of a shielded transfer",
        "edge_leaks": f"{len(leaks)} mint/burn edge amounts are public by design",
        "tip": "mint/burn in round amounts and not right before a payment, "
               "so edge amounts cannot be linked to a specific transfer",
    }

def demo():
    p = ShieldedPool()
    p.mint("alice", 1000)
    print("Alice shielded balance:", p.balance("alice"))
    created = p.split_transfer("alice", [("bob", 300), ("carol", 250), ("dave", 200)])
    print("After split -> alice:", p.balance("alice"), "bob:", p.balance("bob"),
          "carol:", p.balance("carol"), "dave:", p.balance("dave"))
    print("\nWhat the public sees:")
    for e in p.public_log: print(" ", e)
    bob_note = [n for n in created if n.owner == "bob"][0]
    r = p.make_receipt(bob_note, "auditor-key-123")
    print("\nAuditor receipt for Bob's payment only:", r)
    print("Receipt verifies:", ShieldedPool.verify_receipt(r, "auditor-key-123"))
    print("\nPrivacy report:", json.dumps(privacy_report(p), indent=2))

if __name__ == "__main__":
    demo()
