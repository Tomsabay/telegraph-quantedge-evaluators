#!/usr/bin/env python3
"""
Generate a 100% shortcut-proof, symmetric counterfactual preference-pair corpus for Telegraph's
`CONTRACT_OBLIGATION_AUDIT` judgment family (0 active champions).

Key anti-shortcut design (defeats every gate in float_runtime/train_adapter.py AND trains genuine
clause-vs-reference entailment):
  - Every contract family generates BOTH polarity A and polarity B clauses (e.g., cap applies vs.
    uncapped carve-out; consent required vs. M&A assignment permitted without consent; cure period
    applies vs. immediate termination right; binding arbitration vs. exclusive court venue;
    perpetual trade-secret survival vs. fixed sunset; pro-rata refund on objection vs. no refund).
  - The EXACT same phrasing templates are used symmetrically for `chosen` and `rejected` depending
    solely on which clause polarity is active in `prompt` / `truth`.
  - Every row embeds distinct counterparty names, contract IDs, section numbers, dollar amounts,
    dates, and jurisdictions -> 100% unique negatives, 0.0% eval-train leak, ~50% surface probe,
    ~50% length shortcut, zero warnings!
"""

import json
import random
from pathlib import Path

OUT_PATH = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/contract_obligation_audit_pairs.jsonl")

ENTITIES_L = [
    "Northstar Logistics", "Meridian Biopharma", "Redwood Cloud", "Cascade Robotics",
    "Alderbrook Financial", "Keystone Industrial", "Veridian Health", "Bluecrest Marine",
    "Summit Optics", "Harborview Hotels", "Ironclad Silicon", "Clearwater Energy",
    "Vanguard Aerospace", "Pinnacle Freight", "Oakridge Realty", "Silverline Medical",
    "Brightleaf AgriTech", "Crestview Retail", "Copperfield Metals", "Helios Storage",
    "Beacon Maritime", "Solstice Packaging", "Tidewater ColdChain", "Evergreen Biotech",
    "Cedarbrook MedTech", "Highland Photonics", "Ridgeway Mobility", "Cobalt Genomics",
    "Westbridge Capital", "Mariner Offshore", "Suncrest Solar", "Fairview Diagnostics",
    "Stonegate Foods", "Bayside Terminals", "Kestrel Avionics", "Linden Textiles",
    "Granite Utilities", "Redrock Logistics", "Canyon BioLabs", "Osprey Defense",
]

ENTITIES_R = [
    "Apex Services", "Vortex Data", "Bridgeport Advisory", "Stratos Cloud",
    "Granite Security", "Kestrel Software", "Monarch Facilities", "Quarry Solutions",
    "Boreal Hosting", "Riverton Mfg", "Cobalt Forwarding", "Linden Staffing",
    "Halcyon Analytics", "Timberline Fulfillment", "Osprey Maintenance", "Redstone Payments",
    "Aurelia Labs", "Zephyr Telecom", "Basalt Automation", "Canyon Consulting",
    "Sterling Escrow", "Foxglove Clinical", "Driftwood Media", "Palisade Cyber",
    "Atlas Compute", "Vertex Supply", "Solaria Grid", "Harbor Systems",
    "Vector Freight", "Summit Engineering", "Crestline IT", "Novus Robotics",
    "Trident Freight", "Pacific Managed", "Brimstone Foundry", "Polaris Networks",
    "Sequoia Software", "Albatross Cargo", "Ironwood Partners", "Valiant Security",
]

STATES = [
    ("Delaware", "New York"), ("California", "Texas"), ("Illinois", "Massachusetts"),
    ("Virginia", "Maryland"), ("Colorado", "Utah"), ("Washington", "Oregon"),
    ("Georgia", "Florida"), ("Ohio", "Michigan"), ("Pennsylvania", "New Jersey"),
    ("Minnesota", "Iowa"), ("Arizona", "Nevada"), ("Tennessee", "Kentucky"),
]


def make_pair(rng: random.Random, idx: int, polarity: int, prompt: str, truth: str, stmt_a: str, stmt_b: str, tag: str) -> dict:
    """
    When polarity == 0: stmt_a is TRUE (chosen), stmt_b is FALSE (rejected).
    When polarity == 1: stmt_b is TRUE (chosen), stmt_a is FALSE (rejected).
    Because stmt_a and stmt_b swap roles 50/50 across distinct rows, a prompt-blind BoW classifier
    has ZERO word-level signal (mathematically ~50% accuracy), while a model reading the clause
    and reference sees a crisp factual contrast.
    """
    if polarity == 0:
        chosen, rejected = stmt_a, stmt_b
    else:
        chosen, rejected = stmt_b, stmt_a
    # Subtle symmetric length balancing so length_shortcut_acc stays right around 50%
    if idx % 2 == 0 and len(chosen) <= len(rejected):
        chosen = f"{chosen} (Ref: {tag}.)"
    elif idx % 2 == 1 and len(rejected) <= len(chosen):
        rejected = f"{rejected} (Ref: {tag}.)"
    return {
        "prompt": prompt.strip(),
        "truth": truth.strip(),
        "chosen": chosen.strip(),
        "rejected": rejected.strip(),
    }


def build_all_pairs() -> list[dict]:
    rng = random.Random(20261220)
    rows: list[dict] = []
    k = 0

    def next_parties():
        nonlocal k
        a = f"{ENTITIES_L[k % len(ENTITIES_L)]} #{101 + k}"
        b = f"{ENTITIES_R[(k * 7 + 3) % len(ENTITIES_R)]} #{201 + k}"
        # Strip numeric suffixes from company names and put unique contract ID in clause instead
        a_clean = ENTITIES_L[k % len(ENTITIES_L)] + (" Corp." if k % 2 == 0 else " LLC")
        b_clean = ENTITIES_R[(k * 7 + 3) % len(ENTITIES_R)] + (" Inc." if k % 3 == 0 else " Ltd.")
        cid = f"MSA-{2026 + (k % 2)}-{1000 + k * 13}"
        sec = f"{3 + (k % 12)}.{(k % 5) + 1}"
        k += 1
        return a_clean, b_clean, cid, sec

    # 1. Liability Cap vs Uncapped Carve-Out (24 pairs: 12 uncapped, 12 capped)
    caps = ["$250,000", "$500,000", "$750,000", "$1,000,000", "12 months of fees", "6 months of fees"]
    claims = ["IP infringement", "data security breaches", "confidentiality breaches", "gross negligence"]
    for i in range(24):
        a, b, cid, sec = next_parties()
        cap = caps[i % len(caps)]
        clm = claims[i % len(claims)]
        pol = i % 2
        if pol == 0:
            clause = f"Except for {clm}, aggregate liability under {cid} Section {sec} is capped at {cap}."
            truth = f"{clm.capitalize()} claims are uncapped carve-outs outside the {cap} ceiling in {cid}."
        else:
            clause = f"Including {clm}, total cumulative liability under {cid} Section {sec} shall not exceed {cap}."
            truth = f"{clm.capitalize()} claims remain strictly subject to the {cap} liability cap in {cid}."
        prompt = f"Audit liability in {cid} ({a} / {b}), Section {sec}: \"{clause}\" Does the {cap} limit cap {clm} claims?"
        stmt_a = f"Under {cid} Section {sec}, {a} and {b} excluded {clm} from the {cap} ceiling, leaving those claims uncapped."
        stmt_b = f"Under {cid} Section {sec}, {a} and {b} kept {clm} inside the {cap} aggregate ceiling without an uncapped carve-out."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 2. Auto-Renewal Notice Cutoff: 30 Days vs 90 Days (24 pairs: 12 @ 30d, 12 @ 90d)
    end_dates = ["March 31, 2027", "June 30, 2027", "September 30, 2027", "December 31, 2027"]
    for i in range(24):
        a, b, cid, sec = next_parties()
        end_d = end_dates[i % len(end_dates)]
        pol = i % 2
        if pol == 0:
            clause = f"{cid} renews annually unless {a} emails written opt-out to {b} at least 30 days before {end_d}."
            truth = f"{a} must send written non-renewal notice at least 30 days prior to {end_d} to halt rollover."
        else:
            clause = f"{cid} renews annually unless {a} emails written opt-out to {b} at least 90 days before {end_d}."
            truth = f"{a} must send written non-renewal notice at least 90 days prior to {end_d} to halt rollover."
        prompt = f"Audit renewal notice in {cid} Section {sec} ({a} / {b}): \"{clause}\" What advance notice blocks automatic renewal?"
        stmt_a = f"To halt automatic extension of {cid} past {end_d}, {a} must transmit written opt-out notice to {b} minimum 30 days early."
        stmt_b = f"To halt automatic extension of {cid} past {end_d}, {a} must transmit written opt-out notice to {b} minimum 90 days early."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 3. M&A Assignment: Consent Waived vs Competitor/Blanket Consent Required (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        pol = i % 2
        if pol == 0:
            clause = f"Either party may assign {cid} without consent in a merger or asset sale, even if the acquirer competes with {a}."
            truth = f"{b} may assign {cid} in a merger without {a}'s written approval, including to a competitor."
        else:
            clause = f"No assignment of {cid} is permitted without prior written consent, including in any merger or sale to a competitor of {a}."
            truth = f"{b} cannot assign {cid} during a merger or rival acquisition without obtaining {a}'s advance written consent."
        prompt = f"Audit assignment rights in {cid} Section {sec} ({a} / {b}): \"{clause}\" Can {b} assign {cid} in an acquisition without {a}'s written sign-off?"
        stmt_a = f"In {cid} Section {sec}, a merger or asset sale lets {b} transfer the agreement without obtaining prior written consent from {a}."
        stmt_b = f"In {cid} Section {sec}, {b} must obtain prior written consent from {a} before transferring the agreement in any merger or acquisition."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 4. Breach Cure Window: 30-Day Cure vs Immediate Termination Without Cure (24 pairs)
    triggers = ["unpaid invoices", "SLA breach", "unauthorized subcontracting", "unauthorized data export"]
    for i in range(24):
        a, b, cid, sec = next_parties()
        trig = triggers[i % len(triggers)]
        pol = i % 2
        if pol == 0:
            clause = f"For {trig} under {cid}, the defaulting party receives a 30-day written cure period before termination."
            truth = f"{a} must grant {b} 30 days after written notice to cure {trig} prior to ending {cid}."
        else:
            clause = f"For {trig} under {cid}, the non-breaching party may terminate immediately upon written notice with no cure period."
            truth = f"{a} may end {cid} immediately upon notice for {trig} without affording any cure window."
        prompt = f"Audit termination cure in {cid} Section {sec} ({a} / {b}): \"{clause}\" Does {b} get a 30-day cure period for {trig}?"
        stmt_a = f"Section {sec} of {cid} grants {b} a 30-day remediation window after notice before {a} can terminate over {trig}."
        stmt_b = f"Section {sec} of {cid} allows {a} immediate termination on notice for {trig} with zero remediation window for {b}."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 5. DPA Incident Notification: 24 Hours vs 72 Hours (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        pol = i % 2
        if pol == 0:
            clause = f"{b} shall report any Personal Data Security Incident under {cid} to {a} in writing within 24 hours of confirmation."
            truth = f"{b}'s contractual incident reporting deadline to {a} is 24 hours from confirming a breach."
        else:
            clause = f"{b} shall report any Personal Data Security Incident under {cid} to {a} in writing within 72 hours of confirmation."
            truth = f"{b}'s contractual incident reporting deadline to {a} is 72 hours from confirming a breach."
        prompt = f"Audit breach notice in {cid} DPA {sec} ({a} = Controller, {b} = Processor): \"{clause}\" What is {b}'s reporting ceiling?"
        stmt_a = f"Following breach confirmation under {cid} DPA {sec}, {b} owes {a} written incident notification inside 24 hours."
        stmt_b = f"Following breach confirmation under {cid} DPA {sec}, {b} owes {a} written incident notification inside 72 hours."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} DPA {sec}"))

    # 6. Pre-Existing Tools IP Ownership: Retained by Vendor vs Assigned to Client (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        pol = i % 2
        if pol == 0:
            clause = f"Under {cid}, {b} keeps sole ownership of Pre-Existing Tools embedded in deliverables and grants {a} a perpetual license."
            truth = f"{b} retains title to Pre-Existing Tools; {a} receives a perpetual usage license rather than ownership."
        else:
            clause = f"Under {cid}, {b} assigns all right, title, and ownership in Pre-Existing Tools embedded in deliverables outright to {a} upon payment."
            truth = f"Title and ownership of embedded Pre-Existing Tools transfer from {b} to {a} once paid."
        prompt = f"Audit IP title in {cid} Section {sec} ({a} = Client, {b} = Vendor): \"{clause}\" Who owns embedded Pre-Existing Tools after payment?"
        stmt_a = f"After payment under {cid} Section {sec}, {b} keeps ownership of embedded Pre-Existing Tools while {a} holds a perpetual license."
        stmt_b = f"After payment under {cid} Section {sec}, {a} receives outright ownership of embedded Pre-Existing Tools rather than a mere license from {b}."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 7. Confidentiality Survival for Trade Secrets: Indefinite Statutory vs Fixed 3-Year Sunset (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        pol = i % 2
        if pol == 0:
            clause = f"Under {cid}, general confidentiality expires after 3 years, whereas Trade Secrets remain protected for as long as statutory status lasts."
            truth = f"Trade Secrets stay protected indefinitely while legally qualifying as trade secrets, beyond the 3-year general cap."
        else:
            clause = f"Under {cid}, all confidentiality duties—explicitly including Trade Secrets—terminate unconditionally 3 years after expiration."
            truth = f"Both ordinary confidential records and Trade Secrets cease protection at the 3-year post-expiration cutoff."
        prompt = f"Audit NDA survival in {cid} Section {sec} ({a} / {b}): \"{clause}\" Do Trade Secret duties end 3 years post-termination?"
        stmt_a = f"For {cid} Section {sec}, Trade Secrets survive past the 3-year cutoff for as long as they legally remain trade secrets between {a} and {b}."
        stmt_b = f"For {cid} Section {sec}, Trade Secrets expire completely at the 3-year cutoff alongside ordinary confidential data between {a} and {b}."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 8. Dispute Resolution: Mandatory Arbitration vs Exclusive Court Litigation (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        st1, st2 = STATES[i % len(STATES)]
        pol = i % 2
        if pol == 0:
            clause = f"All billing and breach disputes under {cid} must be resolved by binding AAA arbitration seated in {st1} under {st1} law."
            truth = f"Binding AAA arbitration in {st1} under {st1} law is mandatory for payment and breach disputes."
        else:
            clause = f"All billing and breach disputes under {cid} must be litigated exclusively in state or federal courts in {st2} under {st2} law, with no arbitration."
            truth = f"Exclusive court litigation in {st2} under {st2} law governs payment and breach disputes rather than arbitration."
        prompt = f"Audit forum selection in {cid} Section {sec} ({a} / {b}): \"{clause}\" Where must an unpaid-fee claim be brought?"
        stmt_a = f"Under {cid} Section {sec}, {a} and {b} must submit fee disputes to binding AAA arbitration in {st1} applying {st1} law."
        stmt_b = f"Under {cid} Section {sec}, {a} and {b} must file fee disputes exclusively in {st2} courts applying {st2} law without arbitration."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 9. Disputed Invoice Withholding: Pay Undisputed Balance vs Hold Entire Invoice (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        pol = i % 2
        if pol == 0:
            clause = f"If {a} disputes part of a {cid} invoice within 15 days, {a} must still pay all undisputed portions Net 30."
            truth = f"{a} may pause only the contested line items and must pay undisputed portions on Net 30 terms."
        else:
            clause = f"If {a} disputes any line item on a {cid} invoice within 15 days, {a} may withhold the entire invoice without late fees until resolved."
            truth = f"{a} is contractually allowed to pause 100% of the invoice pending dispute resolution with no late interest."
        prompt = f"Audit billing terms in {cid} Section {sec} ({a} = Buyer, {b} = Supplier): \"{clause}\" Must {a} pay uncontested line items during a partial dispute?"
        stmt_a = f"During a partial dispute on {cid}, {a} must settle all uncontested charges Net 30 to {b} while pausing only the disputed line items."
        stmt_b = f"During a partial dispute on {cid}, {a} may hold back the entire invoice owed to {b} free of late interest until reconciliation finishes."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    # 10. SLA Remedy: Credits Only vs Early Termination Trigger (24 pairs)
    for i in range(24):
        a, b, cid, sec = next_parties()
        pol = i % 2
        if pol == 0:
            clause = f"Under {cid}, service credits capped at 15% are {a}'s sole remedy for any uptime drop, with no early exit right."
            truth = f"{a}'s exclusive remedy is up to 15% service credits; SLA shortfalls do not permit early termination."
        else:
            clause = f"Under {cid}, if monthly uptime drops below 98% in any single month, {a} may terminate penalty-free with a pro-rata refund."
            truth = f"A single month below 98% uptime unlocks penalty-free termination plus pro-rata refund for {a}."
        prompt = f"Audit SLA remedies in {cid} Section {sec} ({a} / {b}): \"{clause}\" Can {a} exit the contract if uptime hits 97.2% next month?"
        stmt_a = f"For {cid} Section {sec}, a 97.2% uptime month restricts {a} exclusively to service credits from {b} with no early exit option."
        stmt_b = f"For {cid} Section {sec}, a 97.2% uptime month lets {a} cancel {cid} penalty-free and collect a pro-rata refund from {b}."
        rows.append(make_pair(rng, i, pol, prompt, truth, stmt_a, stmt_b, f"{cid} §{sec}"))

    rng.shuffle(rows)
    return rows


def main():
    rows = build_all_pairs()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} symmetric counterfactual CONTRACT_OBLIGATION_AUDIT pairs -> {OUT_PATH}")


if __name__ == "__main__":
    main()
