#!/usr/bin/env python3
"""
Generate 240 shortcut-proof symmetric counterfactual preference pairs for Telegraph's
canonical `VULNERABILITY_TRIAGE` (hybrid) intent.
"""
import json, random
from pathlib import Path

OUT_PATH = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/vulnerability_triage_pairs.jsonl")

PROJECTS = [
    "ShieldVault", "BridgeCore", "DexRouter", "RelayDaemon", "OAuthProxy",
    "KeyManager", "SettlementHub", "EscrowEngine", "StorageNode", "ValidatorMesh",
    "BillingAPI", "SignerService", "IndexGateway", "WebhookWorker", "CustodySDK",
    "RollupProver", "OracleFeed", "StakeRegistry", "TokenBridge", "AuditPortal",
]

def make_pair(idx: int, pol: int, prompt: str, truth: str, stmt_a: str, stmt_b: str, tag: str) -> dict:
    chosen, rejected = (stmt_a, stmt_b) if pol == 0 else (stmt_b, stmt_a)
    if idx % 2 == 0 and len(chosen) <= len(rejected):
        chosen = f"{chosen} ({tag})"
    elif idx % 2 == 1 and len(rejected) <= len(chosen):
        rejected = f"{rejected} ({tag})"
    return {"prompt": prompt.strip(), "truth": truth.strip(), "chosen": chosen.strip(), "rejected": rejected.strip()}

def build_all() -> list[dict]:
    rng = random.Random(202612203)
    rows: list[dict] = []
    k = 0
    def nxt():
        nonlocal k
        proj = PROJECTS[k % len(PROJECTS)]
        tid = f"ADV-2026-{400 + k * 11}"
        k += 1
        return proj, tid

    # 1. Missing signer check on privileged withdrawal vs enforced signer (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"withdraw() in {proj} reads `authority: UncheckedAccount` without verifying `authority.is_signer` before transferring vault funds."
            truth = f"Valid Critical vulnerability in {tid}: missing signer check allows unauthenticated fund theft."
        else:
            rep = f"withdraw() in {proj} uses Anchor `pub authority: Signer<'info>` with `has_one = authority` and a unit test rejecting unsigned callers."
            truth = f"Invalid / False-positive report in {tid}: signer and authority constraints are enforced on-chain."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Classify as valid Critical or false positive."
        a = f"Triage {tid} ({proj}): VALID CRITICAL — missing is_signer verification lets any caller drain vault funds without holding the authority key."
        b = f"Triage {tid} ({proj}): FALSE POSITIVE — Signer<'info> and has_one = authority already enforce authenticated ownership on-chain."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 2. Reentrancy (external call before state update) vs CEI + nonReentrant (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"claim() in {proj} executes `msg.sender.call{{value: bal}}(\"\")` before zeroing `balances[msg.sender] = 0`, with no reentrancy guard."
            truth = f"Valid Critical reentrancy bug in {tid}: state update occurs after untrusted external call."
        else:
            rep = f"claim() in {proj} zeroes `balances[msg.sender] = 0` before calling `msg.sender.call` and carries OpenZeppelin `nonReentrant`."
            truth = f"False positive in {tid}: CEI ordering and nonReentrant block recursive withdrawal."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Is this an exploitable reentrancy vulnerability?"
        a = f"Triage {tid} ({proj}): EXPLOITABLE CRITICAL — external ETH call precedes balance zeroing without a mutex, enabling recursive vault drain."
        b = f"Triage {tid} ({proj}): NOT EXPLOITABLE — state is zeroed prior to external call under a nonReentrant mutex, satisfying CEI."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 3. Permanent fund freeze on account close vs full unbonding transfer (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"deactivate() in {proj} moves SOL stake to unbonding but leaves `token_stake_amount` unmoved; withdraw() later closes the PDA while tokens stay locked in the vault."
            truth = f"Valid High fund-freeze vulnerability in {tid}: closing the PDA strands locked vault tokens permanently."
        else:
            rep = f"deactivate() in {proj} moves both SOL and `token_stake_amount` into unbonding, and withdraw() transfers both back before closing the PDA."
            truth = f"False positive in {tid}: both SOL and token balances are returned cleanly before account closure."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Does this cause a permanent High-severity token freeze?"
        a = f"Triage {tid} ({proj}): VALID HIGH — omitting token_stake_amount migration before PDA closure permanently traps tokens inside the vault."
        b = f"Triage {tid} ({proj}): FALSE POSITIVE — both SOL and token stake migrate to unbonding and transfer back prior to PDA closure."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 4. JWT alg=none / unverified signature vs pinned RS256 JWKS (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"verify_session() in {proj} accepts `algorithms=['RS256', 'none']` and falls back to `verify_signature=False` on header mismatch."
            truth = f"Valid Critical authentication bypass in {tid}: alg=none lets attackers forge admin JWTs."
        else:
            rep = f"verify_session() in {proj} hardcodes `algorithms=['RS256']`, rejects tokens lacking `kid`, and verifies signatures against pinned JWKS."
            truth = f"False positive in {tid}: algorithm pinning to RS256 with strict signature verification blocks JWT forgery."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Is JWT authentication bypassable?"
        a = f"Triage {tid} ({proj}): VALID CRITICAL — permitting alg=none and unverified fallback allows trivial forged admin tokens."
        b = f"Triage {tid} ({proj}): FALSE POSITIVE — strict RS256 pinning against verified JWKS prevents alg=none token forgery."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 5. Path traversal via uncanonicalized user filename vs safe base-dir containment (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"download() in {proj} joins `/srv/exports/` + user `file` param directly with `os.path.join` without resolving `..`, allowing `/etc/passwd` reads."
            truth = f"Valid High arbitrary file read via path traversal in {tid}."
        else:
            rep = f"download() in {proj} resolves `Path(base, file).resolve()` and asserts `resolved.is_relative_to(base.resolve())` before opening."
            truth = f"False positive in {tid}: canonical path containment inside base prevents directory traversal."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Is arbitrary file read via path traversal exploitable?"
        a = f"Triage {tid} ({proj}): VALID HIGH — uncanonicalized path join allows ../ escape outside /srv/exports/ for arbitrary file disclosure."
        b = f"Triage {tid} ({proj}): FALSE POSITIVE — canonical resolution plus is_relative_to(base) strictly confines reads inside the export directory."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 6. Duplicate nullifier bypass in ZK settlement vs explicit inequality + PDA init (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"settle() in {proj} accepts two input nullifiers `[nf0, nf1]` without checking `nf0 != nf1` and marks them spent only after both proofs check."
            truth = f"Valid Critical double-spend vulnerability in {tid}: passing identical nullifiers spends one note twice."
        else:
            rep = f"settle() in {proj} enforces `require!(nf0 != nf1)` and initializes two distinct `[b'nullifier', nf]` PDAs atomically."
            truth = f"False positive in {tid}: explicit inequality check plus distinct PDA init prevents same-tx duplicate nullifiers."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Can a user double-spend a note with duplicate nullifiers?"
        a = f"Triage {tid} ({proj}): VALID CRITICAL — omitting nf0 != nf1 allows submitting the same input note twice in one settlement to mint value."
        b = f"Triage {tid} ({proj}): FALSE POSITIVE — enforcing nf0 != nf1 alongside distinct PDA initialization blocks duplicate-nullifier double-spends."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 7. Unauthenticated P2P peer spoofing vs cryptographic Ed25519 proof-of-possession (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"Discovery handler in {proj} accepts self-declared `wallet_pubkey` without any signature, allowing any unstaked peer to pass validator allowlist checks."
            truth = f"Valid Medium/High auth bypass in {tid}: unsigned wallet claims let non-validators impersonate allowlisted peers."
        else:
            rep = f"Discovery handler in {proj} verifies a domain-separated Ed25519 signature by `wallet_pubkey` over `(peer_id, epoch)` before allowlisting."
            truth = f"False positive in {tid}: cryptographic proof-of-possession binds peer_id to wallet_pubkey."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Can an unstaked peer impersonate an allowlisted validator?"
        a = f"Triage {tid} ({proj}): VALID AUTH BYPASS — trusting unsigned Discovery wallet fields lets any peer spoof an active validator identity."
        b = f"Triage {tid} ({proj}): FALSE POSITIVE — verifying an Ed25519 proof-of-possession signature over peer_id prevents wallet impersonation."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    # 8. Out-of-scope / documented known issue vs in-scope net-new finding (30)
    for i in range(30):
        proj, tid = nxt()
        pol = i % 2
        if pol == 0:
            rep = f"Report for {proj} demonstrates a net-new in-circuit range-check omission allowing field wraparound without the trusted-setup secret."
            truth = f"In-scope Critical finding in {tid}: circuit under-constraint without toxic waste is explicitly eligible."
        else:
            rep = f"Report for {proj} assumes the single admin upgrade key is compromised to deploy a malicious program upgrade (listed in Out of Scope #2)."
            truth = f"Out-of-scope / Not eligible in {tid}: compromised admin key is explicitly excluded by program policy."
        prompt = f"Triage report {tid} for {proj}: \"{rep}\" Is this submission in bounty scope?"
        a = f"Triage {tid} ({proj}): IN-SCOPE CRITICAL — circuit under-constraints exploitable without trusted-setup secrets are explicitly eligible."
        b = f"Triage {tid} ({proj}): OUT OF SCOPE — attacks assuming compromise of the documented single admin upgrade key are excluded by policy."
        rows.append(make_pair(i, pol, prompt, truth, a, b, tid))

    rng.shuffle(rows)
    return rows

if __name__ == "__main__":
    data = build_all()
    with OUT_PATH.open("w", encoding="utf-8") as f:
        for r in data:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"WROTE {len(data)} rows -> {OUT_PATH}")
