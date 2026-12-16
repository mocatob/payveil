# Confidential Agent Allowance (NEAR Intents track)

MVP for BNB Chain Privacy Hackathon — NEAR Intents "Confidential Intents"
track (AI agents / DeFi / payments), pool $10,000 of $65,000 total,
15 Dec 2026 12:00 UTC – 15 Jan 2027 23:59 UTC, submit via HackQuest
(codebase link + app website + X post + video pitch). Source: BNB Chain
official blog 2026-12-15.

Note: NEAR's own hackathon ($250k) already closed 14 Nov 2026; NEAR
Protocol Rewards has no announced 2026 cohort. This open NEAR Intents
track is the live NEAR-adjacent build lane in Dec 2026.

## What it does
Owner grants an AI agent a capped daily allowance (NEAR testnet-style
named accounts, yoctoNEAR). The agent submits a payment *intent*:
publicly only a hash commitment, one-time nullifier and coarse amount
bucket are visible; exact amount/recipient open only to the verifier
(production: confidential solver/TEE). Policy enforced: daily cap
(exact-amount, never unlimited), category allowlist, expiry, replay
nullifier, commitment tamper check.

## Run
python3 tests/test_allowance.py   # 4/4 PASS, see test-log.txt
python3 src/confidential_allowance.py

No real funds, no mainnet, no wallet signing. Contact: mocatobaco@gmail.com
GitHub: mocatob
