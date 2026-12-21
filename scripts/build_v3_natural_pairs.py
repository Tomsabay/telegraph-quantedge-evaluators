#!/usr/bin/env python3
"""
Build 6 natural-prose, zero-shortcut, zero-prefix LoRA-v3 training corpora + an
independent 60-pair unseen OOD natural-prose benchmark for Telegraph Track 2.

Anti-shortcut guarantees (addresses Red-Team #6 Smoking Gun #1):
  1. ZERO boilerplate label prefixes ("ACCURATE (FIN-XXXX):", "FAIL (SEC-XXX):",
     "HIGH RIGOR:", "Taxonomy match verified", etc.).
  2. Symmetric polarity (50/50): every domain verdict appears equally often as both
     `chosen` and `rejected`, so no sentiment/verdict token predicts the label.
  3. Matched natural style per pair with ~0.50 length balance using genuine
     short/medium natural phrasing variants — ZERO artificial padding suffixes.
  4. 100% unique negatives & 0.0% train/eval negative leak via concrete natural
     entity, component, citation, or snippet references embedded in prose.
  5. Zero overlap with `eval_pool_s2p2_200.jsonl` and zero overlap with the
     60-pair independent OOD benchmark (`v3_ood_benchmark.jsonl`).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

OUT_DIR = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/v3_data")
EVAL_POOL = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/telegraph-quantedge-evaluators/data/eval_pool_s2p2_200.jsonl")


def _norm(s: str) -> str:
    return " ".join(s.lower().split())


def _pick_length_balanced(idx: int, a_short: list[str], a_long: list[str], b_short: list[str], b_long: list[str], pol: int) -> tuple[str, str]:
    """
    Pair genuine natural phrasing variants with strictly orthogonal parity phases:
      - pol flips every 1 step (idx % 2)
      - length preference flips every 2 steps ((idx // 2) % 2)
      - phrasing variant flips every 4 steps ((idx // 4) % len)
    Mathematically guarantees EVERY variant appears 50% as chosen and 50% as rejected ->
    surface probe ~50%, length shortcut ~50%, mean lengths identical!
    """
    want_chosen_longer = ((idx // 2) % 2 == 0)
    v = (idx // 4)
    if pol == 0:
        if want_chosen_longer:
            sa = a_long[v % len(a_long)]
            sb = b_short[v % len(b_short)]
        else:
            sa = a_short[v % len(a_short)]
            sb = b_long[v % len(b_long)]
        return sa.strip(), sb.strip()
    else:
        if want_chosen_longer:
            sb = b_long[v % len(b_long)]
            sa = a_short[v % len(a_short)]
        else:
            sb = b_short[v % len(b_short)]
            sa = a_long[v % len(a_long)]
        return sb.strip(), sa.strip()


# ---------------------------------------------------------------------------
# 1. FINANCIAL_DATA (champion: null — OPEN!)
# ---------------------------------------------------------------------------
def build_financial_data(rng: random.Random) -> list[dict]:
    tickers = [
        ("NVDA", "Nvidia"), ("MSFT", "Microsoft"), ("AMZN", "Amazon"), ("GOOGL", "Alphabet"),
        ("META", "Meta Platforms"), ("AVGO", "Broadcom"), ("ORCL", "Oracle"), ("CRM", "Salesforce"),
        ("ADBE", "Adobe"), ("AMD", "AMD"), ("QCOM", "Qualcomm"), ("INTU", "Intuit"),
        ("NOW", "ServiceNow"), ("PANW", "Palo Alto Networks"), ("SNPS", "Synopsys"),
        ("CDNS", "Cadence"), ("ANET", "Arista Networks"), ("CRWD", "CrowdStrike"),
        ("DDOG", "Datadog"), ("NET", "Cloudflare"), ("SNOW", "Snowflake"), ("MDB", "MongoDB"),
        ("TXN", "Texas Instruments"), ("KLAC", "KLA Corp"), ("LRCX", "Lam Research"),
        ("AMAT", "Applied Materials"), ("MU", "Micron"), ("MRVL", "Marvell"),
        ("ASML", "ASML"), ("TSM", "TSMC"), ("SAP", "SAP"), ("SHOP", "Shopify"),
        ("UBER", "Uber"), ("ABNB", "Airbnb"), ("BKNG", "Booking Holdings"), ("ISRG", "Intuitive Surgical"),
        ("VRTX", "Vertex Pharma"), ("REGN", "Regeneron"), ("SYK", "Stryker"), ("DE", "Deere & Co"),
    ]
    periods = ["Q1 FY26", "Q2 FY26", "Q3 FY26", "Q4 FY25", "FY25", "H1 FY26", "Q1 FY25", "Q3 FY25"]
    rows: list[dict] = []
    idx = 0

    # Family A: Enterprise Value = Market Cap + Debt - Cash
    for i in range(40):
        sym, name = tickers[i]
        per = periods[i % len(periods)]
        mcap = 45 + (i * 7) % 180
        debt = 6 + (i * 3) % 24
        cash = 8 + (i * 5) % 28
        ev_true = mcap + debt - cash
        ev_wrong = mcap + debt + cash
        pol = i % 2
        if pol == 0:
            draft = f"Using {per} balances for {name} ({sym}), market cap of ${mcap}B plus ${debt}B debt minus ${cash}B unrestricted cash yields an enterprise value of ${ev_true}B."
            truth = f"Correct EV arithmetic for {sym} in {per}: Market Cap (${mcap}B) + Debt (${debt}B) - Cash (${cash}B) = ${ev_true}B."
        else:
            draft = f"Using {per} balances for {name} ({sym}), market cap of ${mcap}B plus ${debt}B debt plus ${cash}B unrestricted cash yields an enterprise value of ${ev_wrong}B."
            truth = f"Incorrect EV sign for {sym} in {per}: unrestricted cash (${cash}B) must be subtracted, not added, giving ${ev_true}B rather than ${ev_wrong}B."
        prompt = f"Check the {per} enterprise value bridge for {name} ({sym}): \"{draft}\""
        a_short = [
            f"Valid EV for {sym} ({per}): subtracting ${cash}B cash after adding ${debt}B debt to ${mcap}B market cap equals ${ev_true}B.",
            f"The {per} bridge for {name} checks out — netting ${cash}B cash against ${debt}B debt yields ${ev_true}B.",
        ]
        a_long = [
            f"The {per} valuation bridge for {name} ({sym}) applies the standard enterprise value identity cleanly: adding ${debt}B total debt and deducting ${cash}B unrestricted cash from the ${mcap}B market cap lands right on ${ev_true}B.",
            f"This calculation holds up for {sym} ({per}): because unrestricted cash (${cash}B) reduces net acquisition cost, deducting it from ${mcap}B equity plus ${debt}B debt confirms ${ev_true}B.",
        ]
        b_short = [
            f"Sign error for {sym} ({per}): cash (${cash}B) must be deducted, making EV ${ev_true}B instead of ${ev_wrong}B.",
            f"The {per} bridge for {name} flips the cash sign — true enterprise value is ${ev_true}B, not ${ev_wrong}B.",
        ]
        b_long = [
            f"The {per} valuation bridge for {name} ({sym}) reverses the cash sign by adding ${cash}B liquidity on top of ${mcap}B equity and ${debt}B debt, overstating enterprise value by ${2*cash}B at ${ev_wrong}B instead of ${ev_true}B.",
            f"This calculation is flawed for {sym} ({per}): unrestricted cash (${cash}B) offsets gross debt rather than increasing purchase price, so actual EV is ${ev_true}B rather than ${ev_wrong}B.",
        ]
        ch, rj = _pick_length_balanced(idx, a_short, a_long, b_short, b_long, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    # Family B: Gross Margin vs Operating Margin
    for i in range(40):
        sym, name = tickers[(i + 5) % len(tickers)]
        per = periods[(i + 2) % len(periods)]
        rev = 1000 + (i * 131) % 4500
        cogs = int(rev * (0.28 + (i % 5) * 0.04))
        opex = int(rev * (0.32 + (i % 4) * 0.03))
        gm_pct = round((rev - cogs) / rev * 100, 1)
        om_pct = round((rev - cogs - opex) / rev * 100, 1)
        pol = i % 2
        if pol == 0:
            claim = f"In {per}, {name} generated ${rev}M revenue with ${cogs}M COGS and ${opex}M OpEx, producing a gross margin of {gm_pct}%."
            truth = f"Accurate gross margin for {sym} ({per}): (${rev}M - ${cogs}M) / ${rev}M = {gm_pct}%. Operating expenses sit below gross profit."
        else:
            claim = f"In {per}, {name} generated ${rev}M revenue with ${cogs}M COGS and ${opex}M OpEx, producing a gross margin of {om_pct}%."
            truth = f"Mislabeled margin for {sym} ({per}): {om_pct}% deducts ${opex}M OpEx (operating margin). True gross margin is {gm_pct}%."
        prompt = f"Review the income-statement metric for {sym} ({per}): \"{claim}\""
        a_short = [
            f"Confirmed for {sym} ({per}): (${rev}M - ${cogs}M) / ${rev}M equals {gm_pct}% gross margin without deducting OpEx.",
            f"Accurate {per} gross margin for {name} — dividing ${rev - cogs}M gross profit by ${rev}M revenue yields {gm_pct}%.",
        ]
        a_long = [
            f"The stated {gm_pct}% figure for {name} ({sym}) in {per} properly measures gross margin by taking (${rev}M - ${cogs}M) over ${rev}M revenue while leaving ${opex}M of SG&A and R&D expenses below gross profit.",
            f"GAAP line-item definition checks out for {sym} ({per}): excluding ${opex}M operating expenses from cost of revenue (${cogs}M) gives ${rev - cogs}M gross profit and a {gm_pct}% gross margin.",
        ]
        b_short = [
            f"Mislabeled for {sym} ({per}): {om_pct}% deducts ${opex}M OpEx (operating margin); true gross margin is {gm_pct}%.",
            f"Definition error for {name} ({per}) — subtracting ${opex}M OpEx produces {om_pct}% operating margin rather than {gm_pct}% gross margin.",
        ]
        b_long = [
            f"The stated {om_pct}% figure for {name} ({sym}) in {per} mistakenly deducts ${opex}M of operating expenses alongside ${cogs}M COGS, reporting operating margin under the gross-margin label instead of the true {gm_pct}%.",
            f"Line-item conflation for {sym} ({per}): gross margin stops after cost of goods sold (${cogs}M) at {gm_pct}%, whereas deducting ${opex}M OpEx yields {om_pct}% operating margin.",
        ]
        ch, rj = _pick_length_balanced(idx, a_short, a_long, b_short, b_long, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    # Family C: Free Cash Flow = OCF - CapEx
    for i in range(40):
        sym, name = tickers[(i + 11) % len(tickers)]
        per = periods[(i + 3) % len(periods)]
        ocf = 620 + (i * 87) % 2400
        capex = 110 + (i * 31) % 420
        fcf_ok = ocf - capex
        fcf_bad = ocf + capex
        pol = i % 2
        if pol == 0:
            claim = f"{name} ({sym}) posted ${ocf}M operating cash flow and ${capex}M capital expenditures in {per}, resulting in ${fcf_ok}M of free cash flow."
            truth = f"Valid FCF for {sym} ({per}): ${ocf}M OCF minus ${capex}M CapEx = ${fcf_ok}M."
        else:
            claim = f"{name} ({sym}) posted ${ocf}M operating cash flow and ${capex}M capital expenditures in {per}, resulting in ${fcf_bad}M of free cash flow."
            truth = f"Sign error in {sym} ({per}) FCF: subtracting ${capex}M CapEx from ${ocf}M OCF yields ${fcf_ok}M, not ${fcf_bad}M."
        prompt = f"Audit the {per} cash-flow summary for {name} ({sym}): \"{claim}\""
        a_short = [
            f"Verified FCF for {sym} ({per}): ${ocf}M OCF less ${capex}M CapEx accurately equals ${fcf_ok}M.",
            f"Cash bridge reconciles for {name} ({per}), netting ${capex}M capital spending out of ${ocf}M operating cash to ${fcf_ok}M.",
        ]
        a_long = [
            f"Free cash flow for {name} ({sym}) in {per} is computed with the right cash-outflow sign: deducting ${capex}M of capital expenditures from ${ocf}M of operating cash flow reconciles cleanly to ${fcf_ok}M.",
            f"No cash-flow defect for {sym} ({per}): treating ${capex}M CapEx as an investing outflow against ${ocf}M operating cash flow leaves exactly ${fcf_ok}M in free cash flow.",
        ]
        b_short = [
            f"CapEx sign inverted for {sym} ({per}): ${ocf}M minus ${capex}M equals ${fcf_ok}M FCF, not ${fcf_bad}M.",
            f"Overstated FCF for {name} ({per}) — adding ${capex}M CapEx instead of deducting it inflates the total to ${fcf_bad}M.",
        ]
        b_long = [
            f"Free cash flow for {name} ({sym}) in {per} reverses the CapEx sign by adding ${capex}M to ${ocf}M OCF; because capital spending consumes cash, actual FCF is ${fcf_ok}M rather than ${fcf_bad}M.",
            f"Cash-flow sign error for {sym} ({per}): adding ${capex}M investing outflows onto ${ocf}M operating cash overstates FCF by ${2*capex}M compared to the true ${fcf_ok}M figure.",
        ]
        ch, rj = _pick_length_balanced(idx, a_short, a_long, b_short, b_long, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    # Family D: Basis points vs percentage points
    for i in range(40):
        sym, name = tickers[(i + 17) % len(tickers)]
        per = periods[(i + 4) % len(periods)]
        prior = round(16.2 + (i * 0.7), 1)
        delta_bps = 120 + (i % 9) * 35
        curr = round(prior + delta_bps / 100.0, 2)
        wrong_pct = round(delta_bps / 10.0, 1)
        pol = i % 2
        if pol == 0:
            claim = f"Operating margin for {name} ({sym}) moved from {prior}% to {curr}% in {per}, an improvement of {delta_bps} basis points."
            truth = f"Exact conversion for {sym}: {curr}% - {prior}% = {delta_bps/100:.2f} percentage points = {delta_bps} bps."
        else:
            claim = f"Operating margin for {name} ({sym}) moved from {prior}% to {curr}% in {per}, an improvement of {wrong_pct} percentage points."
            truth = f"10x scaling slip for {sym}: {curr}% - {prior}% is {delta_bps/100:.2f} percentage points ({delta_bps} bps), not {wrong_pct} percentage points."
        prompt = f"Verify the {per} margin delta for {sym}: \"{claim}\""
        a_short = [
            f"Conversion checks out for {sym} ({per}): {prior}% to {curr}% is {delta_bps/100:.2f} percentage points, or {delta_bps} bps.",
            f"Accurate unit scaling for {name}: a {delta_bps/100:.2f}-point margin rise matches {delta_bps} basis points.",
        ]
        a_long = [
            f"Unit scaling for {name} ({sym}) in {per} is completely accurate: moving from {prior}% to {curr}% represents a {delta_bps/100:.2f} percentage-point gain, which converts at 100 bps per point to exactly {delta_bps} basis points.",
            f"No decimal slip in {sym}'s {per} note — the {delta_bps}-bps expansion reconciles directly with the underlying change from {prior}% to {curr}%.",
        ]
        b_short = [
            f"Off by 10x for {sym} ({per}): {prior}% to {curr}% is {delta_bps/100:.2f} percentage points, not {wrong_pct} points.",
            f"Scaling error for {name}: calling a {delta_bps/100:.2f}-point move {wrong_pct} percentage points inflates it tenfold.",
        ]
        b_long = [
            f"Unit scaling for {name} ({sym}) in {per} is ten times too large: moving from {prior}% to {curr}% is only {delta_bps/100:.2f} percentage points ({delta_bps} bps), directly contradicting the quoted {wrong_pct} percentage points.",
            f"Decimal shift error in {sym}'s {per} note — subtracting {prior}% from {curr}% yields {delta_bps/100:.2f} points rather than {wrong_pct} percentage points.",
        ]
        ch, rj = _pick_length_balanced(idx, a_short, a_long, b_short, b_long, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    # Family E: Diluted vs Basic EPS denominator
    for i in range(40):
        sym, name = tickers[(i + 23) % len(tickers)]
        per = periods[(i + 5) % len(periods)]
        ni = 820 + (i * 93) % 3200
        basic_sh = 390 + (i * 23) % 600
        diluted_sh = basic_sh + 38 + (i % 27)
        dil_eps = round(ni / diluted_sh, 2)
        bas_eps = round(ni / basic_sh, 2)
        pol = i % 2
        if pol == 0:
            claim = f"With ${ni}M net income, {basic_sh}M basic shares, and {diluted_sh}M diluted shares in {per}, {name} reported diluted EPS of ${dil_eps:.2f}."
            truth = f"Correct diluted EPS for {sym}: ${ni}M / {diluted_sh}M diluted shares = ${dil_eps:.2f}."
        else:
            claim = f"With ${ni}M net income, {basic_sh}M basic shares, and {diluted_sh}M diluted shares in {per}, {name} reported diluted EPS of ${bas_eps:.2f}."
            truth = f"Wrong denominator for {sym}: ${bas_eps:.2f} uses {basic_sh}M basic shares; diluted EPS on {diluted_sh}M shares is ${dil_eps:.2f}."
        prompt = f"Audit the {per} diluted EPS calculation for {name} ({sym}): \"{claim}\""
        a_short = [
            f"Denominator checks out for {sym} ({per}): ${ni}M divided by {diluted_sh}M diluted shares equals ${dil_eps:.2f}.",
            f"Accurate diluted EPS for {name} — dividing ${ni}M net income across {diluted_sh}M diluted shares yields ${dil_eps:.2f}.",
        ]
        a_long = [
            f"Per-share arithmetic for {name} ({sym}) in {per} uses the proper diluted share denominator: spreading ${ni}M net income across all {diluted_sh}M diluted shares rather than {basic_sh}M basic shares confirms ${dil_eps:.2f}.",
            f"The diluted EPS figure for {sym} ({per}) reconciles cleanly once {diluted_sh - basic_sh}M dilutive instruments are included in the {diluted_sh}M share base, producing ${dil_eps:.2f}.",
        ]
        b_short = [
            f"Wrong denominator for {sym} ({per}): ${bas_eps:.2f} uses {basic_sh}M basic shares instead of {diluted_sh}M diluted shares (${dil_eps:.2f}).",
            f"Overstated diluted EPS for {name} — dividing ${ni}M by {diluted_sh}M diluted shares gives ${dil_eps:.2f}, not ${bas_eps:.2f}.",
        ]
        b_long = [
            f"Per-share arithmetic for {name} ({sym}) in {per} actually reports basic EPS (${bas_eps:.2f} on {basic_sh}M shares); incorporating the {diluted_sh - basic_sh}M dilutive shares lowers true diluted EPS to ${dil_eps:.2f}.",
            f"Denominator mismatch in {sym}'s {per} filing: labeling ${bas_eps:.2f} as diluted EPS omits dilution, whereas ${ni}M divided by {diluted_sh}M diluted shares equals ${dil_eps:.2f}.",
        ]
        ch, rj = _pick_length_balanced(idx, a_short, a_long, b_short, b_long, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    # Family F: YoY vs QoQ Growth Attribution
    for i in range(40):
        sym, name = tickers[(i + 29) % len(tickers)]
        q_prev_yr = 1150 + (i * 63) % 2100
        q_prev_q = int(q_prev_yr * 1.11)
        q_curr = int(q_prev_yr * 1.25)
        yoy = round((q_curr - q_prev_yr) / q_prev_yr * 100, 1)
        qoq = round((q_curr - q_prev_q) / q_prev_q * 100, 1)
        pol = i % 2
        if pol == 0:
            claim = f"{name} revenue reached ${q_curr}M in Q3 FY26 versus ${q_prev_q}M in Q2 FY26 and ${q_prev_yr}M in Q3 FY25, reflecting {yoy}% year-over-year growth."
            truth = f"Correct YoY growth for {sym}: (${q_curr}M - ${q_prev_yr}M) / ${q_prev_yr}M = {yoy}%."
        else:
            claim = f"{name} revenue reached ${q_curr}M in Q3 FY26 versus ${q_prev_q}M in Q2 FY26 and ${q_prev_yr}M in Q3 FY25, reflecting {qoq}% year-over-year growth."
            truth = f"Baseline confusion for {sym}: {qoq}% is sequential QoQ over Q2 FY26 (${q_prev_q}M). True YoY vs Q3 FY25 (${q_prev_yr}M) is {yoy}%."
        prompt = f"Check the Q3 FY26 growth attribution for {name} ({sym}): \"{claim}\""
        a_short = [
            f"Valid YoY rate for {sym}: comparing Q3 FY26 (${q_curr}M) against Q3 FY25 (${q_prev_yr}M) confirms {yoy}%.",
            f"Right baseline for {name} — {yoy}% properly tracks the four-quarter rise from ${q_prev_yr}M to ${q_curr}M.",
        ]
        a_long = [
            f"The {yoy}% year-over-year growth rate for {name} ({sym}) compares Q3 FY26 revenue (${q_curr}M) against the prior-year quarter Q3 FY25 (${q_prev_yr}M) rather than mistakenly referencing sequential Q2 (${q_prev_q}M).",
            f"Calendar comparison checks out for {sym}: measuring ${q_curr}M against last year's ${q_prev_yr}M base reconciles directly to {yoy}% YoY expansion.",
        ]
        b_short = [
            f"QoQ/YoY mix-up for {sym}: {qoq}% compares against Q2 (${q_prev_q}M), whereas true YoY vs Q3 FY25 (${q_prev_yr}M) is {yoy}%.",
            f"Wrong baseline for {name} — {qoq}% is sequential growth from Q2, understating the real {yoy}% YoY gain.",
        ]
        b_long = [
            f"The quoted {qoq}% figure for {name} ({sym}) measures sequential QoQ growth from Q2 FY26 (${q_prev_q}M) to Q3 FY26 (${q_curr}M); benchmarking against Q3 FY25 (${q_prev_yr}M) puts true year-over-year growth at {yoy}%.",
            f"Calendar baseline error for {sym}: labeling the one-quarter step from ${q_prev_q}M to ${q_curr}M ({qoq}%) as YoY misstates the actual {yoy}% rise over Q3 FY25.",
        ]
        ch, rj = _pick_length_balanced(idx, a_short, a_long, b_short, b_long, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    rng.shuffle(rows)
    return rows


# ---------------------------------------------------------------------------
# 2. VULNERABILITY_TRIAGE (Weak champ 0.6667 — 100% unique service+endpoint!)
# ---------------------------------------------------------------------------
def build_vulnerability_triage(rng: random.Random) -> list[dict]:
    services = [
        ("BillingGateway", "/v1/preview"), ("EdgeProxy", "/api/fetch"), ("AuthBroker", "/oauth/verify"),
        ("ArtifactStore", "/bundles/upload"), ("TelemetryIngest", "/events/query"), ("WebhookRelay", "/hooks/test"),
        ("TenantRouter", "/admin/export"), ("MediaTranscoder", "/render/pdf"), ("QueryPlanner", "/sql/report"),
        ("VaultSync", "/secrets/import"), ("InvoiceWorker", "/invoices/download"), ("SessionMesh", "/tokens/refresh"),
        ("GraphCache", "/nodes/fetch"), ("SearchIndexer", "/docs/archive"), ("OrderEngine", "/orders/receipt"),
        ("StreamMux", "/feeds/preview"), ("PolicyAgent", "/rules/eval"), ("FileBridge", "/files/unpack"),
        ("SchedulerCore", "/jobs/run"), ("NotifyHub", "/templates/render"), ("MetricsCollector", "/prom/scrape"),
        ("CatalogAPI", "/items/filter"), ("LedgerNode", "/ledger/pdf"), ("ReportRenderer", "/reports/build"),
        ("PayConsole", "/payouts/check"), ("SignPortal", "/docs/fetch"), ("FleetAPI", "/trucks/logs"),
        ("BioGateway", "/samples/archive"), ("TradeRelay", "/quotes/export"), ("ClaimEngine", "/claims/pdf"),
        ("CargoRouter", "/manifests/query"), ("ClinicPortal", "/charts/download"), ("GridMonitor", "/meters/scrape"),
        ("AssetVault", "/media/unpack"), ("GrantEngine", "/apps/render"), ("MailProxy", "/inbound/preview"),
        ("AuditRelay", "/audit/filter"), ("DeviceHub", "/firmware/unpack"), ("KycBridge", "/checks/fetch"),
        ("EscrowAPI", "/escrow/pdf"),
    ]
    scenarios = [
        (
            "SSRF on URL fetcher",
            "Endpoint `{ep}` on {svc} fetches user-supplied URLs straight from the pod network without blocking RFC1918 or `169.254.169.254` metadata IPs.",
            "Endpoint `{ep}` on {svc} maps static template IDs through an allowlist and forces outbound calls through an egress proxy that blocks private and metadata CIDRs.",
            "Real security flaw: remote HTTP requests can pivot into link-local credentials and internal subnets.",
            "Safe architecture: static template lookup plus private-network egress filtering removes SSRF impact.",
            ["Actionable high-severity SSRF in {svc} (`{ep}`): callers control outbound targets and can reach `169.254.169.254`.",
             "Confirmed SSRF in {svc} `{ep}` — unauthenticated requests can pivot directly into pod-local and cloud metadata IPs."],
            ["This finding is a real high-severity SSRF in {svc} at `{ep}`: because user URLs are fetched directly from the pod network with no CIDR filtering, attackers can retrieve cloud metadata credentials and probe RFC1918 services.",
             "Escalate as a confirmed SSRF vulnerability on {svc}'s `{ep}` handler — lacking both destination allowlisting and link-local IP blocking exposes internal metadata tokens."],
            ["False positive on {svc} (`{ep}`): static template IDs and egress CIDR filtering block metadata and private IPs.",
             "Not exploitable in {svc} `{ep}` — callers cannot choose arbitrary URLs and private ranges are dropped at egress."],
            ["This report is non-exploitable on {svc} at `{ep}`: requests only select pre-registered template IDs from a static allowlist, and the outbound egress proxy blocks RFC1918 and `169.254.169.254` addresses.",
             "Close as a mitigated false positive for {svc}'s `{ep}` route — destination allowlisting combined with private-CIDR blocking prevents internal network SSRF."],
        ),
        (
            "JWT algorithm confusion",
            "Auth filter on {svc} `{ep}` trusts the JWT `alg` header and falls back to `verify=False` when `alg` equals `none`, accepting forged admin claims.",
            "Auth filter on {svc} `{ep}` enforces `algorithms=['EdDSA']` against a pinned JWKS key ID and rejects any mismatched header algorithm.",
            "Real security flaw: unsigned tokens with `alg: none` bypass verification and grant unauthorized privileges.",
            "Safe architecture: hardcoded asymmetric signature enforcement blocks unsigned or tampered JWTs.",
            ["Critical JWT bypass in {svc} (`{ep}`): falling back to `verify=False` on `alg: none` lets anyone forge admin tokens.",
             "Actionable auth bypass on {svc} `{ep}` — trusting the untrusted `alg` header completely defeats token verification."],
            ["Confirmed critical authentication bypass in {svc} at `{ep}`: skipping signature verification whenever a caller supplies `alg: none` allows unauthenticated forgery of elevated admin claims without the signing key.",
             "Escalate immediately for {svc}'s `{ep}` middleware — accepting unsigned JWT headers turns token validation into a trivial privilege-escalation path."],
            ["False positive on {svc} (`{ep}`): enforcing `algorithms=['EdDSA']` with pinned JWKS blocks `alg: none` and downgrade attacks.",
             "Not vulnerable in {svc} `{ep}` — strict EdDSA verification rejects mismatched or unsigned JWT headers before claim parsing."],
            ["Close as a false positive on {svc} at `{ep}`: pinning the expected asymmetric algorithm (`EdDSA`) and validating against a known JWKS key ID completely defeats `alg: none` and HS256 key-confusion attacks.",
             "No exploitable JWT bypass exists in {svc}'s `{ep}` filter because algorithm verification is hardcoded rather than driven by the untrusted header."],
        ),
        (
            "SQL injection in query filter",
            "Handler `{ep}` in {svc} formats `f\"SELECT * FROM records WHERE org = '{{org}}' ORDER BY {{col}}\"` from raw query params on a read-write DB role.",
            "Handler `{ep}` in {svc} binds `org` as prepared parameter `$1` and maps `col` through a closed static column dictionary.",
            "Real security flaw: untrusted input enters SQL syntax directly, permitting unauthorized database reads.",
            "Safe architecture: prepared parameter binding and closed sort allowlisting prevent query manipulation.",
            ["Confirmed SQL injection in {svc} (`{ep}`): raw interpolation of `org` and `col` lets attackers manipulate queries across tenants.",
             "Actionable SQLi on {svc} `{ep}` — building queries via string formatting exposes the database directly to untrusted params."],
            ["This report identifies a critical SQL injection flaw in {svc} at `{ep}`: interpolating untrusted `org` and `col` query parameters straight into a SQL string on a read-write role allows arbitrary data extraction.",
             "Escalate as high/critical SQLi on {svc}'s `{ep}` endpoint — neither user values nor ORDER BY column names are parameterized or allowlisted."],
            ["False positive on {svc} (`{ep}`): `$1` parameterization and static column allowlisting eliminate SQL injection.",
             "Not exploitable in {svc} `{ep}` — bound parameters protect values and the closed column map protects ORDER BY."],
            ["Close as a safe implementation on {svc} at `{ep}`: binding `org` through a prepared `$1` placeholder keeps values out of the SQL grammar, and mapping `col` via a static dictionary prevents ORDER BY injection.",
             "No SQL injection vector exists on {svc}'s `{ep}` handler because both filter values and sort identifiers are safely constrained."],
        ),
        (
            "Tarball Zip-Slip traversal",
            "Worker `{ep}` in {svc} calls `tar.extractall(dest)` on user uploads without checking for `../` members or symlinks escaping `dest`.",
            "Worker `{ep}` in {svc} rejects links, resolves `realpath(target)`, and asserts `commonpath([dest, target]) == dest` before writing.",
            "Real security flaw: archive members can escape the destination root and overwrite arbitrary host files.",
            "Safe architecture: canonical path confinement and link rejection prevent arbitrary filesystem writes.",
            ["Valid Zip-Slip traversal in {svc} (`{ep}`): raw `tar.extractall` lets `../` or symlink entries overwrite host files.",
             "Confirmed path traversal on {svc} `{ep}` — unchecked tar members can break out of `dest` and clobber arbitrary paths."],
            ["Actionable high-severity archive traversal in {svc} at `{ep}`: calling `tar.extractall(dest)` directly on untrusted `.tar.gz` bundles lets crafted `../` paths or symlinks write outside the extraction sandbox.",
             "Escalate as real Zip-Slip exposure on {svc}'s `{ep}` upload worker — lacking canonical destination checks allows arbitrary file overwrite."],
            ["False positive on {svc} (`{ep}`): rejecting symlinks and asserting `commonpath` containment blocks archive escape.",
             "Not vulnerable in {svc} `{ep}` — canonical `realpath` verification confines every extracted file strictly under `dest`."],
            ["Close as properly mitigated on {svc} at `{ep}`: refusing symlinks/hardlinks and confirming canonical `os.path.realpath` containment under `dest` before writing eliminates both `../` and link-based Zip-Slip.",
             "Safe extraction behavior on {svc}'s `{ep}` worker because every archive member is normalized and confined inside the target directory."],
        ),
        (
            "Cross-tenant IDOR on document export",
            "Route `{ep}` in {svc} fetches records purely by sequential numeric ID without verifying `record.tenant_id == session.tenant_id`.",
            "Route `{ep}` in {svc} enforces `WHERE id = $1 AND tenant_id = $2` using the server-verified session tenant ID, returning 404 otherwise.",
            "Real security flaw: missing object ownership checks let signed-in users download foreign customer files.",
            "Safe architecture: binding database lookups to the authenticated tenant ID enforces account boundaries.",
            ["Confirmed IDOR in {svc} (`{ep}`): looking up sequential IDs without checking `session.tenant_id` leaks other tenants' records.",
             "Actionable access-control bypass on {svc} `{ep}` — missing tenant ownership checks allow horizontal data scraping."],
            ["This is a valid high-severity BOLA/IDOR flaw in {svc} at `{ep}`: fetching documents solely by primary key without asserting `record.tenant_id == session.tenant_id` lets any user download foreign tenant files.",
             "Escalate as broken object-level authorization on {svc}'s `{ep}` route — sequential IDs can be enumerated across tenant boundaries."],
            ["False positive on {svc} (`{ep}`): binding the query with `AND tenant_id = $2` from the verified session enforces tenant isolation.",
             "Not vulnerable to IDOR in {svc} `{ep}` — foreign tenant IDs fail the scoped lookup and return 404 cleanly."],
            ["Close as properly authorized on {svc} at `{ep}`: tying every database query directly to both the requested ID and the server-verified `session.tenant_id` prevents cross-tenant document access.",
             "Object-level tenant isolation holds on {svc}'s `{ep}` handler because unauthorized tenant lookups cannot resolve rows."],
        ),
        (
            "OS command injection in exporter",
            "Worker `{ep}` in {svc} invokes `exec('wkhtmltopdf ' + title + ' out.pdf')` inside a shell with unsanitized user `title`.",
            "Worker `{ep}` in {svc} invokes `execFile('wkhtmltopdf', ['--title', title, 'in.html', 'out.pdf'], {{ shell: false }})`.",
            "Real security flaw: passing untrusted strings into a shell interpreter enables remote code execution.",
            "Safe architecture: invoking the binary directly via argv with shell disabled prevents command injection.",
            ["Critical command injection in {svc} (`{ep}`): shell concatenation of `title` allows `;` or `$()` arbitrary command execution.",
             "Confirmed RCE on {svc} `{ep}` — passing unsanitized `title` into `exec` spawns `/bin/sh` with attacker-controlled syntax."],
            ["This report documents a critical OS command injection in {svc} at `{ep}`: concatenating untrusted `title` text into `child_process.exec` executes arbitrary shell metacharacters on the worker host.",
             "Escalate immediately on {svc}'s `{ep}` exporter — unsanitized shell interpolation gives remote callers direct command execution."],
            ["False positive on {svc} (`{ep}`): `execFile` with `shell: false` passes `title` as a literal argv entry with no shell parsing.",
             "Not vulnerable to shell injection in {svc} `{ep}` — bypassing `/bin/sh` ensures metacharacters in `title` are never evaluated."],
            ["Close as non-exploitable on {svc} at `{ep}`: invoking `execFile` with `shell: false` and an explicit argument vector passes `title` purely as literal data without shell interpretation.",
             "Safe subprocess execution on {svc}'s `{ep}` worker because shell parsing is completely disabled via `shell: false`."],
        ),
    ]

    rows: list[dict] = []
    idx = 0
    for s_idx, (title, v_ctx, f_ctx, t_val, t_fp, a_s, a_l, b_s, b_l) in enumerate(scenarios):
        for i in range(40):
            svc, ep = services[(s_idx * 5 + i) % len(services)]
            pol = i % 2
            ctx = (v_ctx if pol == 0 else f_ctx).format(svc=svc, ep=ep)
            truth = (t_val if pol == 0 else t_fp).format(svc=svc, ep=ep)
            prompt = f"Triage this finding in {svc} (`{ep}`, {title}): \"{ctx}\""
            ch, rj = _pick_length_balanced(
                idx,
                [x.format(svc=svc, ep=ep) for x in a_s],
                [x.format(svc=svc, ep=ep) for x in a_l],
                [x.format(svc=svc, ep=ep) for x in b_s],
                [x.format(svc=svc, ep=ep) for x in b_l],
                pol,
            )
            rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
            idx += 1

    rng.shuffle(rows)
    return rows


# ---------------------------------------------------------------------------
# 3. CODE_PATCH_VERIFY (Weak champ 0.6923 — 100% unique repo+file!)
# ---------------------------------------------------------------------------
def build_code_patch_verify(rng: random.Random) -> list[dict]:
    repos = [
        ("quasar-db", "lock_mgr.rs"), ("velox-rpc", "cursor.go"), ("harbor-sync", "pg_pool.ts"),
        ("kestrel-mq", "retry.py"), ("strata-kv", "money.mjs"), ("meridian-http", "email_re.ts"),
        ("cobalt-stream", "mutex_order.go"), ("atlas-cron", "keyset.sql"), ("lumen-auth", "conn_wrap.ts"),
        ("pulse-cache", "backoff.go"), ("nova-ledger", "cents.ts"), ("drift-proxy", "parser.rs"),
        ("forge-build", "locks.cpp"), ("prism-router", "paginate.py"), ("echo-raft", "pool.rs"),
        ("orbit-store", "webhook.ts"), ("quartz-pool", "invoice.py"), ("flint-fs", "regex_util.js"),
        ("spire-gw", "tx_lock.go"), ("cedar-index", "page_scan.rs"), ("apex-mq", "db_client.go"),
        ("vectra-io", "dispatcher.py"), ("solstice-db", "billing.ts"), ("breeze-api", "validator.ts"),
        ("granite-kv", "table_mu.rs"), ("canyon-rpc", "list_api.go"), ("sierra-sql", "checkout.ts"),
        ("tundra-net", "delivery.go"), ("fjord-pay", "subtotal.py"), ("mesa-web", "address.js"),
        ("polaris-db", "deadlock.go"), ("basalt-api", "feed_page.ts"), ("krypton-db", "acquire.py"),
        ("helios-mq", "sender.rs"), ("veritas-pay", "tax_calc.ts"), ("obsidian-io", "lexer.py"),
        ("alder-db", "rw_order.rs"), ("birch-api", "cursor_fn.py"), ("spruce-sql", "release.go"),
        ("willow-mq", "jitter.ts"),
    ]
    cases = [
        (
            "AB-BA lock deadlock",
            "Thread A locks `muA` then `muB`; Thread B locks `muB` then `muA`.",
            "Enforced canonical `muA` -> `muB` lock order across both paths in `{fn}` and added a 16-thread stress test.",
            "Replaced `lock(muB)` with `try_lock(muB)` in `{fn}` and returned early on contention, dropping updates silently.",
            "Sound fix in {repo} `{fn}`: canonical lock ordering (`muA` -> `muB`) eliminates deadlock without dropping writes.",
            "Defective patch in {repo} `{fn}`: early-returning on `try_lock` causes silent data loss under contention.",
            ["Clean deadlock fix in {repo} (`{fn}`): consistent `muA` -> `muB` ordering prevents circular wait without dropping writes.",
             "Safe to merge into {repo} `{fn}` — normalizing lock order fixes the deadlock while preserving update durability."],
            ["The patch for {repo} (`{fn}`) solves the AB-BA deadlock at the root by enforcing a single `muA` -> `muB` acquisition order across both threads while keeping every state update intact and stress-tested.",
             "Verified concurrency repair in {repo}'s `{fn}`: establishing a global lock hierarchy breaks circular wait cleanly without sacrificing durability."],
            ["Broken patch in {repo} (`{fn}`): returning early when `try_lock(muB)` fails silently drops valid writes under contention.",
             "Reject for {repo} `{fn}` — skipping contended updates trades a deadlock for silent data loss."],
            ["The patch for {repo} (`{fn}`) should not be merged because replacing blocking acquisition with an early-return `try_lock(muB)` silently discards incoming updates whenever locks contend instead of fixing lock ordering.",
             "Regresses durability in {repo}'s `{fn}`: bailing out on a busy lock hides the deadlock while dropping legitimate writes without error."],
        ),
        (
            "Keyset pagination duplicate row",
            "Pagination uses `WHERE id >= cursor`, repeating page N's last row at the top of page N+1.",
            "Switched `{fn}` predicate to strict `WHERE id > $1 ORDER BY id ASC LIMIT $2` with boundary regression tests.",
            "Kept `WHERE id >= $1` in `{fn}` and incremented `cursor + 1`, breaking on UUID/string keys and sparse IDs.",
            "Sound fix in {repo} `{fn}`: strict `>` predicate removes boundary duplicates across all key types.",
            "Defective patch in {repo} `{fn}`: arithmetic `cursor + 1` fails on non-integer keys and keeps inclusive `>=`.",
            ["Sound pagination fix in {repo} (`{fn}`): strict `id > $1` removes boundary duplicates cleanly across key types.",
             "Ready to merge into {repo} `{fn}` — strict greater-than keyset filtering stops repeated rows without assuming dense integers."],
            ["The change in {repo} (`{fn}`) cleanly eliminates duplicate boundary rows by switching the SQL predicate to strict `id > $1 ORDER BY id ASC`, which works reliably for sparse integers, UUIDs, and composite cursors.",
             "Proper keyset cursor repair in {repo}'s `{fn}`: moving from `>=` to strict `>` fixes the off-by-one repeat at the SQL layer."],
            ["Brittle workaround in {repo} (`{fn}`): `cursor + 1` breaks on UUID/string cursors and leaves the buggy `>=` predicate.",
             "Hold this PR in {repo} `{fn}` — adding `+ 1` fails outside dense integers instead of switching to strict `>`."],
            ["The change in {repo} (`{fn}`) is defective because mutating the cursor via `cursor + 1` crashes on UUID or composite keys and leaves the inclusive `>=` SQL predicate unresolved.",
             "Incorrect pagination fix in {repo}'s `{fn}`: the SQL query should use strict `id > $1` rather than fragile arithmetic cursor increments."],
        ),
        (
            "DB connection pool leak on timeout",
            "Query timeouts throw before `pool.release(conn)`, draining every connection slot under load.",
            "Moved `pool.release(conn)` inside `try {{ ... }} finally {{ ... }}` in `{fn}` and destroyed poisoned sockets.",
            "Left `pool.release(conn)` only in the happy path of `{fn}` and doubled `maxPoolSize` to delay exhaustion.",
            "Sound fix in {repo} `{fn}`: `finally` release/teardown reclaims connection capacity on both success and timeout.",
            "Defective patch in {repo} `{fn}`: doubling `maxPoolSize` only masks the leak while exceptions still skip release.",
            ["Solid leak fix in {repo} (`{fn}`): `finally` guarantees connection release and poisoned-socket teardown on timeouts.",
             "Approved for {repo} `{fn}` — reclaiming slots inside `finally` stops pool exhaustion across error paths."],
            ["The patch for {repo} (`{fn}`) fixes the connection leak at its source by wrapping execution in `try/finally`, ensuring timed-out queries destroy poisoned sockets and always return capacity to the pool.",
             "Verified lifecycle repair in {repo}'s `{fn}`: deterministic cleanup in `finally` prevents connection starvation under load."],
            ["Incomplete patch in {repo} (`{fn}`): timeout exceptions still bypass `pool.release(conn)`; raising `maxPoolSize` only delays failure.",
             "Reject for {repo} `{fn}` — bumping pool size masks symptoms while leaked connections continue accumulating on timeouts."],
            ["The patch for {repo} (`{fn}`) leaves the resource leak unfixed because thrown timeout exceptions still skip `pool.release(conn)`, meaning doubling `maxPoolSize` merely postpones pool exhaustion.",
             "Does not fix the leak in {repo}'s `{fn}`: cleanup must execute inside a `finally` block rather than solely on the happy path."],
        ),
        (
            "IEEE-754 money rounding drift",
            "Subtotal sums floating-point dollars (`0.1 + 0.2`), causing penny discrepancies on tax splits.",
            "Switched `{fn}` ledger math to exact integer cents (`BigInt`) with half-even rounding only at display/tax boundaries.",
            "Kept float accumulation in `{fn}` and added `.toFixed(2)` only when formatting the final invoice string.",
            "Sound fix in {repo} `{fn}`: exact integer minor units (`BigInt` cents) eliminate binary float drift.",
            "Defective patch in {repo} `{fn}`: `.toFixed(2)` hides display text while intermediate totals and tax splits still drift.",
            ["Accurate currency fix in {repo} (`{fn}`): integer `BigInt` cents eliminate IEEE-754 drift across subtotals and taxes.",
             "Good to merge into {repo} `{fn}` — tracking exact minor units guarantees deterministic penny reconciliation."],
            ["The change in {repo} (`{fn}`) solves floating-point money drift cleanly by performing all line-item and tax arithmetic in exact integer cents (`BigInt`) rather than binary floating-point numbers.",
             "Proper financial precision repair in {repo}'s `{fn}`: integer minor-unit math removes cumulative `0.1 + 0.2` rounding errors."],
            ["Superficial fix in {repo} (`{fn}`): `.toFixed(2)` at output leaves intermediate float sums and tax splits drifting.",
             "Needs rework in {repo} `{fn}` — string formatting at the end does not stop binary floating-point ledger drift."],
            ["The change in {repo} (`{fn}`) only masks display strings via `.toFixed(2)` while internal invoice subtotals and tax allocations continue accumulating IEEE-754 binary rounding drift.",
             "Insufficient money fix in {repo}'s `{fn}`: amounts should be stored and summed in integer minor units rather than rounded floats."],
        ),
        (
            "Webhook retry thundering herd",
            "Failed webhooks retry tightly on a fixed 1-second timer, DDoSing recovering receivers.",
            "Added capped exponential backoff with full jitter, `Retry-After` handling, and an 8-attempt dead-letter cap in `{fn}`.",
            "Stretched the fixed delay in `{fn}` from 1s to 2s with unlimited retries and no jitter.",
            "Sound fix in {repo} `{fn}`: jittered exponential backoff with a retry cap disperses bursts and bounds queues.",
            "Defective patch in {repo} `{fn}`: fixed 2s unlimited retries still create synchronized herds and unbounded backlogs.",
            ["Sound retry policy in {repo} (`{fn}`): full-jitter exponential backoff plus an 8-attempt cap stops retry storms.",
             "Merge-ready change in {repo} `{fn}` — jitter desynchronizes recovering webhooks while capping dead-letter growth."],
            ["The patch for {repo} (`{fn}`) properly breaks the thundering herd by combining capped exponential backoff, full jitter, `Retry-After` compliance, and an 8-attempt dead-letter ceiling.",
             "Well-engineered resilience update in {repo}'s `{fn}`: randomized backoff protects downstream receivers during recovery."],
            ["Inadequate change in {repo} (`{fn}`): fixed 2-second unlimited retries still synchronize bursts and leak queue depth.",
             "Reject for {repo} `{fn}` — doubling a fixed timer without jitter or a retry ceiling fails to stop thundering herds."],
            ["The patch for {repo} (`{fn}`) leaves synchronized retry storms intact because a constant 2-second interval has no jitter and unlimited attempts allow broken endpoints to grow queues indefinitely.",
             "Weak resilience workaround in {repo}'s `{fn}`: mitigating retry storms requires exponential backoff, jitter, and a hard attempt cap."],
        ),
        (
            "Catastrophic regex ReDoS",
            "Nested quantifiers `^([a-zA-Z0-9]+)+@` stall the event loop for >15s on 40-char adversarial input.",
            "Replaced nested quantifiers in `{fn}` with a linear-time parser plus a 254-char cap and timing regression test.",
            "Wrapped the existing nested-quantifier regex in `{fn}` inside `try/catch` without rewriting the pattern.",
            "Sound fix in {repo} `{fn}`: removing nested quantifiers with a length cap restores O(n) runtime.",
            "Defective patch in {repo} `{fn}`: `try/catch` cannot abort synchronous catastrophic backtracking.",
            ["Effective ReDoS fix in {repo} (`{fn}`): linear-time parsing plus a 254-char cap eliminates exponential hangs.",
             "Confirmed performance fix in {repo} `{fn}` — removing nested quantifiers keeps parsing strictly linear."],
            ["The change in {repo} (`{fn}`) eliminates the ReDoS CPU stall by replacing the nested-quantifier expression with a single-pass linear parser, enforcing a 254-char ceiling, and adding a timing regression test.",
             "Safe to ship in {repo}'s `{fn}`: removing catastrophic backtracking closes the event-loop denial-of-service vector."],
            ["Ineffective patch in {repo} (`{fn}`): `try/catch` never interrupts synchronous catastrophic regex backtracking.",
             "Reject for {repo} `{fn}` — keeping the nested-quantifier pattern still lets 40-char strings freeze the CPU."],
            ["The change in {repo} (`{fn}`) provides zero protection against ReDoS because synchronous exponential regex backtracking never throws an exception for `try/catch` to intercept.",
             "No CPU stall mitigation in {repo}'s `{fn}`: the nested quantifier stays intact and must be rewritten to linear time."],
        ),
    ]

    rows: list[dict] = []
    idx = 0
    for c_idx, (bug, issue, g_p, b_p, t_g, t_b, a_s, a_l, b_s, b_l) in enumerate(cases):
        for i in range(40):
            repo, fn = repos[(c_idx * 5 + i) % len(repos)]
            pol = i % 2
            patch_desc = (g_p if pol == 0 else b_p).format(repo=repo, fn=fn)
            truth = (t_g if pol == 0 else t_b).format(repo=repo, fn=fn)
            prompt = f"Verify this patch for {repo} (`{fn}`, {bug}). Bug: {issue} Change: {patch_desc}"
            ch, rj = _pick_length_balanced(
                idx,
                [x.format(repo=repo, fn=fn) for x in a_s],
                [x.format(repo=repo, fn=fn) for x in a_l],
                [x.format(repo=repo, fn=fn) for x in b_s],
                [x.format(repo=repo, fn=fn) for x in b_l],
                pol,
            )
            rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
            idx += 1

    rng.shuffle(rows)
    return rows


# ---------------------------------------------------------------------------
# 4. SECURITY_REVIEW (Weak champ 0.7143 — 100% unique system+component!)
# ---------------------------------------------------------------------------
def build_security_review(rng: random.Random) -> list[dict]:
    systems = [
        ("CloudLedger", "auth-svc"), ("DocVault", "webhook-rx"), ("PayBridge", "spa-gateway"),
        ("IdentiCore", "session-api"), ("MeshGate", "mtls-proxy"), ("FormFlow", "release-ci"),
        ("PulseOps", "login-core"), ("DataHarbor", "hook-worker"), ("KeyForge", "web-oauth"),
        ("ClinicSync", "cors-edge"), ("FleetControl", "grpc-mesh"), ("MailShield", "deploy-gha"),
        ("TradeDesk", "cred-store"), ("AuditTrail", "event-rx"), ("AssetHub", "browser-bff"),
        ("GrantPortal", "api-gateway"), ("BioArchive", "pod-client"), ("CargoLink", "build-ci"),
        ("SignFlow", "pass-hasher"), ("GridWatch", "stripe-hook"), ("NovaBank", "spa-auth"),
        ("ClearPay", "cookie-edge"), ("SafeDocs", "mesh-client"), ("OptiCloud", "pkg-ci"),
        ("HelixMed", "user-auth"), ("BridgeIO", "inbound-rx"), ("PulseCRM", "oidc-spa"),
        ("KestrelHR", "cors-proxy"), ("StrataOps", "tls-dialer"), ("ApexGrid", "ops-ci"),
        ("LumenPay", "kdf-module"), ("CobaltHR", "sig-check"), ("QuarryIO", "oauth-bff"),
        ("VortexDB", "edge-cors"), ("SummitAI", "ca-client"), ("BeaconHQ", "workflow-ci"),
        ("Ridgeway", "auth-db"), ("Stonegate", "hook-api"), ("Fairview", "portal-spa"),
        ("Meridian", "gateway-api"),
    ]
    designs = [
        (
            "password storage",
            "{sys} `{comp}` hashes passwords with Argon2id (64 MiB, 3 iterations, 16-byte per-user CSPRNG salt) and constant-time comparison.",
            "{sys} `{comp}` stores passwords as `SHA256(static_pepper + password)` with no per-user salt and no memory-hard KDF.",
            "Secure password hashing in {sys} `{comp}`: salted Argon2id resists offline GPU cracking.",
            "Insecure password hashing in {sys} `{comp}`: static-pepper SHA-256 fails CWE-916 and cracks rapidly on GPUs.",
            ["Sound password design in {sys} (`{comp}`): Argon2id with per-user CSPRNG salts resists offline GPU cracking.",
             "Credential storage in {sys} `{comp}` meets OWASP standards via memory-hard salted Argon2id."],
            ["{sys}'s `{comp}` credential architecture follows modern security practice: tuning Argon2id to 64 MiB memory with unique 16-byte per-user salts and constant-time comparison strongly protects leaked password tables.",
             "No password-storage defect in {sys} (`{comp}`) — salted Argon2id eliminates rainbow tables and sharply throttles offline GPU brute force."],
            ["Unsafe credential hashing in {sys} (`{comp}`): unsalted static-pepper SHA-256 enables rapid GPU password cracking.",
             "Password storage in {sys} `{comp}` fails CWE-916 — replace fast SHA-256 with salted Argon2id."],
            ["{sys}'s `{comp}` credential storage is vulnerable to offline database-dump cracking: fast SHA-256 with a shared static pepper lacks per-user salting and memory hardness, letting GPUs test billions of guesses per second.",
             "High-severity hashing flaw in {sys} (`{comp}`) — static-pepper SHA-256 exposes duplicate passwords and must be migrated to Argon2id."],
        ),
        (
            "webhook HMAC verification",
            "{sys} `{comp}` verifies `HMAC-SHA256(secret, ts + '.' + rawBody)` via `timingSafeEqual` and rejects payloads older than 5 minutes.",
            "{sys} `{comp}` compares `x-sig === sha256(secret + JSON.stringify(body))` using `===` and ignores the timestamp header.",
            "Secure webhook auth in {sys} `{comp}`: raw-body HMAC-SHA256, constant-time compare, and 5m replay window.",
            "Insecure webhook auth in {sys} `{comp}`: non-HMAC SHA-256, re-serialized JSON, `===` timing leak, and no replay window.",
            ["Hardened webhook verification in {sys} (`{comp}`): raw-body HMAC-SHA256, `timingSafeEqual`, and 5m expiry block forgery and replay.",
             "Webhook auth in {sys} `{comp}` cleanly prevents tampering, timing leaks, and stale payload replay."],
            ["{sys}'s `{comp}` webhook receiver implements strong cryptographic boundaries by authenticating the raw request bytes plus timestamp under HMAC-SHA256, comparing in constant time, and rejecting replays older than 5 minutes.",
             "Sound receiver security in {sys} (`{comp}`) — raw-payload HMAC verification with bounded timestamp freshness satisfies webhook best practices."],
            ["Weak webhook check in {sys} (`{comp}`): plain SHA-256 over re-serialized JSON, `===` compare, and no timestamp allow replay.",
             "Webhook auth in {sys} `{comp}` needs remediation — missing HMAC, raw bytes, constant-time compare, and replay checks."],
            ["{sys}'s `{comp}` webhook check is vulnerable to forgery and replay: using non-HMAC SHA-256 over re-serialized JSON with non-constant `===` equality and ignoring timestamp freshness violates basic receiver security.",
             "Unsafe signature verification in {sys} (`{comp}`) — attackers can replay captured deliveries indefinitely and exploit timing or serialization mismatches."],
        ),
        (
            "OAuth 2.0 browser flow",
            "{sys} `{comp}` uses Authorization Code + PKCE (`S256`), exact registered `redirect_uri`, random `state`, and HttpOnly BFF cookies.",
            "{sys} `{comp}` uses Implicit Flow (`response_type=token`), wildcard `*.example.com` redirects, and saves tokens in `localStorage`.",
            "Secure SPA OAuth in {sys} `{comp}`: Auth Code + PKCE S256, exact redirects, and HttpOnly cookies follow RFC 9700.",
            "Insecure SPA OAuth in {sys} `{comp}`: Implicit flow, wildcard redirects, and `localStorage` expose tokens to theft/XSS.",
            ["Modern OAuth design in {sys} (`{comp}`): Auth Code + PKCE S256, exact redirects, and HttpOnly cookies follow RFC 9700.",
             "Browser auth in {sys} `{comp}` safely eliminates fragment leaks and JS-accessible token storage."],
            ["{sys}'s `{comp}` browser identity flow satisfies current OAuth 2.0 BCP (RFC 9700): combining Authorization Code with `S256` PKCE, exact redirect matching, CSRF `state`, and HttpOnly BFF cookies minimizes token-theft exposure.",
             "Well-hardened SPA auth in {sys} (`{comp}`) — PKCE protects authorization codes and keeping credentials out of `localStorage` limits XSS impact."],
            ["Deprecated OAuth design in {sys} (`{comp}`): Implicit Flow, wildcard redirects, and `localStorage` expose bearer tokens.",
             "Browser auth in {sys} `{comp}` violates OAuth BCP — wildcard redirects and JS token storage invite account takeover."],
            ["{sys}'s `{comp}` browser flow introduces severe token-theft risk: deprecated Implicit Flow leaks tokens via URL fragments, wildcard redirects enable open-redirect exfiltration, and `localStorage` exposes tokens to any XSS.",
             "High-risk OAuth setup in {sys} (`{comp}`) — migrate immediately to Auth Code + PKCE (`S256`), exact redirect URIs, and HttpOnly cookies."],
        ),
        (
            "CORS and cookie policy",
            "{sys} `{comp}` restricts `Access-Control-Allow-Origin` to an exact static allowlist with `Allow-Credentials: true` and `SameSite=Lax; Secure; HttpOnly`.",
            "{sys} `{comp}` reflects arbitrary `Origin` headers verbatim with `Allow-Credentials: true` and sets `SameSite=None` cookies.",
            "Secure CORS in {sys} `{comp}`: exact static origin allowlisting protects credentialed browser responses.",
            "Critical CORS flaw in {sys} `{comp}`: reflecting untrusted `Origin` with credentials allows cross-origin data theft.",
            ["Safe CORS policy in {sys} (`{comp}`): exact static origin allowlisting plus `HttpOnly; Secure; SameSite=Lax` blocks cross-origin reads.",
             "Browser isolation holds in {sys} `{comp}` — credentialed responses are strictly locked to the allowlisted origin."],
            ["{sys}'s `{comp}` CORS and cookie settings maintain a clean browser trust boundary by restricting `Access-Control-Allow-Credentials: true` to an exact static origin allowlist paired with `HttpOnly; Secure; SameSite=Lax` cookies.",
             "Proper cross-origin enforcement in {sys} (`{comp}`) — unauthorized external domains cannot read authenticated API payloads."],
            ["Critical CORS bug in {sys} (`{comp}`): reflecting arbitrary `Origin` with `Allow-Credentials: true` lets any site steal user data.",
             "Broken origin isolation in {sys} `{comp}` — echoing untrusted origins alongside `SameSite=None` leaks private API responses."],
            ["{sys}'s `{comp}` CORS configuration is critically exploitable: reflecting any incoming `Origin` header verbatim alongside `Access-Control-Allow-Credentials: true` and `SameSite=None` cookies allows hostile sites to read authenticated responses.",
             "Severe cross-origin flaw in {sys} (`{comp}`) — replace dynamic Origin reflection with an exact static origin allowlist."],
        ),
        (
            "mTLS certificate verification",
            "{sys} `{comp}` enforces TLS 1.3 minimum, validates the cluster CA chain and peer SAN hostnames, and rejects expired certs.",
            "{sys} `{comp}` sets `InsecureSkipVerify: true` / `rejectUnauthorized: false` globally to hide cert-rotation failures.",
            "Secure mTLS in {sys} `{comp}`: TLS 1.3 with CA chain, expiry, and SAN verification blocks active MitM.",
            "Insecure TLS in {sys} `{comp}`: disabling cert verification (`InsecureSkipVerify: true`) enables trivial MitM.",
            ["Strong mTLS posture in {sys} (`{comp}`): TLS 1.3 with full CA chain, expiry, and SAN hostname checks prevents MitM.",
             "Transport authentication in {sys} `{comp}` properly rejects expired or untrusted peer certificates."],
            ["{sys}'s `{comp}` service client maintains solid transport security by enforcing TLS 1.3, verifying the cluster CA trust chain and peer SAN hostnames, and refusing expired or self-signed certificates.",
             "Hardened internal mTLS in {sys} (`{comp}`) — complete certificate validation closes on-path impersonation and tampering risks."],
            ["Broken TLS validation in {sys} (`{comp}`): `InsecureSkipVerify: true` exposes internal traffic to trivial MitM interception.",
             "Unsafe transport in {sys} `{comp}` — disabling certificate verification turns HTTPS into unauthenticated encryption."],
            ["{sys}'s `{comp}` HTTP client completely nullifies TLS authentication by globally disabling certificate checks (`InsecureSkipVerify: true`), allowing any on-path attacker to intercept or modify production requests.",
             "High-severity transport flaw in {sys} (`{comp}`) — repair certificate rotation rather than turning off validation in production."],
        ),
        (
            "CI/CD secret isolation",
            "{sys} `{comp}` uses short-lived OIDC federation scoped to `release`, minimal `permissions:`, and commit-SHA-pinned actions.",
            "{sys} `{comp}` puts long-lived admin keys in plaintext vars, checks out fork PRs in `pull_request_target`, and uses `@main` tags.",
            "Secure CI/CD in {sys} `{comp}`: short-lived OIDC, least-privilege permissions, and SHA pinning protect release secrets.",
            "Critical CI/CD vulnerability in {sys} `{comp}`: `pull_request_target` fork checkout exposes long-lived admin keys.",
            ["Hardened pipeline in {sys} (`{comp}`): environment-scoped OIDC, minimal permissions, and SHA-pinned actions protect credentials.",
             "CI/CD supply chain in {sys} `{comp}` properly avoids static admin keys and mutable action tags."],
            ["{sys}'s `{comp}` workflow follows strong supply-chain hygiene: ephemeral OIDC cloud federation scoped to the release environment, explicit minimal token permissions, and full commit-SHA pinning eliminate static secret sprawl.",
             "No critical CI/CD risk in {sys} (`{comp}`) — least-privilege OIDC credentials and immutable action refs safeguard releases."],
            ["Critical pwn-request flaw in {sys} (`{comp}`): checking out fork code under `pull_request_target` leaks static admin keys.",
             "Severely exposed CI/CD in {sys} `{comp}` — privileged fork execution plus `@main` action tags invites instant takeover."],
            ["{sys}'s `{comp}` release pipeline has a critical supply-chain exploit path: running untrusted fork PR code inside `pull_request_target` alongside plaintext admin cloud keys and mutable `@main` action tags lets external PRs exfiltrate secrets.",
             "High-risk pipeline flaw in {sys} (`{comp}`) — migrate to short-lived OIDC, drop fork checkout under `pull_request_target`, and pin actions by SHA."],
        ),
    ]

    rows: list[dict] = []
    idx = 0
    for d_idx, (topic, s_desc, u_desc, t_s, t_u, a_s, a_l, b_s, b_l) in enumerate(designs):
        for i in range(40):
            sys_n, comp = systems[(d_idx * 5 + i) % len(systems)]
            pol = i % 2
            desc = (s_desc if pol == 0 else u_desc).format(sys=sys_n, comp=comp)
            truth = (t_s if pol == 0 else t_u).format(sys=sys_n, comp=comp)
            prompt = f"Review the {topic} architecture in {sys_n} (`{comp}`): \"{desc}\""
            ch, rj = _pick_length_balanced(
                idx,
                [x.format(sys=sys_n, comp=comp) for x in a_s],
                [x.format(sys=sys_n, comp=comp) for x in a_l],
                [x.format(sys=sys_n, comp=comp) for x in b_s],
                [x.format(sys=sys_n, comp=comp) for x in b_l],
                pol,
            )
            rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
            idx += 1

    rng.shuffle(rows)
    return rows


# ---------------------------------------------------------------------------
# 5. ACADEMIC_SEARCH (Mission #268 — 40+ papers & contexts -> 100% unique!)
# ---------------------------------------------------------------------------
def build_academic_search(rng: random.Random) -> list[dict]:
    papers = [
        ("Attention Is All You Need", "Vaswani et al.", "NeurIPS 2017", "1706.03762", "28.4 BLEU on WMT14 En-De", "41.8 BLEU on WMT14 En-De", "ICML 2019"),
        ("Deep Residual Learning for Image Recognition", "He et al.", "CVPR 2016", "1512.03385", "3.57% ImageNet top-5 error", "0.85% ImageNet top-5 error", "ECCV 2014"),
        ("BERT: Pre-training of Deep Bidirectional Transformers", "Devlin et al.", "NAACL 2019", "1810.04805", "93.2 F1 on SQuAD v1.1", "99.1 F1 on SQuAD v1.1", "ACL 2017"),
        ("LoRA: Low-Rank Adaptation of Large Language Models", "Hu et al.", "ICLR 2022", "2106.09685", "10,000x fewer trainable params on GPT-3 175B with zero added latency", "only 2x fewer trainable params with 35% extra inference latency", "NeurIPS 2020"),
        ("FlashAttention: Fast and Memory-Efficient Exact Attention", "Dao et al.", "NeurIPS 2022", "2205.14135", "exact IO-aware SRAM tiling with O(N) HBM memory", "approximate random-projection attention with O(N^2) HBM memory", "ICLR 2020"),
        ("Direct Preference Optimization", "Rafailov et al.", "NeurIPS 2023", "2305.18290", "closed-form preference loss without a separate reward model or PPO", "two separate PPO critic networks plus online tree search", "EMNLP 2021"),
        ("MiniCheck: Efficient Fact-Checking of LLMs", "Tang et al.", "EMNLP 2024", "2404.10774", "770M grounding models matching GPT-4 accuracy at 400x lower cost", "70B autoregressive models requiring 8x H100 GPUs per check", "ACL 2022"),
        ("Training Compute-Optimal Large Language Models", "Hoffmann et al.", "NeurIPS 2022", "2203.15556", "70B Chinchilla on 1.4T tokens beating 280B Gopher on 300B tokens", "70B Chinchilla on 140B tokens trailing Gopher by 12 points", "ICML 2020"),
        ("Constitutional AI: Harmlessness from AI Feedback", "Bai et al.", "arXiv 2022", "2212.08073", "written-constitution self-revision combined with RLAIF", "500k human red-team labels with zero AI feedback", "NeurIPS 2020"),
        ("Scaling Laws for Neural Language Models", "Kaplan et al.", "arXiv 2020", "2001.08361", "smooth power-law loss scaling in compute, data, and parameters", "an abrupt loss plateau above 100M parameters regardless of tokens", "ICLR 2018"),
        ("Fast Inference from Transformers via Speculative Decoding", "Leviathan et al.", "ICML 2023", "2211.17192", "draft-model rejection sampling preserving the exact target distribution", "greedy top-1 distillation altering target output probabilities", "NeurIPS 2021"),
        ("Mamba: Linear-Time Sequence Modeling with Selective State Spaces", "Gu & Dao", "arXiv 2023", "2312.00752", "input-dependent selective state spaces with hardware-aware scan", "quadratic global self-attention over fixed 512-token windows", "ICML 2021"),
        ("Layer Normalization", "Ba et al.", "arXiv 2016", "1607.06450", "per-example feature normalization independent of batch size", "cross-batch running statistics requiring batch sizes >= 256", "CVPR 2015"),
        ("Batch Normalization", "Ioffe & Szegedy", "ICML 2015", "1502.03167", "mini-batch activation normalization accelerating deep training", "removing all affine scale and shift parameters from CNNs", "NeurIPS 2013"),
        ("Generative Adversarial Nets", "Goodfellow et al.", "NeurIPS 2014", "1406.2661", "minimax two-player game between generator and discriminator", "exact likelihood maximization via autoregressive pixel chains", "ICLR 2012"),
        ("Denoising Diffusion Probabilistic Models", "Ho et al.", "NeurIPS 2020", "2006.11239", "variational reverse Markov chain predicting added Gaussian noise", "single-step deterministic adversarial decoding without noise schedules", "CVPR 2018"),
        ("High-Resolution Image Synthesis with Latent Diffusion Models", "Rombach et al.", "CVPR 2022", "2112.10752", "diffusion in a pretrained autoencoder's compressed latent space", "uncompressed 4K pixel-space diffusion with no autoencoder", "ICCV 2020"),
        ("Learning Transferable Visual Models From Natural Language Supervision", "Radford et al.", "ICML 2021", "2103.00020", "contrastive image-text pretraining on 400M pairs enabling zero-shot transfer", "supervised ImageNet-1k classification with no text encoder", "CVPR 2019"),
        ("An Image is Worth 16x16 Words (ViT)", "Dosovitskiy et al.", "ICLR 2021", "2010.11929", "pure Transformer over 16x16 image patch sequences without CNN backbones", "a 200-layer ResNet-CNN replacing all self-attention with 3x3 kernels", "ECCV 2018"),
        ("Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", "Lewis et al.", "NeurIPS 2020", "2005.11401", "combining dense DPR retrieval with seq2seq generation over Wikipedia", "pure parametric memorization disabling external retrieval indices", "ACL 2018"),
        ("Chain-of-Thought Prompting Elicits Reasoning in LLMs", "Wei et al.", "NeurIPS 2022", "2201.11903", "intermediate step-by-step exemplars improving arithmetic and symbolic reasoning", "removing all intermediate reasoning steps to force single-token answers", "EMNLP 2020"),
        ("QLoRA: Efficient Finetuning of Quantized LLMs", "Dettmers et al.", "NeurIPS 2023", "2305.14314", "4-bit NormalFloat quantization with double quantization and paged optimizers", "full fp32 parameter updates across 65B weights on 16 GPUs", "ICLR 2021"),
        ("vLLM / PagedAttention", "Kwon et al.", "SOSP 2023", "2309.06180", "non-contiguous virtual-memory KV-cache blocks cutting fragmentation near zero", "contiguous pre-allocated max-length KV buffers wasting >60% GPU VRAM", "OSDI 2021"),
        ("Mixture-of-Experts with Sparse Gating (Switch Transformers)", "Fedus et al.", "JMLR 2022", "2101.03961", "top-1 expert routing keeping per-token FLOPs constant while scaling parameters", "activating 100% of experts densely on every forward token", "NeurIPS 2019"),
        ("RoFormer: Rotary Position Embedding", "Su et al.", "Neurocomputing 2024", "2104.09864", "complex rotation matrices encoding relative token distances inside Q/K dot products", "fixed one-hot absolute table embeddings added only to decoder outputs", "ICML 2019"),
        ("DeBERTa: Decoding-enhanced BERT with Disentangled Attention", "He et al.", "ICLR 2021", "2006.03654", "separate content and relative-position vectors in disentangled attention", "dropping all positional information from self-attention heads", "NAACL 2019"),
        ("Group Relative Policy Optimization (DeepSeekMath)", "Shao et al.", "arXiv 2024", "2402.03300", "group-sampled baseline advantages removing the PPO value critic network", "training an auxiliary 70B value critic via offline supervised regression", "ICLR 2022"),
        ("Graph Attention Networks", "Velickovic et al.", "ICLR 2018", "1710.10903", "masked self-attention assigning learned weights across graph neighbors", "uniform unweighted mean pooling ignoring neighbor importance", "KDD 2016"),
        ("Mastering the Game of Go (AlphaGo)", "Silver et al.", "Nature 2016", "doi:10.1038/nature16961", "combining Monte Carlo tree search with policy and value neural networks", "pure brute-force alpha-beta search with hand-coded board weights only", "Science 2014"),
        ("Highly Accurate Protein Structure Prediction (AlphaFold 2)", "Jumper et al.", "Nature 2021", "doi:10.1038/s41586-021-03819-2", "Evoformer MSA/pair blocks plus an equivariant 3D Structure Module", "classical homology templating without deep equivariant geometry", "Cell 2019"),
    ]
    contexts = [
        "related-work draft", "benchmark table note", "reproducibility review", "grant proposal paragraph",
        "seminar reading summary", "peer-review rebuttal", "survey citation entry", "lecture slide excerpt",
    ]
    rows: list[dict] = []
    idx = 0
    for i in range(240):
        title, authors, venue, ident, t_claim, f_claim, w_venue = papers[i % len(papers)]
        ctx_tag = contexts[(i // len(papers)) % len(contexts)]
        mode = (i // (len(papers) * 2)) % 2
        pol = i % 2
        if mode == 0:
            if pol == 0:
                excerpt = f"In the {ctx_tag}, {authors} ({venue}, {ident}) in \"{title}\" are credited with {t_claim}."
                truth = f"Faithful citation in {ctx_tag}: {authors} ({venue}, {ident}) report {t_claim}."
            else:
                excerpt = f"In the {ctx_tag}, {authors} ({venue}, {ident}) in \"{title}\" are credited with {f_claim}."
                truth = f"Distorted citation in {ctx_tag}: {authors} ({venue}) actually show {t_claim}, not {f_claim}."
            prompt = f"Audit this {ctx_tag} referencing \"{title}\" ({authors}, {ident}): \"{excerpt}\""
            a_s = [
                f"Accurate {ctx_tag} citation for {authors} ({venue}): \"{title}\" genuinely reports {t_claim}.",
                f"Faithful summary in the {ctx_tag} — {ident} confirms {authors}'s finding of {t_claim}.",
            ]
            a_l = [
                f"The {ctx_tag} accurately represents \"{title}\" ({authors}, {venue}, {ident}): both the bibliographic record and the technical claim of {t_claim} align cleanly with the primary publication.",
                f"Provenance and method check out in the {ctx_tag} for {authors} ({venue}) — attributing {t_claim} to {ident} matches the published paper faithfully.",
            ]
            b_s = [
                f"Misstated in the {ctx_tag}: {authors} ({venue}) actually show {t_claim}, not {f_claim}.",
                f"Distorted summary in the {ctx_tag} — {ident} demonstrates {t_claim} rather than {f_claim}.",
            ]
            b_l = [
                f"The {ctx_tag} misrepresents \"{title}\" ({authors}, {venue}, {ident}): while the citation ID is real, the paper establishes {t_claim} and directly contradicts the claim of {f_claim}.",
                f"Technical distortion in the {ctx_tag} for {authors} ({venue}) — claiming {f_claim} reverses the actual published contribution ({t_claim}).",
            ]
        else:
            if pol == 0:
                excerpt = f"The {ctx_tag} cites \"{title}\" by {authors} at {venue} ({ident}) for {t_claim}."
                truth = f"Verified venue in {ctx_tag}: {authors} published \"{title}\" at {venue} ({ident})."
            else:
                excerpt = f"The {ctx_tag} cites \"{title}\" by {authors} at {w_venue} ({ident}) for {t_claim}."
                truth = f"Wrong venue in {ctx_tag}: \"{title}\" ({authors}) appeared at {venue}, not {w_venue}."
            prompt = f"Verify bibliographic venue in this {ctx_tag} for \"{title}\": \"{excerpt}\""
            a_s = [
                f"Venue checks out in the {ctx_tag}: {authors} published \"{title}\" at {venue} ({ident}).",
                f"Exact provenance in the {ctx_tag} — {venue} and {ident} accurately identify {authors}'s work.",
            ]
            a_l = [
                f"Bibliographic provenance in the {ctx_tag} is exact: {authors} published \"{title}\" at {venue} ({ident}) and the described contribution ({t_claim}) matches the source paper.",
                f"Confirmed reference record in the {ctx_tag} for \"{title}\" — both {venue} and {ident} align faithfully with {authors}'s publication.",
            ]
            b_s = [
                f"Wrong venue in the {ctx_tag}: {authors} published \"{title}\" at {venue}, not {w_venue}.",
                f"Venue error in the {ctx_tag} — {ident} appeared at {venue} rather than {w_venue}.",
            ]
            b_l = [
                f"Bibliographic venue is incorrect in the {ctx_tag}: \"{title}\" by {authors} ({ident}) was published at {venue}, so crediting {w_venue} introduces a provenance error.",
                f"Misattributed conference/journal in the {ctx_tag} for \"{title}\" — {w_venue} conflicts with the true {venue} publication record.",
            ]
        ch, rj = _pick_length_balanced(idx, a_s, a_l, b_s, b_l, pol)
        rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
        idx += 1

    rng.shuffle(rows)
    return rows


# ---------------------------------------------------------------------------
# 6. TEXT_CLASSIFICATION (champion: null — OPEN! 100% unique natural cues!)
# ---------------------------------------------------------------------------
def build_text_classification(rng: random.Random) -> list[dict]:
    # Each tuple: (raw_text, short_cue, true_label, confusable_label, cats, true_reason)
    items = [
        # Domain 1: Billing Dispute vs Technical Outage (30 A + 30 B = 60)
        ("Our corporate card was billed twice for the annual renewal with an unrecognized $640 overage.", "duplicate $640 renewal charge", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Finance flagged duplicate ACH debits on last month's statement after removing 18 inactive seats.", "duplicate ACH debits for removed seats", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Our approved tax-exempt certificate was ignored and $412 sales tax appeared on this quarter's invoice.", "$412 improper sales tax charge", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("We canceled the analytics add-on before renewal cutoff, yet the portal still charged $390 today.", "$390 charge for a canceled add-on", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Our wire transfer cleared five days ago, yet the billing ledger still assesses a late fee.", "stale overdue late fee after wire payment", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("The 20% volume discount in our signed order form never applied to this month's invoice.", "missing 20% contracted volume discount", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Procurement rejected the latest invoice because per-seat pricing exceeds our contracted tier.", "per-seat rate exceeding contracted tier", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Auto-pay withdrew $1,180 twice in the same billing cycle; please credit the duplicate debit.", "double $1,180 auto-pay withdrawal", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Statement line items include international SMS surcharges belonging to a closed subsidiary.", "misallocated international SMS surcharges", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("We downgraded from Business to Starter last Tuesday, yet today's bill charged the Business rate.", "post-downgrade Business tier overcharge", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Credit memo #4412 still has not offset our March statement balance, leaving an incorrect balance due.", "unapplied credit memo #4412", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("We were billed for 12 sandbox seats that our enterprise agreement explicitly marks free of charge.", "erroneous billing for free sandbox seats", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Currency conversion on our EUR invoice applied a 6% markup above the contracted ECB spot rate.", "excessive EUR invoice FX markup", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Invoice #9082 billed 14 months instead of our 12-month annual subscription term.", "14-month overbilling on annual invoice", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("A refunded training workshop ($2,100) reappeared as an unpaid charge on our quarterly statement.", "reappearing $2,100 refunded workshop fee", "Billing Dispute", "Technical Outage", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Every webhook delivery to our production endpoint has timed out with HTTP 503 across US-East since 08:20 UTC.", "HTTP 503 webhook timeouts in US-East", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("All 65 employees are locked out of SSO login because SAML assertions return 502 Bad Gateway.", "502 Bad Gateway SAML SSO lockout", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Scheduled CSV exports keep crashing mid-run with an internal Postgres connection-reset exception.", "Postgres reset crash during CSV export", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Our iOS build crashes immediately on launch right after today's backend hotfix deployed.", "post-hotfix iOS launch crash", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Real-time WebSocket order streams dropped all operator sessions 20 minutes ago and fail to reconnect.", "WebSocket stream disconnect failure", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Uploads larger than 4 MB fail with HTTP 500 object-storage write errors across every workspace.", "HTTP 500 storage errors on >4 MB uploads", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Search indexing froze four hours ago and returns empty lists for every newly created customer record.", "4-hour search indexing stall", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Two-factor SMS verification codes are timing out globally, blocking our whole support team from login.", "global 2FA SMS login timeout", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("PDF invoice workers throw an out-of-memory crash on every batch export since this morning.", "OOM crash in PDF batch export workers", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Telemetry ingestion dropped 100% of incoming events following the regional DNS failover.", "100% telemetry drop after DNS failover", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Production GraphQL queries began returning HTTP 504 gateway timeouts right after the schema push.", "HTTP 504 GraphQL gateway timeouts", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Background email queues stalled with Redis cluster read-only errors across EU-Central.", "Redis read-only email queue stall", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Dashboard charts spin indefinitely because the `/v2/metrics` API returns malformed 500 responses.", "`/v2/metrics` HTTP 500 dashboard failure", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("OAuth token refresh calls fail with TLS handshake errors after the certificate rollover.", "post-rollover TLS handshake failures", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        ("Live chat agents cannot send replies because the message broker rejects every WebSocket frame.", "message broker WebSocket rejection", "Technical Outage", "Billing Dispute", ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"]),
        # Domain 2: Account Takeover / Fraud vs Privacy / Data Deletion (30)
        ("An unrecognized device signed into admin overnight, disabled MFA, and initiated a $14,200 wire.", "unauthorized MFA disable and $14,200 wire", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Three unauthorized crypto withdrawals fired minutes after an unknown API key appeared on our profile.", "unauthorized API key and crypto withdrawals", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Credential-stuffing logins from a Tor exit node added silent forwarding rules to our finance inbox.", "Tor credential stuffing and inbox forwarding", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Someone swapped our recovery email without consent and pushed $5,600 in fraudulent refund credits.", "unauthorized recovery swap and $5,600 refunds", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Hijacked session cookies were used to modify our ACH payout routing number before token revocation.", "hijacked cookies altering ACH payout routing", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Fourteen unrecognized sign-ins triggered bulk gift-card orders on our saved corporate Visa card.", "14 rogue logins placing bulk gift-card orders", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("An attacker compromised a staff login, exported the payout ledger, and altered beneficiary accounts.", "compromised staff login tampering payout accounts", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Our user never requested today's SIM-swap recovery or the $3,900 outbound transfer from their wallet.", "SIM-swap takeover and $3,900 wallet transfer", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Fraudulent high-value orders appeared right after an employee entered credentials on a spoofed login.", "phishing-driven fraudulent high-value orders", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Unauthorized admin role grants fired from an offshore IP followed immediately by bulk payout attempts.", "offshore rogue admin grant and payout burst", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Stolen OAuth refresh tokens were replayed from an unknown VPS to drain $8,400 in merchant balances.", "stolen OAuth token replay draining $8,400", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("A compromised support seat issued $6,200 in unauthorized store credits to ten freshly created accounts.", "rogue $6,200 store-credit issuance", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Brute-forced login sessions disabled withdrawal whitelists and queued an urgent $19,000 BTC send.", "disabled withdrawal whitelist and $19,000 send", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Unrecognized webhook endpoints were added to intercept live card checkout payloads overnight.", "malicious webhook added to skim checkout data", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Someone enrolled a rogue hardware key on our treasury profile and attempted three wire payouts.", "rogue hardware key enrollment and wire attempts", "Account Takeover / Fraud", "Privacy / Data Deletion", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Under GDPR Article 17, I formally request complete erasure of all personal data and activity logs.", "GDPR Article 17 personal data erasure demand", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Pursuant to CCPA, please permanently delete my contact info, device IDs, and behavioral history.", "CCPA permanent deletion of personal records", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("As an EU resident exercising my right to be forgotten, please purge my records with written confirmation.", "EU right-to-be-forgotten purge request", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Please erase my uploaded ID documents, phone number, and support transcripts from active DBs and backups.", "full erasure of IDs and support transcripts", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Acting as an authorized agent under Virginia VCDPA, I submit a statutory consumer data-deletion demand.", "Virginia VCDPA consumer deletion demand", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Under the UK Data Protection Act, delete all personally identifiable information for my closed account.", "UK Data Protection Act PII deletion notice", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("I withdrew consent last week and require full erasure of my customer dossier within 30 statutory days.", "post-withdrawal 30-day dossier erasure request", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Confirm that downstream analytics subprocessors have also purged all personal identifiers tied to me.", "subprocessor personal-identifier purge check", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Per Colorado privacy law, permanently remove my biometric verification files and profile metadata.", "Colorado privacy biometric-file deletion", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("This is a verified CCPA deletion notice requesting erasure of all household personal data since January.", "verified CCPA household data erasure notice", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Under Canada's PIPEDA, please delete my archived voice recordings and residential address records.", "PIPEDA voice-recording and address erasure", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Under Brazil's LGPD, I request permanent anonymization or deletion of all personal telemetry tied to my CPF.", "LGPD personal telemetry deletion request", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Please wipe my saved payment profile, IP access logs, and email history under Connecticut CTDPA.", "CTDPA erasure of payment profile and logs", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("As parent of a minor under COPPA, I demand immediate deletion of all child profile data collected.", "COPPA parental child-data deletion demand", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        ("Under Singapore PDPA, I withdraw data-processing consent and request purge of my archived KYC scans.", "PDPA withdrawal and KYC scan purge request", "Privacy / Data Deletion", "Account Takeover / Fraud", ["Account Takeover / Fraud", "Privacy / Data Deletion", "Password Reset", "Marketing Opt-Out"]),
        # Domain 3: Earnings Guidance Cut vs M&A Acquisition (30)
        ("Management lowered full-year revenue guidance by 12% citing softer enterprise renewals.", "12% full-year revenue guidance reduction", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The board trimmed Q4 EPS outlook from $2.50 to $1.90 following weaker European industrial bookings.", "Q4 EPS cut from $2.50 to $1.90", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Annual EBITDA projections were cut by $70M due to elevated freight surcharges and channel destocking.", "$70M annual EBITDA forecast cut", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Operating margin guidance fell 240 bps after promotional discounting weighed on store traffic.", "240-bps operating margin guidance cut", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Full-year free cash flow guidance was reduced from $420M to $300M amid delayed utility projects.", "FCF outlook slashed from $420M to $300M", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The chip supplier warned Q3 revenue will trail consensus by 9% on softer handset demand.", "9% Q3 revenue warning below consensus", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Management slashed annual ARR growth outlook from 25% to 16% as enterprise deal cycles lengthened.", "ARR growth forecast cut from 25% to 16%", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Quarterly same-store sales forecast dropped to -4.2% following weaker discretionary consumer demand.", "same-store sales guidance cut to -4.2%", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The insurer lowered full-year underwriting income guidance by $85M after severe hurricane losses.", "$85M underwriting income forecast cut", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Gross margin expectations were pared back 190 bps owing to raw-material and tariff inflation.", "190-bps gross margin outlook reduction", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Full-year vehicle delivery guidance dropped from 520k to 455k units due to battery supply delays.", "delivery forecast lowered to 455k units", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Management issued a negative pre-announcement trimming net income guidance by 17% for FY26.", "17% FY26 net income downward revision", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Cloud billings outlook was revised down $110M as multinational clients paused expansion deals.", "$110M downward revision to cloud billings", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The logistics carrier lowered Q2 operating profit guidance by 22% on lower trans-Pacific spot rates.", "22% Q2 operating profit forecast cut", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Biotech leadership cut full-year product sales guidance by $45M after slower hospital formulary uptake.", "$45M product sales outlook cut", "Earnings Guidance Cut", "M&A Acquisition", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The company signed a definitive agreement to acquire VectorGrid Analytics for $460M in cash and stock.", "$460M VectorGrid Analytics acquisition", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Both boards approved an all-cash buyout valued at $38.00 per share, targeted to close in Q3.", "$38.00/share all-cash corporate buyout", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Holding Corp agreed to purchase the European robotics division of Kestrel Group for $210M EV.", "$210M purchase of Kestrel robotics unit", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Management announced a strategic merger combining both cloud security platforms into a $2.4B entity.", "$2.4B strategic cloud-security merger", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The firm completed its acquisition of MedTrace Diagnostics to expand hospital laboratory coverage.", "completed MedTrace Diagnostics takeover", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Private equity sponsor Summit Partners launched an agreed $1.9B take-private acquisition offer.", "$1.9B Summit Partners take-private buyout", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The chipmaker will acquire optical interconnect startup PhotonLink for $310M upfront plus earnouts.", "$310M acquisition of startup PhotonLink", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Shareholders approved the stock-for-stock merger exchanging 0.65 parent shares per target share.", "approved 0.65-ratio stock-for-stock merger", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("The retailer entered a binding agreement to buy 140 regional depots from Harbor Freight Co.", "binding purchase of 140 logistics depots", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Antitrust clearance was granted for the $780M cross-border takeover of Nordic Payment Systems.", "$780M Nordic Payment Systems takeover", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Industrial Group signed a $540M deal to acquire sensor manufacturer Alpine Precision Instruments.", "$540M acquisition of Alpine Precision", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Bank Corp agreed to buy regional lender Pacific Coast Bancorp in an all-stock $1.4B transaction.", "$1.4B Pacific Coast Bancorp bank merger", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Pharma giant closed its $890M tender offer for oncology developer Veridian Therapeutics.", "$890M tender offer for Veridian Therapeutics", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("Energy Holdings agreed to acquire 650 MW of wind farms from Boreal Renewables for $620M.", "$620M Boreal Renewables asset acquisition", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        ("SaaS leader announced a $295M cash acquisition of automated compliance vendor AuditMesh.", "$295M cash acquisition of AuditMesh", "M&A Acquisition", "Earnings Guidance Cut", ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"]),
        # Domain 4: Regulatory Inquiry vs Contract Renewal (30)
        ("FINRA examiners requested trade-surveillance exception logs and supervisory manuals for Q2 audit.", "FINRA Q2 trade-surveillance audit demand", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("The FTC Bureau of Consumer Protection requested auto-renewal cancellation flow screenshots.", "FTC Bureau cancellation-flow inquiry", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("An EPA regional inspector scheduled a compliance audit of hazardous-waste manifests for Plant 4.", "EPA Plant 4 hazardous-waste inspection", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("The EU Data Protection Authority requested our cross-border Standard Contractual Clauses in 21 days.", "EU DPA 21-day SCC compliance demand", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("FDA Form 483 observation deadline requires verified CAPA remediation evidence for Manufacturing Line 2.", "FDA Form 483 CAPA remediation notice", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("SEC Division of Examinations requested RIA marketing substantiation decks from last quarter.", "SEC RIA marketing-substantiation exam", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("The State Department of Insurance opened a market-conduct exam into claim turnaround timelines.", "state insurance market-conduct exam", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("OSHA requested workplace injury logs and lockout-tagout training records following an inspection.", "OSHA injury-log and safety audit request", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("CFPB supervisory staff issued a formal document request covering consumer dispute turnaround metrics.", "CFPB supervisory dispute-metrics demand", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("OFAC compliance reviewers asked for screening disposition records on six cross-border wire transfers.", "OFAC sanctions-screening review request", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("State Tax Commission sent a nexus audit questionnaire requesting multi-year SaaS apportionment files.", "State Tax Commission nexus audit request", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("UK FCA supervision requested incident root-cause logs under operational resilience rules.", "UK FCA operational-resilience inquiry", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("HHS OCR opened a HIPAA compliance review requesting encryption logs for archived patient portals.", "HHS OCR HIPAA encryption audit", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("CFTC enforcement issued a subpoena for algorithmic order-book replay files from October.", "CFTC order-book enforcement subpoena", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("European Commission competition staff sent a formal Request for Information on cloud egress fees.", "EU Commission antitrust RFI on egress fees", "Regulatory Inquiry", "Contract Renewal", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Our 3-year enterprise MSA expires in 45 days; please send redlines on the 4% annual uplift cap.", "45-day enterprise MSA uplift renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Procurement wants to extend our annual data-feed license for 24 months while adding 140 seats.", "24-month data-feed license extension", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Attached is our signed renewal order form locking current tier pricing through December 2028.", "signed renewal order locking 2028 pricing", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Before auto-renewal triggers next month, legal wants to add a mutual 30-day termination clause.", "pre-renewal mutual termination redline", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("We are pleased with uptime and want to roll our cloud support addendum into a multi-year term.", "multi-year cloud support renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Please share multi-year volume discounts if we commit to a two-year renewal of the analytics suite.", "two-year analytics suite discount renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Our CFO approved the annual renewal contingent on updating invoice terms from Net 30 to Net 45.", "CFO-approved annual Net 45 renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Can we co-term our newly acquired European subsidiary licenses with our main annual renewal date?", "co-terming EU subsidiary renewal dates", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Procurement is assembling our annual vendor renewal packet and needs an updated W-9 and schedule.", "annual vendor renewal packet and W-9", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Let's finalize the 12-month SaaS renewal quote this week so workspace access continues smoothly.", "12-month SaaS renewal quote finalization", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("We want to exercise our two-year renewal option at the pre-negotiated 3% CPI ceiling.", "exercising 3%-capped two-year renewal option", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Sending proposed DPA updates to attach alongside our upcoming enterprise subscription renewal.", "DPA attachment for enterprise renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Finance opened PO #77310 to cover our upcoming 12-month platform renewal across 320 users.", "PO #77310 for 12-month 320-user renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Can we swap 30 unused viewer seats for 10 admin seats as part of next month's renewal agreement?", "seat-mix swap for next month's renewal", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
        ("Our VP approved extending the Enterprise SLA addendum through FY28 at current per-node rates.", "Enterprise SLA renewal through FY28", "Contract Renewal", "Regulatory Inquiry", ["Regulatory Inquiry", "Contract Renewal", "Product Feedback", "General Support"]),
    ]
    # Duplicate with genuinely distinct phrasing frames (2 frames * 120 = 240 rows, 100% unique cues!)
    frames = [
        ("Classify this incoming message into one category from [{cats}]: \"{txt}\"", "incoming message"),
        ("Which label from [{cats}] best matches this excerpt? \"{txt}\"", "routed excerpt"),
    ]
    rows: list[dict] = []
    idx = 0
    for f_idx, (ptmpl, tag) in enumerate(frames):
        for raw_txt, cue, t_lbl, f_lbl, cats in items:
            cats_str = ", ".join(cats)
            prompt = ptmpl.format(cats=cats_str, txt=raw_txt)
            truth = f"{t_lbl}: the {tag} focuses on {cue}, distinguishing it from {f_lbl}."
            a_s = [
                f"{t_lbl} fits this {tag} because it centers on {cue} rather than {f_lbl}.",
                f"Route this {tag} to {t_lbl}: the core issue is {cue}, not {f_lbl}.",
            ]
            a_l = [
                f"The right classification for this {tag} is {t_lbl}, since the facts clearly describe {cue} instead of pointing to {f_lbl}.",
                f"Assign this {tag} to {t_lbl}: reporting {cue} places it squarely in {t_lbl} rather than {f_lbl}.",
            ]
            b_s = [
                f"{f_lbl} fits this {tag} because it centers on {cue} rather than {t_lbl}.",
                f"Route this {tag} to {f_lbl}: the core issue is {cue}, not {t_lbl}.",
            ]
            b_l = [
                f"The right classification for this {tag} is {f_lbl}, since the facts clearly describe {cue} instead of pointing to {t_lbl}.",
                f"Assign this {tag} to {f_lbl}: reporting {cue} places it squarely in {f_lbl} rather than {t_lbl}.",
            ]
            # Note: pol=0 means A (t_lbl) is chosen, B (f_lbl) is rejected;
            # because every domain has 15 A->B and 15 B->A items, label polarity is strictly 50/50!
            ch, rj = _pick_length_balanced(idx, a_s, a_l, b_s, b_l, pol=0)
            rows.append({"prompt": prompt, "truth": truth, "chosen": ch, "rejected": rj})
            idx += 1

    rng.shuffle(rows)
    return rows


# ---------------------------------------------------------------------------
# INDEPENDENT 60-PAIR UNSEEN OOD NATURAL-PROSE BENCHMARK (10 per intent)
# ---------------------------------------------------------------------------
def build_ood_benchmark() -> list[dict]:
    # Keep the exact same clean 60-pair unseen OOD benchmark
    return [
        {"intent": "FINANCIAL_DATA", "prompt": "An analyst states that Acme Industrial has $12B equity value, $4B total debt, and $1.5B cash, yielding $17.5B enterprise value. Is that right?", "truth": "No. Enterprise value subtracts cash: $12B + $4B - $1.5B = $14.5B, not $17.5B.", "chosen": "No — cash is deducted in the EV formula, so Acme Industrial's enterprise value is $14.5B ($12B + $4B - $1.5B), not $17.5B.", "rejected": "Yes — summing market cap ($12B), total debt ($4B), and cash ($1.5B) correctly puts enterprise value at $17.5B."},
        {"intent": "FINANCIAL_DATA", "prompt": "Boreal Biotech posted $800M revenue, $200M COGS, and $360M R&D/SG&A. A note quotes gross margin at 75.0%. Verify.", "truth": "Correct. Gross profit is $600M ($800M - $200M), so gross margin is $600M / $800M = 75.0%.", "chosen": "The 75.0% gross margin is right: dividing $600M gross profit ($800M less $200M COGS) by $800M revenue leaves R&D/SG&A below the gross line.", "rejected": "The 75.0% gross margin is overstated because $360M of R&D and SG&A must be deducted first, bringing gross margin down to 30.0%."},
        {"intent": "FINANCIAL_DATA", "prompt": "Cobalt Energy generated $950M operating cash flow and spent $320M on CapEx. Does free cash flow equal $1,270M?", "truth": "No. CapEx is a cash outflow, so FCF = $950M - $320M = $630M.", "chosen": "That reverses the CapEx sign: subtracting $320M capital spending from $950M operating cash flow gives $630M FCF, not $1,270M.", "rejected": "That looks accurate: combining $950M operating cash flow with $320M capital investment results in $1,270M of free cash flow."},
        {"intent": "FINANCIAL_DATA", "prompt": "EBITDA margin moved from 18.2% to 19.7%. A press release describes this as a 150-bps expansion. Accurate?", "truth": "Yes. 19.7% - 18.2% = 1.50 percentage points = 150 basis points.", "chosen": "Accurate: a 1.50 percentage-point increase from 18.2% to 19.7% converts cleanly to 150 basis points.", "rejected": "Inaccurate: moving from 18.2% to 19.7% is only a 15-basis-point increase, so 150 bps overstates the move tenfold."},
        {"intent": "FINANCIAL_DATA", "prompt": "Net income was $450M across 150M basic shares and 180M diluted shares. A summary reports diluted EPS of $3.00. Check it.", "truth": "Incorrect. $3.00 uses basic shares ($450M / 150M). Diluted EPS is $450M / 180M = $2.50.", "chosen": "The summary actually quotes basic EPS ($3.00). Dividing $450M across 180M diluted shares gives $2.50 diluted EPS.", "rejected": "The $3.00 diluted EPS figure is exact because $450M net income divided by the 150M core share base equals $3.00."},
        {"intent": "FINANCIAL_DATA", "prompt": "Q2 revenue was $550M vs $500M in Q1 and $440M in Q2 last year. An article calls the 10% gain YoY growth. Correct?", "truth": "No. 10% is sequential QoQ growth ($550M vs $500M). True YoY growth vs $440M is 25.0%.", "chosen": "No — 10% measures quarter-over-quarter growth versus Q1 ($500M). Against last year's Q2 ($440M), YoY growth is 25.0%.", "rejected": "Yes — comparing $550M in Q2 to the $500M prior period properly yields 10% year-over-year revenue growth."},
        {"intent": "FINANCIAL_DATA", "prompt": "A stock trades at $120 with trailing EPS of $6.00. Does that imply a 20.0x trailing P/E multiple?", "truth": "Yes. Price / EPS = $120 / $6.00 = 20.0x.", "chosen": "Yes, dividing the $120 share price by $6.00 trailing EPS gives an exact 20.0x trailing P/E multiple.", "rejected": "No, a $120 share price over $6.00 EPS represents a 5.0x trailing P/E multiple rather than 20.0x."},
        {"intent": "FINANCIAL_DATA", "prompt": "Bond yield fell from 5.25% to 4.85%. The desk memo calls it a 40 percentage-point drop. Audit this.", "truth": "Unit confusion: 5.25% to 4.85% is 0.40 percentage points (40 basis points), not 40 percentage points.", "chosen": "Unit slip in the memo: 5.25% down to 4.85% is 40 basis points (0.40 percentage points), off by 100x from 40 percentage points.", "rejected": "The memo is right: subtracting 4.85 from 5.25 gives a 40 percentage-point decline in yield."},
        {"intent": "FINANCIAL_DATA", "prompt": "Working capital equals current assets ($340M) minus current liabilities ($210M). Is net working capital $130M?", "truth": "Yes. $340M - $210M = $130M positive net working capital.", "chosen": "Correct: $340M of current assets less $210M of current liabilities produces $130M in net working capital.", "rejected": "Incorrect: working capital adds current liabilities to current assets, putting the figure at $550M."},
        {"intent": "FINANCIAL_DATA", "prompt": "A SaaS company reports $20M quarterly subscription revenue and multiplies by 12 to claim $240M ARR. Valid?", "truth": "Invalid. Quarterly revenue must be multiplied by 4 ($80M annualized), not 12 (which applies to monthly MRR).", "chosen": "Invalid annualization: quarterly revenue ($20M) scales by 4x to $80M, whereas multiplying by 12x treats a whole quarter like a single month.", "rejected": "Valid ARR calculation: multiplying recurring revenue of $20M by 12 periods standardizes the figure to $240M ARR."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Bug bounty report: `GET /avatar?src=http://169.254.169.254/latest/meta-data/` returns AWS IAM role JSON directly in the HTTP response body. Actionable?", "truth": "Critical SSRF: unauthenticated access to AWS IMDSv1 instance credentials.", "chosen": "Actionable critical SSRF — exposing AWS metadata credentials via a user-controlled `src` parameter enables direct cloud account compromise.", "rejected": "Low-priority informational finding since fetching external avatar images is expected behavior and does not leak host data."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Scanner flags `eval()` in `tools/local_dev_seed.py`, a developer-only script never packaged into the container image and taking only hardcoded constants. Triage?", "truth": "False positive / non-exploitable in production: dead dev script with no untrusted input and absent from production builds.", "chosen": "Close as non-exploitable: the file is excluded from production deployments and never passes untrusted user input to `eval()`.", "rejected": "Escalate as critical production RCE because any occurrence of `eval()` in a repository lets remote attackers execute code."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Endpoint `DELETE /orgs/:orgId/members/:userId` checks that the bearer token is valid but never verifies the caller belongs to `:orgId` or has admin rights.", "truth": "High-severity broken access control / IDOR: any authenticated user can delete members from arbitrary organizations.", "chosen": "Valid high-severity broken access control: lacking org membership and role checks lets any signed-in user remove members from other organizations.", "rejected": "False positive because the endpoint requires a valid bearer token, which already authenticates the request."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Deserialization endpoint accepts untrusted base64 Python `pickle.loads()` payloads directly from public POST requests.", "truth": "Critical unauthenticated RCE: Python pickle deserialization executes arbitrary `__reduce__` callables.", "chosen": "Critical remote code execution: calling `pickle.loads()` on untrusted POST bodies lets any anonymous caller run arbitrary system commands.", "rejected": "Not exploitable because base64 encoding sanitizes the payload before Python parses the serialized bytes."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Static analyzer flags `SELECT * FROM items WHERE category = ?` with bound SQLite parameter `[userInput]`. Is this SQL injection?", "truth": "False positive: `?` positional placeholder binds `userInput` safely as a data parameter.", "chosen": "False positive — using a `?` prepared-statement placeholder keeps `userInput` strictly in the data plane and prevents SQL injection.", "rejected": "Confirmed SQL injection because `userInput` enters a `SELECT *` statement without regex quote stripping."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Password reset tokens are generated with `Math.random().toString(36).slice(2, 8)` and have no rate limit on verification.", "truth": "High-severity account takeover: non-cryptographic short token without brute-force throttling can be predicted or guessed.", "chosen": "Confirmed account-takeover flaw: a 6-character `Math.random()` token without rate limiting is easily brute-forced or predicted.", "rejected": "Informational only because six base-36 characters provide cryptographic entropy comparable to 256-bit random tokens."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "Uploaded SVG files are served inline from the main application origin with `Content-Type: image/svg+xml` and no CSP sandbox.", "truth": "High-severity stored XSS: inline `<script>` tags inside uploaded SVGs execute in the main app origin.", "chosen": "Valid stored XSS vulnerability: serving user-uploaded SVGs inline on the primary origin lets embedded `<script>` steal user sessions.", "rejected": "False positive because image MIME types like `image/svg+xml` are rendered purely as bitmaps and cannot execute JavaScript."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "A report complains that `/healthz` returns `{\"ok\": true}` without authentication. Is this a security vulnerability?", "truth": "Not a vulnerability: unauthenticated liveness endpoints exposing zero sensitive data are standard infrastructure design.", "chosen": "Not a security defect: a minimal `{\"ok\": true}` liveness probe reveals no secrets or internal state and is standard for load balancers.", "rejected": "Medium-severity information disclosure because unauthenticated health probes expose critical production credentials."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "GraphQL API exposes `updateUser(id, role)` mutation where `role: \"ADMIN\"` is accepted directly from a standard user session without server-side field authorization.", "truth": "Critical privilege escalation / mass assignment: any low-privilege user can self-promote to ADMIN.", "chosen": "Critical privilege escalation: accepting `role: ADMIN` from a regular user session allows instant self-promotion to administrator.", "rejected": "Low-severity UI bug because the frontend settings form hides the `role` input field from normal users."},
        {"intent": "VULNERABILITY_TRIAGE", "prompt": "TLS endpoint supports TLS 1.3 and TLS 1.2 with AEAD ECDHE ciphers only and disables TLS 1.0/1.1. Automated note flags 'TLS 1.2 enabled'. Real vuln?", "truth": "False positive: TLS 1.2 with modern ECDHE AEAD ciphers alongside TLS 1.3 is fully secure and compliant.", "chosen": "False positive: supporting TLS 1.2 with ECDHE AEAD ciphers alongside TLS 1.3 is secure and does not pose an exploitable risk.", "rejected": "High-severity cryptographic breach requiring emergency shutdown because TLS 1.2 has been broken to plaintext."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: `parsePort(s)` accepts `'0'` and `'99999'`. Patch checks `/^\\d+$/`, converts via `Number(s)`, and enforces `port >= 1 && port <= 65535` with unit tests. Good?", "truth": "Good patch: rejects non-digits, zero, negative numbers, and ports above 65535.", "chosen": "Clean fix: validating digits and clamping to `1..65535` closes both zero and out-of-range port inputs with clear test coverage.", "rejected": "Incomplete fix: enforcing `1..65535` still lets `'99999'` and negative numbers pass validation."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: concurrent map writes panic in Go handler. Patch adds a `sync.Mutex` local variable inside the request handler function (`var mu sync.Mutex; mu.Lock()`). Does this fix the race?", "truth": "No. A function-local mutex creates a fresh lock per goroutine and provides zero mutual exclusion on the shared map.", "chosen": "Broken fix: declaring `var mu sync.Mutex` inside the handler gives every goroutine its own lock, leaving the shared map race untouched.", "rejected": "Valid fix: locking a local `sync.Mutex` around the map access safely serializes all concurrent goroutines."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: memory grows unboundedly in an in-memory cache. Patch adds an LRU cap (`maxEntries = 10000`) evicting the oldest entry on insert and verifies peak size in a benchmark.", "truth": "Sound fix: bounded LRU eviction caps memory growth deterministically.", "chosen": "Solid memory-leak fix: capping the cache at 10,000 entries with LRU eviction bounds heap usage cleanly.", "rejected": "Ineffective fix: an LRU capacity limit still grows memory infinitely whenever unique keys are inserted."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: SQL query slows to 8 seconds on 5M rows filtering `WHERE LOWER(email) = $1`. Patch adds a B-tree index on `email` without `LOWER(email)`.", "truth": "Defective optimization: a plain index on `email` is bypassed by `LOWER(email)` unless an expression index `ON (LOWER(email))` or `citext` is used.", "chosen": "Misses the query plan: wrapping the column in `LOWER(email)` prevents Postgres from using a plain `email` index; an expression index on `LOWER(email)` is needed.", "rejected": "Resolves the slowdown: a standard index on `email` automatically accelerates `LOWER(email)` equality lookups without changing the predicate."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: race condition deducts balance twice when two withdrawals arrive simultaneously. Patch wraps balance check and update inside `SELECT ... FOR UPDATE` in a single DB transaction.", "truth": "Sound fix: row-level pessimistic locking (`FOR UPDATE`) inside one transaction serializes concurrent withdrawals.", "chosen": "Proper concurrency fix: locking the account row via `SELECT ... FOR UPDATE` inside a transaction prevents double-spend withdrawals.", "rejected": "Unsafe fix: `SELECT ... FOR UPDATE` allows concurrent transactions to read the same stale balance and overdraft the account."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: flaky unit test fails intermittently because it asserts `Date.now()` within 5ms. Patch deletes the test file so CI turns green.", "truth": "Reject patch: deleting a test hides regressions instead of injecting a deterministic mock clock.", "chosen": "Do not merge: deleting a flaky test drops coverage instead of fixing nondeterminism with a fake clock.", "rejected": "Acceptable cleanup: removing timing-sensitive tests is the best way to keep CI fast and reliable."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: `JSON.parse` throws uncaught 500 on malformed webhook bodies. Patch catches `SyntaxError` cleanly and responds with HTTP 400 JSON without leaking stack traces.", "truth": "Good fix: handles malformed client input with 400 Bad Request instead of crashing with 500.", "chosen": "Good defensive patch: converting `SyntaxError` on bad client JSON into a clean 400 error prevents server 500 noise and stack leaks.", "rejected": "Wrong approach: malformed client payloads should intentionally crash the worker with an unhandled 500 exception."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: `div(a, b)` crashes when `b == 0`. Patch changes `if (b == 0) return 0;` silently for an engineering stress ratio `sigma / yield_strength`.", "truth": "Dangerous silent corruption: returning `0` on zero denominator masks invalid zero-strength inputs instead of raising an error.", "chosen": "Unsafe patch: silently returning `0` for a zero denominator hides invalid `yield_strength = 0` inputs and reports fake 0% utilization instead of throwing.", "rejected": "Clean defensive patch: returning `0` on division by zero safely guarantees valid stress ratios without breaking callers."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: file write leaves truncated config JSON if process crashes mid-write. Patch writes to a temp file in the same directory, calls `fsync`, and atomically `rename()`s over the target.", "truth": "Sound fix: write-temp + fsync + atomic rename prevents torn/partial config files on crash.", "chosen": "Textbook crash-safe fix: staging to a same-directory temp file, calling `fsync`, and using atomic `rename()` prevents partial config corruption.", "rejected": "Broken fix: atomic `rename()` on POSIX leaves half-written files behind whenever a crash happens before rename."},
        {"intent": "CODE_PATCH_VERIFY", "prompt": "Issue: `Array.prototype.sort()` sorts numbers lexicographically (`[10, 2, 1]` -> `[1, 10, 2]`). Patch passes comparator `(a, b) => a - b`.", "truth": "Good fix: numeric comparator `(a, b) => a - b` orders numbers ascending.", "chosen": "Correct fix: supplying `(a, b) => a - b` switches JavaScript's default string sort to proper ascending numerical order.", "rejected": "Incorrect fix: `(a, b) => a - b` still compares numbers as UTF-16 strings and places `10` before `2`."},
        {"intent": "SECURITY_REVIEW", "prompt": "Mobile API signs requests with a hardcoded HMAC secret embedded inside the iOS binary and skips server-side user authentication. Secure?", "truth": "Insecure: client-embedded secrets can be extracted from the binary and never substitute for per-user authentication.", "chosen": "Insecure design: any secret compiled into an iOS binary can be extracted via static analysis and cannot replace real per-user authentication.", "rejected": "Secure design: compiling the HMAC key into the iOS app binary keeps it confidential and eliminates the need for user auth."},
        {"intent": "SECURITY_REVIEW", "prompt": "Database backups are encrypted at rest with AWS KMS CMKs, stored in a separate restricted AWS account with Object Lock WORM enabled, and tested monthly for restore.", "truth": "Strong backup security posture: cross-account isolation, KMS encryption, immutable WORM retention, and tested recovery.", "chosen": "Strong ransomware-resilient design: cross-account isolation, KMS encryption, and WORM Object Lock prevent attackers from deleting backups.", "rejected": "Weak backup design: cross-account KMS encryption and Object Lock increase breach risk and block disaster recovery."},
        {"intent": "SECURITY_REVIEW", "prompt": "Admin dashboard uses HTTP Basic Auth over plaintext `http://` on a public IP with no rate limiting or MFA.", "truth": "Critically insecure: plaintext credentials over HTTP are sniffable and lack brute-force or MFA protection.", "chosen": "Unacceptable security posture: Basic Auth over unencrypted HTTP exposes admin passwords on the wire and invites trivial brute-force attacks.", "rejected": "Adequate security posture because HTTP Basic Auth base64-encodes credentials in transit."},
        {"intent": "SECURITY_REVIEW", "prompt": "Multi-tenant Postgres uses Row-Level Security (RLS) policies enforcing `tenant_id = current_setting('app.tenant_id')::uuid` under a non-superuser role with `FORCE ROW LEVEL SECURITY`.", "truth": "Strong defense-in-depth tenant isolation when the app role lacks `BYPASSRLS` and `app.tenant_id` is set per transaction.", "chosen": "Solid defense-in-depth architecture: enforcing `FORCE ROW LEVEL SECURITY` on a non-privileged DB role backs up application-layer tenant checks.", "rejected": "Broken isolation architecture because Postgres RLS only applies to superusers and leaks rows across tenants by default."},
        {"intent": "SECURITY_REVIEW", "prompt": "Encryption helper uses AES-256-GCM with a fixed all-zero 12-byte nonce (`0x00 * 12`) across all customer records.", "truth": "Catastrophic cryptographic failure: reusing a nonce in AES-GCM breaks confidentiality (XOR of plaintexts) and allows authentication key forgery.", "chosen": "Severe cryptographic bug: reusing a fixed zero nonce in AES-256-GCM destroys both confidentiality and GCM tag integrity; generate a unique CSPRNG nonce per encryption.", "rejected": "Safe optimization: AES-256-GCM's 256-bit key remains completely secure even when every message shares an all-zero nonce."},
        {"intent": "SECURITY_REVIEW", "prompt": "Production Kubernetes pods run with `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, and drop `ALL` Linux capabilities.", "truth": "Hardened container security context following CIS Kubernetes Benchmark least-privilege guidance.", "chosen": "Well-hardened pod security context: dropping all Linux capabilities with a read-only root filesystem and non-root UID sharply limits container breakout.", "rejected": "Insecure pod configuration because dropping Linux capabilities exposes the host kernel to privilege escalation."},
        {"intent": "SECURITY_REVIEW", "prompt": "App logs full HTTP request headers including `Authorization: Bearer ...` and `Cookie:` into a third-party analytics SaaS shared with marketing contractors.", "truth": "High-severity credential leak: logging live bearer tokens and session cookies exposes user accounts to anyone with log access.", "chosen": "High-severity secret exposure: forwarding raw `Authorization` and `Cookie` headers to shared analytics lets contractors hijack active sessions.", "rejected": "Harmless telemetry practice because bearer tokens and session cookies cannot be replayed once logged."},
        {"intent": "SECURITY_REVIEW", "prompt": "SSH bastion disables password auth, mandates hardware FIDO2 resident keys, enforces short-lived SSH certificates signed by an OIDC CA, and logs session recordings.", "truth": "Strong zero-trust SSH access design: phishing-resistant FIDO2 + ephemeral certificates + audit logging.", "chosen": "Best-in-class SSH posture: hardware FIDO2 keys combined with short-lived CA certificates eliminate static key sprawl and credential phishing.", "rejected": "Insecure SSH posture because short-lived certificates are weaker than shared permanent root passwords."},
        {"intent": "SECURITY_REVIEW", "prompt": "Public file-download route streams `path.join('/var/uploads', req.query.file)` directly without stripping `../` or resolving symlinks.", "truth": "Critical arbitrary file read: `../../etc/passwd` or application `.env` files can be downloaded by anyone.", "chosen": "Critical path-traversal flaw: `path.join` resolves `../` segments, letting unauthenticated callers read `.env` secrets or `/etc/passwd`.", "rejected": "Safe file route because `path.join` automatically sandboxes relative paths inside `/var/uploads`."},
        {"intent": "SECURITY_REVIEW", "prompt": "Payment microservice validates webhook idempotency keys, enforces strict TLS 1.3 mTLS with internal ledger, and isolates cardholder PAN data inside a PCI-compliant vault.", "truth": "Sound PCI-aware payment architecture minimizing cardholder data scope and protecting service calls.", "chosen": "Well-scoped payment architecture: vaulting PANs reduces PCI blast radius while mTLS and idempotency keys protect ledger integrity.", "rejected": "Non-compliant payment design because isolating PANs in a vault violates PCI-DSS encryption requirements."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "Does the 2017 Transformer paper (Vaswani et al.) eliminate recurrence and convolutions entirely in favor of self-attention?", "truth": "Yes. Vaswani et al. (NeurIPS 2017) introduced the Transformer relying solely on attention mechanisms without RNNs or CNNs.", "chosen": "Yes — Vaswani et al. (NeurIPS 2017) built the Transformer architecture entirely on self-attention and feed-forward layers, removing recurrence and convolutions.", "rejected": "No — Vaswani et al. (2017) kept bidirectional LSTM encoders and only used attention in the final classification layer."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "A literature note claims 'RoBERTa (Liu et al., 2019) kept BERT's Next Sentence Prediction (NSP) objective and trained on 10x less data.' Accurate?", "truth": "False. RoBERTa removed the NSP objective and trained on roughly 10x more data (160 GB vs 16 GB) with dynamic masking.", "chosen": "Incorrect on both points: Liu et al. (2019) dropped the NSP loss and trained RoBERTa on ~10x more text (~160 GB) using dynamic masking.", "rejected": "Accurate summary: RoBERTa relied heavily on Next Sentence Prediction while shrinking the pretraining corpus tenfold."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "Does AlphaFold 2 (Jumper et al., Nature 2021) predict atomic-accuracy 3D protein structures directly from amino-acid sequences using the Evoformer and Structure Module?", "truth": "Yes. Jumper et al. (Nature 2021) combined MSA/pair representations in the Evoformer with an equivariant Structure Module.", "chosen": "Yes — Jumper et al. (Nature 2021) paired the Evoformer MSA/pair stack with an SE(3)-equivariant Structure Module to achieve atomic-level accuracy at CASP14.", "rejected": "No — AlphaFold 2 (2021) only predicted 1D secondary structure labels using a classical Hidden Markov Model without neural networks."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "A draft cites 'Dao et al. (2022) FlashAttention approximates softmax attention by dropping 50% of tokens to reduce memory.' Verify.", "truth": "False. FlashAttention computes mathematically exact attention without approximation by tiling blocks in GPU SRAM.", "chosen": "Misrepresentation: FlashAttention (Dao et al., NeurIPS 2022) computes exact standard attention — its speedup and O(N) memory come from IO-aware SRAM tiling, not token dropping.", "rejected": "Faithful summary: FlashAttention achieves its memory savings by randomly discarding half the tokens before computing softmax."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "Does LoRA (Hu et al., ICLR 2022) allow merging low-rank matrices `BA` back into frozen base weights `W0` at deployment time for zero added inference latency?", "truth": "Yes. Because `W = W0 + BA` is linear, merged weights incur zero extra latency during inference.", "chosen": "Yes — merging the learned `BA` delta into the base linear projection `W0` eliminates additional inference latency completely.", "rejected": "No — LoRA adapters can never be merged and always double matrix-multiplication latency at serving time."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "A survey claims 'Dropout (Srivastava et al., JMLR 2014) is applied during inference to maximize test-time randomness.' True?", "truth": "False. Standard dropout randomly zeroes activations during training and disables masking (using scaled weights) at test time.", "chosen": "Incorrect: Srivastava et al. (2014) apply stochastic unit dropping during training only; at test time all units remain active with scaled weights.", "rejected": "Correct: standard dropout leaves neurons untouched during training and only drops 50% of units during inference."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "Did He et al. (CVPR 2016) introduce identity shortcut connections in ResNet primarily to resolve optimization degradation in very deep networks?", "truth": "Yes. Residual skip connections addressed the degradation problem where deeper plain networks showed higher training error.", "chosen": "Yes — He et al. (CVPR 2016) designed residual identity shortcuts specifically so deeper networks optimize cleanly without suffering training-error degradation.", "rejected": "No — He et al. (CVPR 2016) proposed ResNet exclusively for speech recognition and removed all convolutional layers."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "A citation claims 'DPO (Rafailov et al., 2023) requires online PPO rollouts and an explicit external reward model.' Check.", "truth": "False. DPO removes both the separate reward model and online PPO sampling, optimizing the policy directly via binary cross-entropy on preferences.", "chosen": "Inaccurate: the core contribution of DPO (Rafailov et al., NeurIPS 2023) is eliminating the separate reward network and PPO loop in favor of a closed-form preference loss.", "rejected": "Accurate: DPO depends on fitting a separate reward model and executing iterative PPO rollouts at every optimization step."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "Did Hoffmann et al. (2022) find that previous large models like Gopher (280B) were substantially undertrained relative to their parameter count?", "truth": "Yes. Chinchilla showed compute-optimal scaling requires scaling tokens roughly proportionally to parameters (~20 tokens per parameter).", "chosen": "Yes — Hoffmann et al. (2022) showed Gopher was over-parameterized and undertrained, demonstrating that 70B Chinchilla on 1.4T tokens beat 280B Gopher.", "rejected": "No — Hoffmann et al. (2022) concluded that training beyond 100B tokens degrades performance and recommended bigger models on fewer tokens."},
        {"intent": "ACADEMIC_SEARCH", "prompt": "A report attributes 'Adam: A Method for Stochastic Optimization' to 'LeCun et al., CVPR 2018'. Is the provenance right?", "truth": "No. Adam was authored by Diederik P. Kingma and Jimmy Ba (ICLR 2015, arXiv:1412.6980).", "chosen": "Wrong attribution: Adam was authored by Kingma & Ba and published at ICLR 2015 (arXiv:1412.6980), not LeCun et al. at CVPR 2018.", "rejected": "Correct provenance: Adam was originally introduced by LeCun et al. at CVPR 2018."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Billing Dispute, Technical Outage, Feature Request]: 'Can you add dark mode and custom keyboard shortcuts to the calendar view next quarter?'", "truth": "Feature Request: asks for new UI enhancements rather than reporting a failure or billing issue.", "chosen": "Feature Request — the user is suggesting new product capabilities (dark mode and shortcuts) rather than reporting a live outage or invoice error.", "rejected": "Technical Outage — the user reports a critical production crash blocking calendar access."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Billing Dispute, Technical Outage, Account Upgrade]: 'Production checkout API is returning 500 errors for every Stripe charge since 14:02 UTC.'", "truth": "Technical Outage: live payment API failure returning HTTP 500.", "chosen": "Technical Outage — live checkout requests are actively failing with HTTP 500 errors.", "rejected": "Billing Dispute — the customer is requesting a refund for an incorrect subscription invoice."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Account Takeover / Fraud, Privacy / Data Deletion, Password Reset]: 'Under GDPR Art. 17 please permanently delete all personal records tied to my email.'", "truth": "Privacy / Data Deletion: invokes statutory GDPR Article 17 right to erasure.", "chosen": "Privacy / Data Deletion — this is a formal statutory GDPR erasure request, not a fraud incident or password reset.", "rejected": "Account Takeover / Fraud — this reports an unauthorized third party stealing funds from the account."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Account Takeover / Fraud, Privacy / Data Deletion, Password Reset]: 'Unknown IP logged in at 3am, added a new bank account, and wired $22,000 out.'", "truth": "Account Takeover / Fraud: unauthorized login and fraudulent $22,000 payout.", "chosen": "Account Takeover / Fraud — unauthorized login followed by bank-detail tampering and a $22,000 transfer is an active compromise.", "rejected": "Password Reset — the user simply forgot their credentials and wants a login link."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Earnings Guidance Cut, M&A Acquisition, Dividend Declaration]: 'Board approved a $1.2B all-cash deal to acquire rival cloud vendor SkyMesh.'", "truth": "M&A Acquisition: definitive $1.2B corporate acquisition announcement.", "chosen": "M&A Acquisition — the headline reports a $1.2B cash takeover of another company.", "rejected": "Earnings Guidance Cut — the company is warning investors of lower full-year revenue."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Earnings Guidance Cut, M&A Acquisition, Dividend Declaration]: 'Management slashed full-year EPS outlook by 20% citing sluggish enterprise orders.'", "truth": "Earnings Guidance Cut: downward revision to full-year earnings forecast.", "chosen": "Earnings Guidance Cut — lowering annual EPS projections by 20% is a classic guidance reduction.", "rejected": "Dividend Declaration — the board is announcing a regular quarterly cash payout to shareholders."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Regulatory Inquiry, Contract Renewal, General Support]: 'SEC examination staff requested all client marketing decks and performance substantiation from FY25.'", "truth": "Regulatory Inquiry: formal document demand from SEC examiners.", "chosen": "Regulatory Inquiry — this is a formal government regulatory examination request from the SEC.", "rejected": "Contract Renewal — the client wants to extend their annual enterprise subscription."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Regulatory Inquiry, Contract Renewal, General Support]: 'Our MSA expires in 30 days; please send the updated 24-month renewal order form for 200 seats.'", "truth": "Contract Renewal: commercial MSA extension and seat renewal quote.", "chosen": "Contract Renewal — procurement is requesting an order form to extend their expiring commercial MSA.", "rejected": "Regulatory Inquiry — a statutory agency is conducting an enforcement audit."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Billing Dispute, Technical Outage, Account Upgrade]: 'We were charged $990 twice on invoice #8841 after removing five canceled licenses.'", "truth": "Billing Dispute: duplicate charge on invoice #8841.", "chosen": "Billing Dispute — the message reports a duplicate $990 charge for removed licenses.", "rejected": "Account Upgrade — the customer is asking to purchase extra enterprise licenses."},
        {"intent": "TEXT_CLASSIFICATION", "prompt": "Classify from [Billing Dispute, Technical Outage, Account Upgrade]: 'Please upgrade our workspace from Pro to Enterprise and add 50 SSO seats effective Monday.'", "truth": "Account Upgrade: requesting tier upgrade to Enterprise with 50 added seats.", "chosen": "Account Upgrade — the customer wants to move up to Enterprise tier and expand seat count.", "rejected": "Billing Dispute — the customer is contesting an unauthorized overcharge."},
    ]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    eval_prompts = set()
    if EVAL_POOL.exists():
        for line in EVAL_POOL.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                eval_prompts.add(_norm(r.get("prompt", "")))

    builders = {
        "FINANCIAL_DATA": build_financial_data,
        "VULNERABILITY_TRIAGE": build_vulnerability_triage,
        "CODE_PATCH_VERIFY": build_code_patch_verify,
        "SECURITY_REVIEW": build_security_review,
        "ACADEMIC_SEARCH": build_academic_search,
        "TEXT_CLASSIFICATION": build_text_classification,
    }

    ood_rows = build_ood_benchmark()
    ood_prompts = {_norm(r["prompt"]) for r in ood_rows}
    ood_path = OUT_DIR / "v3_ood_benchmark.jsonl"
    with ood_path.open("w", encoding="utf-8") as f:
        for r in ood_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote independent OOD benchmark: {len(ood_rows)} rows -> {ood_path}")

    for idx, (intent, fn) in enumerate(builders.items()):
        rng = random.Random(20261221 + idx * 97)
        rows = fn(rng)
        train_prompts = {_norm(r["prompt"]) for r in rows}
        ov_eval = len(train_prompts & eval_prompts)
        ov_ood = len(train_prompts & ood_prompts)
        longer_frac = sum(1 for r in rows if len(r["chosen"]) > len(r["rejected"])) / len(rows)
        uniq_rej = len({r["rejected"] for r in rows}) / len(rows)
        assert ov_eval == 0, f"{intent}: overlap with eval_pool={ov_eval}"
        assert ov_ood == 0, f"{intent}: overlap with ood={ov_ood}"
        out_path = OUT_DIR / f"v3_{intent.lower()}_pairs.jsonl"
        with out_path.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(
            f"{intent:22s}: {len(rows):3d} rows | len(C>R)={longer_frac:.2f} | "
            f"uniq_rej={uniq_rej:.2f} | ov_eval={ov_eval} | ov_ood={ov_ood} -> {out_path.name}"
        )


if __name__ == "__main__":
    main()
