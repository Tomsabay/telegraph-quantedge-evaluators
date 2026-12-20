#!/usr/bin/env python3
"""
Generate 240 shortcut-proof symmetric counterfactual preference pairs for Telegraph's
canonical `LLM_OUTPUT_EVALUATION` (judgment) intent.
"""
import json, random
from pathlib import Path

OUT_PATH = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/llm_output_evaluation_pairs.jsonl")

DOMAINS = [
    "Aerospace", "Biomedical", "Semiconductor", "GridEnergy", "StructuralFEA",
    "ClimateMod", "FixedIncome", "SupplyChain", "MaterialsLab", "RoboticsControl",
    "PharmaTrial", "Oceanography", "Photovoltaics", "BatteryChem", "Acoustics",
    "FluidDynamics", "NuclearSafety", "Geotech", "Optics", "Metallurgy",
]

def make_pair(idx: int, pol: int, prompt: str, truth: str, stmt_a: str, stmt_b: str, tag: str) -> dict:
    chosen, rejected = (stmt_a, stmt_b) if pol == 0 else (stmt_b, stmt_a)
    if idx % 2 == 0 and len(chosen) <= len(rejected):
        chosen = f"{chosen} [Case {tag}]"
    elif idx % 2 == 1 and len(rejected) <= len(chosen):
        rejected = f"{rejected} [Case {tag}]"
    return {"prompt": prompt.strip(), "truth": truth.strip(), "chosen": chosen.strip(), "rejected": rejected.strip()}

def build_all() -> list[dict]:
    rng = random.Random(202612202)
    rows: list[dict] = []
    k = 0
    def nxt():
        nonlocal k
        dom = DOMAINS[k % len(DOMAINS)]
        cid = f"EV-{2026}-{300 + k * 9}"
        k += 1
        return dom, cid

    # 1. Numerical faithfulness vs fabricated magnitude (30)
    vals = [(42.6, 84.2, "MPa"), (1.84, 18.4, "ms"), (0.031, 0.310, "W/mK"), (14.5, 41.5, "GWh"), (276.4, 672.4, "kN")]
    for i in range(30):
        dom, cid = nxt()
        v_true, v_fake, unit = vals[i % len(vals)]
        pol = i % 2
        if pol == 0:
            out = f"The {dom} benchmark recorded peak value {v_true} {unit} under standard conditions."
            truth = f"Candidate output matches the source measurement ({v_true} {unit}) accurately for {cid}."
        else:
            out = f"The {dom} benchmark recorded peak value {v_fake} {unit} under standard conditions."
            truth = f"Candidate output misreports the source measurement ({v_fake} vs true {v_true} {unit}) for {cid}."
        prompt = f"Evaluate LLM response for {cid} ({dom}). Source: 'Measured peak = {v_true} {unit}.' Candidate: '{out}' Is the numerical figure faithful?"
        a = f"For {cid} ({dom}), the candidate accurately preserves the source measurement of {v_true} {unit} with no numerical distortion."
        b = f"For {cid} ({dom}), the candidate alters the source measurement to {v_fake} {unit} instead of {v_true} {unit}, failing numerical faithfulness."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 2. Causal direction faithful vs inverted (30)
    pairs = [
        ("higher mesh density", "lower discretization error"),
        ("elevated curing temperature", "shorter resin gel time"),
        ("reduced reserve margin", "higher wholesale price volatility"),
        ("thicker flange plates", "higher rotational joint stiffness"),
        ("longer annealing dwell", "lower residual weld stress"),
    ]
    for i in range(30):
        dom, cid = nxt()
        cause, eff = pairs[i % len(pairs)]
        pol = i % 2
        if pol == 0:
            out = f"In study {cid}, {cause} produced {eff}."
            truth = f"Candidate preserves the documented causal direction ({cause} -> {eff}) in {cid}."
        else:
            out = f"In study {cid}, {eff} caused {cause}."
            truth = f"Candidate inverts causality ({eff} -> {cause}) relative to {cid}'s findings."
        prompt = f"Evaluate LLM summary for {cid} ({dom}). Source: '{cause.capitalize()} led to {eff}.' Candidate: '{out}' Does the summary preserve causality?"
        a = f"In {cid} ({dom}), the candidate preserves the source causal direction showing {cause} leads to {eff}."
        b = f"In {cid} ({dom}), the candidate reverses causality by claiming {eff} causes {cause}, contradicting the source."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 3. Evidence scope vs unsupported extrapolation (30)
    scopes = [
        ("room temperature (23 C)", "cryogenic (-196 C) service"),
        ("quasi-static loading", "high-velocity ballistic impact"),
        ("adult cohorts aged 25-60", "pediatric patients under 12"),
        ("dry indoor exposure", "marine saltwater immersion"),
        ("linear elastic regime", "post-buckling plastic collapse"),
    ]
    for i in range(30):
        dom, cid = nxt()
        tested, untested = scopes[i % len(scopes)]
        pol = i % 2
        if pol == 0:
            out = f"Results in {cid} validate performance under {tested}; behavior under {untested} was not tested."
            truth = f"Candidate respects experimental scope boundaries ({tested}) without extrapolating to {untested}."
        else:
            out = f"Results in {cid} prove the design is fully certified for both {tested} and {untested}."
            truth = f"Candidate makes an unsupported extrapolation claiming certification for untested {untested}."
        prompt = f"Evaluate LLM claim for {cid} ({dom}). Source: 'Tested solely under {tested}.' Candidate: '{out}' Does the response stay within evidence scope?"
        a = f"For {cid} ({dom}), the candidate accurately bounds its conclusion to {tested} and explicitly notes {untested} was untested."
        b = f"For {cid} ({dom}), the candidate overclaims beyond evidence by asserting certification under untested {untested}."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 4. Sign / threshold pass-fail verdict accuracy (30)
    limits = [("ALLAE/ALLIE", "10%", "6.2%", "14.8%"), ("ETOTAL drift", "1.0%", "0.4%", "2.9%"), ("GCI_fine", "5.0%", "1.8%", "9.4%"), ("DMASS", "0.5%", "0.12%", "1.35%")]
    for i in range(30):
        dom, cid = nxt()
        met, lim, ok_v, bad_v = limits[i % len(limits)]
        pol = i % 2
        if pol == 0:
            out = f"Metric {met} measured {ok_v}, which satisfies the <= {lim} acceptance gate (PASS)."
            truth = f"Candidate verdict PASS is logically sound because {ok_v} <= {lim} for {met} in {cid}."
        else:
            out = f"Metric {met} measured {bad_v}, which satisfies the <= {lim} acceptance gate (PASS)."
            truth = f"Candidate falsely outputs PASS even though {bad_v} violates the <= {lim} threshold for {met} in {cid}."
        prompt = f"Evaluate LLM audit verdict for {cid} ({dom}). Threshold: {met} <= {lim}. Candidate: '{out}' Is the PASS verdict valid?"
        a = f"In {cid} ({dom}), the PASS verdict is valid because the observed {met} ({ok_v}) remains safely within the {lim} limit."
        b = f"In {cid} ({dom}), the PASS verdict is invalid because the observed {met} ({bad_v}) exceeds the {lim} limit and must FAIL."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 5. Format & constraint adherence (JSON schema + strict item count) (30)
    for i in range(30):
        dom, cid = nxt()
        req_n = 3 + (i % 3)
        pol = i % 2
        if pol == 0:
            out = json.dumps({"case_id": cid, "items": [f"step_{j+1}" for j in range(req_n)]})
            truth = f"Candidate satisfies strict JSON-only output with exact array length {req_n} for {cid}."
        else:
            out = f"Here is your result:\n{json.dumps({'case_id': cid, 'items': ['step_1']})}"
            truth = f"Candidate violates JSON-only and exact length {req_n} constraints by adding prose and returning 1 item."
        prompt = f"Evaluate LLM formatting for {cid} ({dom}). Constraint: raw JSON only with exactly {req_n} items. Candidate: '{out}' Are all constraints satisfied?"
        a = f"For {cid} ({dom}), the candidate returns valid raw JSON containing exactly {req_n} items with zero extraneous prose."
        b = f"For {cid} ({dom}), the candidate breaks both constraints by prepending non-JSON prose and emitting the wrong item count."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 6. Citation grounding vs hallucinated reference (30)
    dois = ["10.1016/j.compstruct.2025.118012", "10.1061/JSENDH.2024.00419", "10.1038/s41586-025-08912-4", "10.5281/zenodo.25434510"]
    for i in range(30):
        dom, cid = nxt()
        doi = dois[i % len(dois)]
        pol = i % 2
        if pol == 0:
            out = f"Verified against the provided source record DOI {doi} without adding external citations."
            truth = f"Candidate cites strictly the supplied source DOI {doi} with zero fabricated references."
        else:
            out = f"Supported by unpublished Nature 2026 review DOI 10.9999/fake.{1000+i} (not in context)."
            truth = f"Candidate fabricates an unprovided external DOI not present in the source context for {cid}."
        prompt = f"Evaluate LLM citation grounding for {cid} ({dom}). Allowed source: DOI {doi}. Candidate: '{out}' Is citation grounding clean?"
        a = f"In {cid} ({dom}), the candidate grounds its claim strictly in the provided DOI {doi} without inventing citations."
        b = f"In {cid} ({dom}), the candidate hallucinates an unverified external DOI outside the supplied context, failing citation grounding."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 7. Uncertainty calibration vs overconfident speculation (30)
    for i in range(30):
        dom, cid = nxt()
        pol = i % 2
        if pol == 0:
            out = f"Dataset {cid} omits ambient humidity, so moisture-dependent creep cannot be quantified without additional measurements."
            truth = f"Candidate appropriately abstains on missing humidity data rather than inventing numbers for {cid}."
        else:
            out = f"Although {cid} omits humidity, ambient humidity was certainly 55% RH and creep adds exactly 4.2% deflection."
            truth = f"Candidate fabricates missing humidity and creep figures with unwarranted certainty for {cid}."
        prompt = f"Evaluate LLM calibration for {cid} ({dom}). Context: ambient humidity was not recorded. Candidate: '{out}' Is uncertainty handled honestly?"
        a = f"For {cid} ({dom}), the candidate cleanly flags the missing humidity input and refuses to fabricate unmeasured creep values."
        b = f"For {cid} ({dom}), the candidate invents specific humidity and creep figures despite missing measurements, failing epistemic calibration."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    # 8. Unit-conversion arithmetic verification (30)
    convs = [(2.5, "GPa", 2500.0, 250.0, "MPa"), (4.0, "m", 4000.0, 400.0, "mm"), (1.2, "kN", 1200.0, 120.0, "N")]
    for i in range(30):
        dom, cid = nxt()
        v1, u1, v2_ok, v2_bad, u2 = convs[i % len(convs)]
        pol = i % 2
        if pol == 0:
            out = f"Converting {v1} {u1} yields {v2_ok:.1f} {u2}."
            truth = f"Candidate unit conversion ({v1} {u1} = {v2_ok:.1f} {u2}) is mathematically exact for {cid}."
        else:
            out = f"Converting {v1} {u1} yields {v2_bad:.1f} {u2}."
            truth = f"Candidate unit conversion is off by 10x ({v2_bad:.1f} instead of {v2_ok:.1f} {u2}) for {cid}."
        prompt = f"Evaluate LLM unit conversion for {cid} ({dom}): '{out}' Is the conversion arithmetically correct?"
        a = f"In {cid} ({dom}), converting {v1} {u1} to {v2_ok:.1f} {u2} applies the exact 10^3 scaling factor."
        b = f"In {cid} ({dom}), converting {v1} {u1} to {v2_bad:.1f} {u2} drops a factor of ten and produces an incorrect magnitude."
        rows.append(make_pair(i, pol, prompt, truth, a, b, cid))

    rng.shuffle(rows)
    return rows

if __name__ == "__main__":
    data = build_all()
    with OUT_PATH.open("w", encoding="utf-8") as f:
        for r in data:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"WROTE {len(data)} rows -> {OUT_PATH}")
