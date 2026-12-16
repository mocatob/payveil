# Submission draft — HackQuest BNB Privacy Hackathon, NEAR Intents track
Deadline: 15 Jan 2027 23:59 UTC. Pool track: $10,000 (total $65,000).
Fee: none found in official announcement. KYC: not stated for entry
(prize payout terms on HackQuest to confirm at submit — browser step).

Project: Confidential Agent Allowance
Tagline: Give your AI agent a spending cap, not your wallet — confidential
intents where the public sees a commitment and a bucket, never the amount
or recipient.
What stays private: exact amount + recipient (opened only to verifier/
confidential solver). Who can see: owner + solver. How rules verify:
commitment opening check, nullifier replay guard, on-policy cap/category/
expiry enforced before settlement; public ledger is redacted by design.
Demo: tests 4/4 PASS (test-log.txt), CLI demo in src/.
Contact: mocatobaco@gmail.com | GitHub: mocatob

TODO before submit (browser/parent): HackQuest account+register track,
push public repo under mocatob, app website (static page ok), X post,
video pitch. Do NOT use DoraHacks (limit 3 BUIDL) for this.

# Audit lanjut (NEAR public source, 16 Dec 2026)
Target: near/core-contracts multisig (HackenProof Smart Contracts scope
family; NEAR Protocol program: up to $1M but $10 submission fee +
100 reputation + KYC; NEAR Web up to $50k, KYC on payout, report only via
hackenproof.com within 24h).
Checked: add_request/confirm/execute_request/SetNumConfirmations.
Result: NO proven finding. Predecessor must equal current account,
duplicate confirmation per key blocked, threshold len+1>=num_confirmations
correct, self-only actions enforced, delete cooldown present.
num_confirmations=0 at init is deployer config, still needs an account
key to confirm — not an unauthenticated bypass. Gate7: not submittable,
nothing sent. Here/Social Deal unauth track still blocked on test
account (browser) — not advanced here.
