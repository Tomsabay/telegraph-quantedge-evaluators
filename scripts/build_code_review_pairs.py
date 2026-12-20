#!/usr/bin/env python3
"""
Generate 240 shortcut-proof symmetric counterfactual preference pairs for Telegraph's
canonical `CODE_REVIEW` (judgment) intent.
"""
import json, random
from pathlib import Path

OUT_PATH = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/code_review_pairs.jsonl")

SERVICES = [
    "LedgerEngine", "OrderRouter", "MeshSolver", "AuthGateway", "BillingWorker",
    "TelemetrySink", "CacheProxy", "PayrollSync", "BatchScheduler", "QuoteMatcher",
    "VaultIndexer", "SignalParser", "GridDispatcher", "AuditCollector", "StreamRelay",
    "InvoiceBroker", "PolicyEval", "GraphPlanner", "RiskEngine", "SensorBridge",
    "FleetTracker", "ClaimProcessor", "TokenIssuer", "MetricRollup",
]

MODULES = [
    "db_query.py", "auth_middleware.ts", "solver_step.py", "tx_guard.rs", "cache_pool.go",
    "parser_core.py", "queue_worker.ts", "settlement.rs", "matrix_ops.py", "http_client.go",
    "rate_limit.ts", "file_store.py",
]

def make_pair(idx: int, pol: int, prompt: str, truth: str, stmt_a: str, stmt_b: str, tag: str) -> dict:
    chosen, rejected = (stmt_a, stmt_b) if pol == 0 else (stmt_b, stmt_a)
    if idx % 2 == 0 and len(chosen) <= len(rejected):
        chosen = f"{chosen} (PR {tag}.)"
    elif idx % 2 == 1 and len(rejected) <= len(chosen):
        rejected = f"{rejected} (PR {tag}.)"
    return {"prompt": prompt.strip(), "truth": truth.strip(), "chosen": chosen.strip(), "rejected": rejected.strip()}

def build_all() -> list[dict]:
    rng = random.Random(202612201)
    rows: list[dict] = []
    k = 0
    def nxt():
        nonlocal k
        svc = SERVICES[k % len(SERVICES)]
        mod = MODULES[(k * 5 + 1) % len(MODULES)]
        pr = f"#{1400 + k * 7}"
        ln = 24 + (k * 11) % 190
        k += 1
        return svc, mod, pr, ln

    # 1. SQL parameterization vs string interpolation (24)
    tables = ["invoices", "sessions", "orders", "webhooks", "payouts", "api_keys"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        tbl = tables[i % len(tables)]
        pol = i % 2
        if pol == 0:
            diff = f'cursor.execute(f"SELECT id, status FROM {tbl} WHERE tenant = \'{{tenant_id}}\'")'
            truth = f"PR {pr} introduces SQL injection in {mod}:{ln} via direct f-string interpolation into {tbl}."
        else:
            diff = f'cursor.execute("SELECT id, status FROM {tbl} WHERE tenant = %s", (tenant_id,))'
            truth = f"PR {pr} uses parameterized placeholders for {tbl} in {mod}:{ln}, blocking SQL injection."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Is this query vulnerable to SQL injection?"
        a = f"In {svc} {mod}:{ln}, the diff interpolates tenant_id directly into SQL on {tbl}, creating a SQL injection defect that must block merge."
        b = f"In {svc} {mod}:{ln}, the diff binds tenant_id as a parameterized placeholder on {tbl}, safely preventing SQL injection."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 2. Off-by-one boundary slice / index check (24)
    arrays = ["frames", "buckets", "slots", "nodes", "chunks", "windows"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        arr = arrays[i % len(arrays)]
        pol = i % 2
        if pol == 0:
            diff = f"for idx in range(0, len({arr}) + 1): total += {arr}[idx]"
            truth = f"PR {pr} causes an off-by-one IndexError at idx == len({arr}) in {mod}:{ln}."
        else:
            diff = f"for idx in range(0, len({arr})): total += {arr}[idx]"
            truth = f"PR {pr} iterates strictly within 0..len({arr})-1 in {mod}:{ln} with no out-of-bounds read."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Does this loop trigger an out-of-bounds index error?"
        a = f"The loop in {svc} {mod}:{ln} runs through len({arr}), causing an off-by-one IndexError on the final iteration."
        b = f"The loop in {svc} {mod}:{ln} terminates at len({arr}) - 1, keeping every {arr} index strictly in bounds."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 3. Check-then-act race condition vs atomic lock (24)
    resources = ["balance", "quota", "nonce", "inventory", "credits", "leases"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        res = resources[i % len(resources)]
        pol = i % 2
        if pol == 0:
            diff = f"if store.get('{res}') >= amt: store.set('{res}', store.get('{res}') - amt)"
            truth = f"PR {pr} has a TOCTOU race condition on {res} in {mod}:{ln} allowing concurrent double-spend."
        else:
            diff = f"with store.atomic_lock('{res}'): cur = store.get('{res}'); assert cur >= amt; store.set('{res}', cur - amt)"
            truth = f"PR {pr} guards read-modify-write on {res} inside an atomic lock in {mod}:{ln}, preventing concurrent over-debit."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Is the {res} debit safe under concurrent workers?"
        a = f"The {res} update in {svc} {mod}:{ln} performs an unlocked check-then-act sequence vulnerable to concurrent race double-debits."
        b = f"The {res} update in {svc} {mod}:{ln} executes check and decrement inside an atomic lock, eliminating concurrent race double-debits."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 4. Scientific unit consistency Pa vs MPa (24)
    mats = ["steel", "aluminum", "titanium", "cfrp", "concrete", "copper"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        mat = mats[i % len(mats)]
        pol = i % 2
        if pol == 0:
            diff = f"E_{mat} = 210e9  # Pa; rho_{mat} = 7.85e-9  # tonne/mm^3; wave_c = (E_{mat} / rho_{mat}) ** 0.5"
            truth = f"PR {pr} mixes SI Pa with mm-MPa-tonne density for {mat} in {mod}:{ln}, inflating wave speed by 1000x."
        else:
            diff = f"E_{mat} = 210000.0  # MPa; rho_{mat} = 7.85e-9  # tonne/mm^3; wave_c = (E_{mat} / rho_{mat}) ** 0.5"
            truth = f"PR {pr} uses consistent mm-MPa-tonne units (MPa and tonne/mm^3) for {mat} in {mod}:{ln}."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Are the physical units dimensionally consistent?"
        a = f"In {svc} {mod}:{ln}, {mat} mixes SI Pascals with tonne/mm^3 density, producing a 10^6 modulus mismatch and invalid wave speed."
        b = f"In {svc} {mod}:{ln}, {mat} pairs MPa modulus with tonne/mm^3 density cleanly within the mm-N-tonne unit system."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 5. Mutable default argument bug vs None sentinel (24)
    params = ["tags", "headers", "filters", "scopes", "observers", "errors"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        p = params[i % len(params)]
        pol = i % 2
        if pol == 0:
            diff = f"def register(item, {p}=[]): {p}.append(item); return {p}"
            truth = f"PR {pr} mutates a shared default list for {p} across calls in {mod}:{ln}."
        else:
            diff = f"def register(item, {p}=None): out = [] if {p} is None else list({p}); out.append(item); return out"
            truth = f"PR {pr} initializes a fresh list when {p} is None in {mod}:{ln}, isolating state across calls."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Will state leak between independent function calls?"
        a = f"Using a mutable default list for {p} in {svc} {mod}:{ln} leaks appended items across independent calls."
        b = f"Using a None sentinel and allocating a fresh list for {p} in {svc} {mod}:{ln} keeps independent calls isolated."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 6. Constant-time secret compare vs == timing leak (24)
    tokens = ["webhook_sig", "hmac_digest", "api_mac", "reset_token", "session_tag", "bridge_sig"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        tok = tokens[i % len(tokens)]
        pol = i % 2
        if pol == 0:
            diff = f"if expected_{tok} == provided_{tok}: return True"
            truth = f"PR {pr} compares {tok} with non-constant-time == in {mod}:{ln}, exposing a timing side-channel."
        else:
            diff = f"if hmac.compare_digest(expected_{tok}, provided_{tok}): return True"
            truth = f"PR {pr} validates {tok} using constant-time hmac.compare_digest in {mod}:{ln}."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Does this MAC comparison mitigate timing side-channels?"
        a = f"Direct == comparison on {tok} in {svc} {mod}:{ln} short-circuits on the first mismatched byte, leaking timing information."
        b = f"Using hmac.compare_digest on {tok} in {svc} {mod}:{ln} enforces constant-time verification without early-exit timing leaks."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 7. Resource / file descriptor leak vs context manager (24)
    handles = ["audit_log", "checkpoint_fd", "socket_conn", "temp_csv", "lock_file", "export_stream"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        hd = handles[i % len(handles)]
        pol = i % 2
        if pol == 0:
            diff = f"{hd} = open(path, 'w'); {hd}.write(serialize(payload)); {hd}.close()"
            truth = f"PR {pr} leaks {hd} whenever serialize(payload) raises an exception in {mod}:{ln}."
        else:
            diff = f"with open(path, 'w') as {hd}: {hd}.write(serialize(payload))"
            truth = f"PR {pr} manages {hd} via a with context block in {mod}:{ln}, guaranteeing closure on exception."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Is the file descriptor guaranteed to close if serialization raises?"
        a = f"Because {hd}.close() sits outside a context manager in {svc} {mod}:{ln}, an exception during serialize leaks the descriptor."
        b = f"Wrapping {hd} in a Python with context manager in {svc} {mod}:{ln} guarantees deterministic descriptor closure even on exceptions."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 8. Unpinned RNG seed vs deterministic Generator (24)
    tasks = ["kfold_split", "monte_carlo", "bootstrap_ci", "mesh_jitter", "dropout_eval", "synthetic_noise"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        tsk = tasks[i % len(tasks)]
        pol = i % 2
        if pol == 0:
            diff = f"samples = np.random.normal(0.0, 1.0, size=n)  # {tsk}"
            truth = f"PR {pr} uses global unseeded np.random for {tsk} in {mod}:{ln}, breaking reproducibility."
        else:
            diff = f"rng = np.random.default_rng(seed=2026); samples = rng.normal(0.0, 1.0, size=n)  # {tsk}"
            truth = f"PR {pr} constructs a locally seeded default_rng for {tsk} in {mod}:{ln}, guaranteeing bit-reproducible sampling."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Is the stochastic draw for {tsk} deterministically reproducible?"
        a = f"Calling unseeded global np.random in {svc} {mod}:{ln} makes {tsk} non-deterministic across runs and breaks reproducibility."
        b = f"Instantiating an explicit default_rng(seed=2026) in {svc} {mod}:{ln} keeps {tsk} isolated and deterministically reproducible."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 9. Integer underflow / unchecked subtraction vs checked_sub (24)
    fields = ["vault_lamports", "escrow_shares", "bond_collateral", "fee_reserve", "stake_units", "pool_liquidity"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        fld = fields[i % len(fields)]
        pol = i % 2
        if pol == 0:
            diff = f"state.{fld} = state.{fld}.wrapping_sub(withdraw_amt);"
            truth = f"PR {pr} uses wrapping_sub on {fld} in {mod}:{ln}, allowing u64 underflow wraparound if withdraw_amt exceeds balance."
        else:
            diff = f"state.{fld} = state.{fld}.checked_sub(withdraw_amt).ok_or(Error::InsufficientFunds)?;"
            truth = f"PR {pr} uses checked_sub on {fld} in {mod}:{ln}, returning InsufficientFunds cleanly without wraparound."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Can withdraw_amt > state.{fld} trigger arithmetic wraparound?"
        a = f"Using wrapping_sub on {fld} in {svc} {mod}:{ln} permits silent u64 underflow wraparound when withdraw_amt exceeds the balance."
        b = f"Using checked_sub with ok_or(InsufficientFunds) on {fld} in {svc} {mod}:{ln} rejects excessive withdrawals cleanly without wraparound."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    # 10. SSRF private-IP check vs unrestricted fetch (24)
    hooks = ["callback_url", "avatar_url", "manifest_uri", "webhook_target", "metadata_url", "feed_endpoint"]
    for i in range(24):
        svc, mod, pr, ln = nxt()
        hk = hooks[i % len(hooks)]
        pol = i % 2
        if pol == 0:
            diff = f"resp = requests.get(req.{hk}, timeout=5, allow_redirects=True)"
            truth = f"PR {pr} fetches unvalidated {hk} with redirects enabled in {mod}:{ln}, exposing internal SSRF targets (169.254.169.254)."
        else:
            diff = f"assert_public_https_ip(req.{hk}); resp = requests.get(req.{hk}, timeout=5, allow_redirects=False)"
            truth = f"PR {pr} enforces public-HTTPS DNS/IP validation and disables redirects on {hk} in {mod}:{ln}, blocking SSRF."
        prompt = f"Review {svc} {pr} ({mod}:{ln}): `{diff}` Is this outbound fetch protected against SSRF to internal networks?"
        a = f"Fetching unvalidated {hk} with allow_redirects=True in {svc} {mod}:{ln} allows attackers to reach internal metadata/loopback endpoints via SSRF."
        b = f"Validating resolved public HTTPS IPs and setting allow_redirects=False on {hk} in {svc} {mod}:{ln} blocks internal-network SSRF."
        rows.append(make_pair(i, pol, prompt, truth, a, b, pr))

    rng.shuffle(rows)
    return rows

if __name__ == "__main__":
    data = build_all()
    with OUT_PATH.open("w", encoding="utf-8") as f:
        for r in data:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"WROTE {len(data)} rows -> {OUT_PATH}")
