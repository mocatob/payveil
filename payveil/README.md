# PayVeil — Onchain Privacy, Made Easy to Understand

Entry for the **BNB Chain Privacy Hackathon** (15 Dec 2026 – 15 Jan 2027),
**AnomaPay track: "Onchain Privacy Made Easy"** ($10,000 pool).
Official: https://www.bnbchain.org/en/blog/introducing-the-bnb-chain-privacy-hackathon-with-65-000-in-base-prizes
Submit: https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon
Deadline: **15 Jan 2027, 23:59 UTC**. Judging ends 22 Jan 2027.

## Problem
Shielded payments hide sender, receiver and amount — but most users cannot
tell what is hidden, what still leaks at the mint/burn edge, or how to prove
one payment to an auditor without exposing everything. That confusion is why
privacy features go unused.

## What PayVeil does (local MVP, no funds / no mainnet / no signing)
Models the AnomaPay flow from docs.anoma.net (mint → shielded transfer → burn,
multi-receiver atomic transfers with change-back) as a teaching + UX layer:

1. **Splitter** — split one shielded balance to many receivers atomically
   (payroll, team payouts, revenue share), change returned automatically.
2. **Two views** — side-by-side: public sees only commitments + nullifiers;
   owner sees amounts and parties. Tested: public log contains no names/amounts.
3. **Selective-disclosure receipts** — reveal exactly one payment to an
   auditor via a viewing-key HMAC receipt; tampering fails verification.
4. **Privacy report** — plain-language summary of edge leaks (mint/burn
   amounts are public by design) with a practical unlinkability tip.

## Run
```
python3 payveil.py            # demo
python3 -m unittest -v        # 8 tests, all PASS (see test-log.txt)
```
Python 3 stdlib only, zero dependencies.

## Honest scope
Commitments here are SHA-256 teaching models, not ZK proofs. Production path:
swap the pool model for `@anomaorg/anoma-app-sdk` (TransferBuilder,
ParametersDraftResolver multi-receiver, Pay Addresses; BSC is a supported
chain per docs.anoma.net/build-simple-app) and keep PayVeil's splitter,
two-view explainer and receipts as the UX layer. Backend/indexer credentials
from Heliax are required for live transfers (per SDK docs) — not used here.

## Contact
mocatobaco@gmail.com · GitHub: mocatob
