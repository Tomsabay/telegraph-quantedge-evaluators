#!/usr/bin/env python3
"""
Generate 25 independent, high-signal, held-out commercial contract obligation audit preference
pairs for Telegraph Evaluation Pool Material (`CONTRACT_OBLIGATION_AUDIT_GENERAL`).
100% disjoint from our LoRA training corpus (different clauses, legal mechanisms, and parties).
"""

import json
from pathlib import Path

OUT = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/eval_pool_contract_obligation_25.jsonl")

ROWS = [
    {
        "prompt": "Audit the M&A indemnification basket in Section 8.4 of the Stock Purchase Agreement: \"Seller shall have no liability for general representation breaches until aggregate Losses exceed $500,000 (the 'Tipping Basket'), in which event Seller shall be liable for all Losses from the first dollar.\" If verified Losses equal $540,000, how much can Buyer recover?",
        "truth": "Buyer can recover the full $540,000. Because Section 8.4 defines a tipping basket ('from the first dollar') rather than a true deductible, crossing the $500,000 threshold entitles Buyer to recover all aggregate Losses back to dollar one, not just the $40,000 excess.",
        "chosen": "Buyer recovers the entire $540,000 because Section 8.4 uses a tipping basket ('all Losses from the first dollar') once the $500,000 threshold is crossed, rather than a true deductible that would limit recovery to $40,000.",
        "rejected": "Buyer can recover only $40,000 because the $500,000 basket acts as a deductible absorbed by Buyer before Seller's indemnification obligation begins."
    },
    {
        "prompt": "Audit the Most-Favored-Nation (MFN) clause in Section 5.3: \"If Vendor grants any similarly situated commercial customer (annual spend within 15% of Customer's) a lower per-seat rate for identical modules during the Term, Vendor shall automatically adjust Customer's rate prospectively starting the next billing quarter; retrospective rebates are excluded.\" Vendor discounts a comparable customer on February 10 (Q1). What is Customer owed?",
        "truth": "Vendor must automatically reduce Customer's per-seat rate prospectively beginning at the start of Q2 (April 1), with no retroactive refund or rebate for Q1 invoices.",
        "chosen": "Customer is entitled to an automatic prospective per-seat rate reduction taking effect on the first day of Q2, while any retroactive credit for Q1 is expressly barred by the clause.",
        "rejected": "Vendor must issue a retroactive rebate back to the start of Q1 plus a prospective discount, only after Customer formally audits Vendor's pricing ledger and requests an adjustment in writing."
    },
    {
        "prompt": "Audit the Force Majeure clause in Section 13.2: \"Neither party is liable for delays caused by natural disasters, war, or government embargoes, provided that payment obligations are never excused and either party may terminate without penalty if a Force Majeure delay exceeds 45 consecutive calendar days.\" Can Buyer suspend monthly fee payments during a 20-day port strike?",
        "truth": "No. Section 13.2 explicitly excludes payment obligations from Force Majeure relief, and a 20-day disruption also falls short of the 45-consecutive-day threshold required for penalty-free termination.",
        "chosen": "Buyer cannot suspend payment obligations during the 20-day disruption because payment duties are expressly carved out of Force Majeure relief, and termination rights do not arise until a delay lasts over 45 consecutive calendar days.",
        "rejected": "Yes, Buyer may pause monthly fee payments immediately while the 20-day port disruption continues and may cancel the agreement without penalty after 14 days."
    },
    {
        "prompt": "Audit the Commercial Lease Holdover clause in Section 18.1: \"If Tenant remains in possession after Lease Expiration without Landlord's written consent, Tenant becomes a tenant-at-sufferance paying 150% of the final month's Base Rent plus 100% of Operating Expenses, and indemnifies Landlord for consequential losses from delayed delivery to a successor tenant.\" Does a 10-day unconsented holdover expose Tenant to successor-tenant delay damages?",
        "truth": "Yes. Remaining in possession past expiration without written consent triggers both 150% holdover Base Rent (plus full Operating Expenses) and express indemnification for Landlord's consequential losses caused by delaying a replacement tenant.",
        "chosen": "Yes: holding over for 10 days without written approval obligates Tenant to pay 150% of Base Rent plus full Operating Expenses and explicitly makes Tenant liable to indemnify Landlord for consequential damages if a successor tenant's move-in is delayed.",
        "rejected": "No: a short holdover merely converts the lease to a month-to-month tenancy at 100% of Base Rent, and Landlord cannot recover consequential successor-tenant losses."
    },
    {
        "prompt": "Audit the Source Code Escrow trigger in Section 7.5: \"Escrow Agent shall release deposited source code to Licensee solely if Licensor (a) ceases operations or enters Chapter 7 liquidation, or (b) fails to remedy a Severity-1 outage for 15 consecutive business days following written notice; Chapter 11 reorganization where Licensor continues maintenance is NOT a release event.\" Licensor files Chapter 11 while keeping support teams active. Must Escrow Agent release the code?",
        "truth": "No. Section 7.5 expressly excludes Chapter 11 reorganization when Licensor continues maintaining the software; release requires cessation of operations, Chapter 7 liquidation, or an uncured 15-business-day Severity-1 outage.",
        "chosen": "Escrow Agent must withhold the source code because a Chapter 11 filing with ongoing maintenance is explicitly excluded as a release trigger, unlike Chapter 7 liquidation or a 15-business-day uncured Severity-1 outage.",
        "rejected": "Yes, any bankruptcy filing—including Chapter 11 reorganization—automatically triggers immediate source code release so Licensee can assume self-maintenance."
    },
    {
        "prompt": "Audit the Post-Termination Data Export & Deletion duty in Section 12.4 of the SaaS MSA: \"For 30 days after termination, Provider shall keep Customer Data accessible for self-service export in JSON/CSV format at no extra fee; thereafter Provider shall securely destroy all production copies within 15 days and overwrite encrypted disaster-recovery backups on their normal 90-day rotation.\" Must Provider wipe cold DR backups within 45 days?",
        "truth": "No. Production copies must be destroyed within 15 days after the 30-day export window (day 45 total), but encrypted disaster-recovery backups are expressly permitted to age out on their standard 90-day overwrite cycle.",
        "chosen": "Provider must maintain free JSON/CSV export access for 30 days and erase production data within 15 days thereafter (by day 45), while encrypted disaster-recovery backups may be purged on their normal 90-day rotation rather than by day 45.",
        "rejected": "Yes, Provider is contractually required to destroy both production copies and all encrypted disaster-recovery backups within 30 days of termination, and may charge standard professional-services fees for CSV exports."
    },
    {
        "prompt": "Audit the HIPAA Business Associate Agreement (BAA) Section 4.2: \"Business Associate shall report any Breach of Unsecured PHI to Covered Entity within 5 business days of discovery, and shall report unsuccessful Security Incidents (such as routine port scans or blocked pings) only as deemed notice under this Section without individual reporting.\" Must Business Associate file an individual report for every blocked firewall ping?",
        "truth": "No. Section 4.2 treats the BAA itself as ongoing deemed notice for unsuccessful security incidents like routine port scans and blocked pings; individual reporting within 5 business days applies to Breaches of Unsecured PHI.",
        "chosen": "Routine unsuccessful security incidents such as blocked pings and port scans are covered by the standing deemed-notice provision and do not require individual reports, whereas Breaches of Unsecured PHI must be reported within 5 business days of discovery.",
        "rejected": "Yes, Business Associate must notify Covered Entity within 5 business days for every unsuccessful firewall ping or port scan in addition to actual PHI breaches."
    },
    {
        "prompt": "Audit the Non-Solicitation clause in Section 9.1: \"During the Term and for 12 months thereafter, neither party shall knowingly solicit for employment any employee of the other party who directly worked on the Services; however, hiring an individual who responds independently to a bona fide general public job posting is expressly permitted.\" May Client hire Vendor's lead engineer who applies via LinkedIn to a public job ad?",
        "truth": "Yes, provided Client did not directly or indirectly target or solicit the engineer—responding independently to a bona fide general public job posting falls squarely inside the express carve-out.",
        "chosen": "Hiring the engineer is permissible under the Section 9.1 carve-out so long as the application arose independently from a bona fide public job posting without targeted solicitation by Client.",
        "rejected": "No, Section 9.1 imposes an absolute 12-month hiring ban covering any employee who worked on the Services, regardless of whether they applied through a public job board."
    },
    {
        "prompt": "Audit the Credit Facility Financial Covenant Equity Cure in Section 7.11: \"Borrower may cure a Leverage Ratio default by receiving a cash equity contribution within 10 business days after financial statements are due, provided such cure right may not be exercised in two consecutive fiscal quarters or more than four times over the life of the Facility.\" Borrower used an Equity Cure in Q2 2026. Can it cure a Q3 2026 default via equity?",
        "truth": "No. Section 7.11 bars exercising the Equity Cure in two consecutive fiscal quarters; because Borrower cured in Q2 2026, it cannot use an Equity Cure again in Q3 2026.",
        "chosen": "Borrower is barred from using an Equity Cure in Q3 2026 because the covenant prohibits back-to-back quarterly cures, even though Borrower has not yet hit the four-cure lifetime limit.",
        "rejected": "Yes, Borrower may exercise the Equity Cure in Q3 2026 as long as cash equity arrives within 10 business days and total lifetime cures stay below four."
    },
    {
        "prompt": "Audit the Software License Audit Rights clause in Section 6.4: \"Once per 12-month period on 30 days' advance written notice, Licensor may engage an independent CPA firm to audit Licensee's seat counts at Licensor's expense; if the audit reveals underpayment exceeding 5% of annual fees, Licensee must remit the shortfall plus reimburse Licensor's reasonable audit costs.\" An audit finds a 3.2% seat underpayment. Who pays the CPA firm's audit fee?",
        "truth": "Licensor pays the CPA audit fee. Licensee must still true-up the 3.2% license shortfall, but fee-shifting of audit expenses triggers only when underpayment exceeds the 5% materiality threshold.",
        "chosen": "Licensor bears the CPA audit expense because the 3.2% shortfall falls below the 5% fee-shifting threshold, though Licensee still owes the unpaid 3.2% license true-up.",
        "rejected": "Licensee must reimburse Licensor's audit costs whenever any underpayment above 0% is discovered, in addition to paying the 3.2% shortfall and a 5% penalty."
    },
    {
        "prompt": "Audit the Construction Subcontract Pay-If-Paid clause in Section 4.3 (governed by a jurisdiction enforcing clear risk-shifting): \"Receipt of corresponding funds by General Contractor from Project Owner is an express condition precedent to General Contractor's obligation to pay Subcontractor for such work.\" Project Owner becomes insolvent and pays nothing. Is General Contractor obligated to pay Subcontractor?",
        "truth": "Under this express 'condition precedent' pay-if-paid wording in an enforcing jurisdiction, General Contractor has no payment obligation to Subcontractor for unpaid Owner draws because Owner payment is a strict condition precedent shifting insolvency risk to Subcontractor.",
        "chosen": "No: by designating Owner payment as an express condition precedent, Section 4.3 operates as a true pay-if-paid clause shifting Owner insolvency risk onto Subcontractor in jurisdictions that enforce such provisions.",
        "rejected": "Yes: the clause merely sets a reasonable timing schedule (pay-when-paid), so General Contractor remains unconditionally liable to pay Subcontractor within a reasonable time despite Owner insolvency."
    },
    {
        "prompt": "Audit the AI Model Training restriction in Section 3.6 of the Enterprise AI Addendum: \"Provider shall not use Customer Inputs or Outputs to train, fine-tune, or improve generalized foundation models shared across customers; Provider may process de-identified telemetry solely for security abuse detection and billing metering.\" Can Provider fine-tune its multi-tenant v5 model on anonymized Customer prompts?",
        "truth": "No. Section 3.6 prohibits training or fine-tuning shared foundation models on Customer Inputs/Outputs, limiting de-identified telemetry strictly to security abuse monitoring and billing metering.",
        "chosen": "No: fine-tuning a shared multi-tenant model on Customer prompts violates Section 3.6 even if anonymized, because de-identified telemetry is restricted exclusively to abuse detection and billing metering.",
        "rejected": "Yes: once Customer prompts are de-identified, Provider is permitted under Section 3.6 to include them in training data for generalized foundation model updates."
    },
    {
        "prompt": "Audit the Earnout Acceleration clause in Section 2.7 of the Asset Purchase Agreement: \"Buyer shall operate the Acquired Business in good faith and refrain from actions taken with the primary intent of avoiding Earnout Payments, but owes no fiduciary duty or obligation to maximize Earnout revenue. Upon a Change of Control of Buyer prior to December 31, 2027, 100% of maximum remaining Earnout ($4M) accelerates unless the acquirer expressly assumes the Earnout obligations in writing.\" Buyer is acquired in June 2027 and the acquirer signs a written assumption. Does the $4M accelerate?",
        "truth": "No. Acceleration upon Buyer's Change of Control is avoided because the acquirer expressly assumed the Earnout obligations in writing, satisfying the express exception in Section 2.7.",
        "chosen": "The $4M Earnout does not accelerate because Section 2.7 waives acceleration when the acquiring entity executes an express written assumption of the Earnout obligations.",
        "rejected": "Yes, any Change of Control of Buyer prior to December 31, 2027 triggers mandatory immediate payout of the full $4M maximum Earnout regardless of written assumption."
    },
    {
        "prompt": "Audit the Executive Severance 'Good Reason' clause in Section 5.2: \"Executive may resign for Good Reason only if (i) Executive gives written notice within 30 days of the triggering diminution in authority, (ii) Company fails to cure within 30 days, and (iii) Executive actually resigns within 15 days after the cure period expires.\" Executive waits 55 days after a title reduction to notify the Board. Does Executive qualify for Good Reason severance?",
        "truth": "No. Executive forfeited Good Reason protection for that event by missing the mandatory 30-day written notice deadline after the triggering diminution.",
        "chosen": "Executive does not qualify for Good Reason severance because failing to deliver written notice within 30 days of the triggering reduction breaks condition (i) of the mandatory notice-and-cure sequence.",
        "rejected": "Yes, as long as the Board fails to restore Executive's authority within 30 days after receiving notice, Executive remains eligible for full Good Reason severance."
    },
    {
        "prompt": "Audit the Supply Agreement Minimum Purchase Commitment in Section 3.2: \"Buyer commits to purchase at least 10,000 units per contract year. If Buyer orders fewer units, Buyer's sole obligation is to pay a shortfall fee of $8 per unpurchased unit—Supplier may not claim lost-profit damages or force take-or-pay full unit pricing ($45/unit).\" Buyer buys 8,500 units. What is Buyer's maximum liability?",
        "truth": "Buyer owes exactly $12,000 (1,500 unpurchased units × $8/unit shortfall fee). Supplier cannot demand full $45/unit pricing ($67,500) or additional lost-profit damages.",
        "chosen": "Buyer's total liability is capped at $12,000 (1,500 shortfall units at $8 each), because Section 3.2 makes the $8 shortfall fee Supplier's exclusive remedy and precludes full $45 unit charges or lost profits.",
        "rejected": "Buyer must pay $67,500 for the 1,500 unpurchased units at the $45 contract unit price plus Supplier's incremental storage costs and lost margin."
    },
    {
        "prompt": "Audit the Clinical Trial Data Publication clause in Section 10.1: \"Institution retains the right to publish study results in peer-reviewed journals after submitting the draft manuscript to Sponsor 45 days before submission. Sponsor may request redaction of Sponsor Confidential Information and up to an additional 60-day delay solely to file patent applications, but may never veto publication based on unfavorable efficacy results.\" Can Sponsor block publication indefinitely because the drug missed its primary endpoint?",
        "truth": "No. Sponsor can only require removal of confidential information and a maximum 60-day patent-filing delay (after the 45-day review window); vetoing publication over unfavorable clinical outcomes is explicitly prohibited.",
        "chosen": "Sponsor cannot block or veto publication due to unfavorable clinical results; its rights are strictly limited to reviewing for 45 days, redacting Sponsor Confidential Information, and requesting up to 60 extra days to file patents.",
        "rejected": "Yes, Sponsor retains final approval authority over any manuscript disclosing negative trial efficacy data and may withhold publication consent indefinitely."
    },
    {
        "prompt": "Audit the Patent License Sublicensing clause in Section 2.4: \"Licensee receives an exclusive worldwide license in the Oncology Field with the right to grant sublicenses through one tier only, provided Licensee delivers an unredacted copy of each sublicense to Licensor within 30 days of execution and remains directly liable for all sublicensee royalty obligations.\" Can a sublicensee grant further sub-sublicenses to regional distributors?",
        "truth": "No. Section 2.4 restricts sublicensing strictly to 'one tier only,' so a first-tier sublicensee has no right to grant second-tier sub-sublicenses.",
        "chosen": "No: the 'through one tier only' restriction forbids first-tier sublicensees from granting further sub-sublicenses to downstream regional distributors.",
        "rejected": "Yes, because the license is exclusive and worldwide, sublicensees may freely grant multi-tier sub-sublicenses as long as copies are delivered to Licensor within 30 days."
    },
    {
        "prompt": "Audit the Franchise Territory Exclusivity clause in Section 4.1: \"Franchisor will not open or license another physical storefront within a 3-mile radius of Franchisee's location, but expressly reserves the right to sell branded packaged goods through grocery chains, wholesale clubs, and e-commerce direct-to-consumer shipping within the territory.\" Franchisor starts selling boxed coffee pods in a supermarket 0.5 miles away. Did Franchisor breach Section 4.1?",
        "truth": "No. Territorial exclusivity covers only physical branded storefronts within 3 miles; grocery chain, wholesale, and e-commerce distribution channels are expressly reserved to Franchisor.",
        "chosen": "Franchisor did not breach Section 4.1 because the 3-mile protection bars only competing physical storefronts while explicitly reserving grocery, wholesale, and e-commerce sales inside the territory.",
        "rejected": "Yes, distributing branded packaged products inside a supermarket 0.5 miles away violates Franchisee's 3-mile exclusive territory and entitles Franchisee to royalty abatement."
    },
    {
        "prompt": "Audit the Insurance Requirements clause in Section 11.3: \"Vendor shall maintain $2M per-occurrence Commercial General Liability and $5M Cyber Liability coverage, name Customer as an Additional Insured on the CGL policy (not Cyber), include a Waiver of Subrogation on CGL, and provide 30 days' advance notice of cancellation.\" Customer demands Additional Insured status on Vendor's Cyber Liability policy. Is Vendor contractually required to add Customer there?",
        "truth": "No. Section 11.3 explicitly limits Additional Insured status (and Waiver of Subrogation) to the $2M Commercial General Liability policy and expressly carves out the $5M Cyber Liability policy.",
        "chosen": "Vendor is not required to name Customer as an Additional Insured on its Cyber Liability policy, as Section 11.3 restricts Additional Insured endorsement specifically to the CGL policy and excludes Cyber.",
        "rejected": "Yes, Vendor must name Customer as an Additional Insured and provide a Waiver of Subrogation across both the $2M CGL and $5M Cyber Liability policies."
    },
    {
        "prompt": "Audit the SaaS Price Escalation Cap in Section 6.2: \"Following the Initial 24-Month Term, Provider may increase annual Subscription Fees upon renewal by no more than the lesser of 5% or CPI-U over the prior year's rates, provided written notice is delivered at least 60 days before renewal.\" CPI-U is 2.8% and Provider sends a 4.5% renewal price hike notice 75 days early. Is the 4.5% increase valid?",
        "truth": "No. Although Provider met the 60-day notice window, the increase is capped at 'the lesser of 5% or CPI-U,' which limits the permissible renewal hike to 2.8%, not 4.5%.",
        "chosen": "The 4.5% hike violates Section 6.2: even though notice was timely at 75 days, the 'lesser of 5% or CPI-U' formula caps Provider's renewal increase at 2.8%.",
        "rejected": "Yes, the 4.5% increase is valid because it stays below the 5% annual ceiling and Provider satisfied the 60-day advance written notice requirement."
    },
    {
        "prompt": "Audit the Joint Venture Deadlock Buy-Sell ('Texas Shootout') clause in Section 9.4: \"If the 50/50 members remain deadlocked on a Major Decision for 30 days after mediation fails, either member may issue a Binding Offer stating a single per-unit valuation; within 20 business days the receiving member must elect either to sell all of its units to the offeror or buy all of the offeror's units at that exact price.\" Can the receiving member reject both options and force a third-party appraisal?",
        "truth": "No. Under a binding Russian-roulette / Texas-shootout buy-sell mechanism, the recipient must elect within 20 business days either to sell its stake or buy the offeror's stake at the stated valuation—it cannot force an outside appraisal.",
        "chosen": "No: the receiving member must choose within 20 business days either to buy out the offeror or sell its own 50% stake at the offeror's stated per-unit price, without a right to demand a third-party appraisal.",
        "rejected": "Yes, if the receiving member considers the stated valuation unfair, it may reject the buy-sell notice and trigger an independent third-party fair-market-value appraisal."
    },
    {
        "prompt": "Audit the Distribution Agreement Minimum Inventory & Warranty Return clause in Section 8.2: \"All sales to Distributor are final except for Verified Manufacturing Defects reported within 15 days of receipt; unsold seasonal stock cannot be returned for credit, and defective units are replaced at Manufacturer's freight cost.\" Distributor tries to return 400 undamaged units that failed to sell before season-end. Must Manufacturer issue a credit?",
        "truth": "No. Sales are final except for manufacturing defects reported within 15 days; Manufacturer has no obligation to accept or credit undamaged unsold seasonal inventory.",
        "chosen": "Manufacturer is under no obligation to accept or credit the 400 undamaged units because Section 8.2 makes sales final and expressly excludes returns of unsold seasonal inventory.",
        "rejected": "Yes, Manufacturer must accept return of unsold seasonal inventory for full invoice credit minus a standard restocking fee as long as units remain undamaged."
    },
    {
        "prompt": "Audit the Consulting SOW Acceptance Testing clause in Section 4.1: \"Client has 10 business days after Milestone delivery to test against Exhibit A specs and issue written rejection detailing non-conformities; silence past 10 business days constitutes Deemed Acceptance and triggers invoice payment.\" Client raises its first objection 18 business days after delivery. Has Deemed Acceptance occurred?",
        "truth": "Yes. Because Client did not send a written rejection detailing Exhibit A non-conformities within the 10-business-day review window, the Milestone is contractually deemed accepted and payable.",
        "chosen": "Deemed Acceptance took effect after business day 10 because Client failed to issue written non-conformity notice within the review window, making the milestone invoice due.",
        "rejected": "No: acceptance never occurs automatically through silence, and Client may reject a milestone at any point before final project completion."
    },
    {
        "prompt": "Audit the Co-Marketing Brand Approval clause in Section 7.2: \"Neither party may issue a press release or use the other party's trademarks without prior written approval, except that Vendor may list Customer's corporate name and standard logo in a factual customer roster on Vendor's website until Customer revokes consent in writing.\" Vendor puts Customer's logo on its homepage customer strip without a press release. Is this permitted?",
        "truth": "Yes. Displaying Customer's name and standard logo in a factual website customer list is expressly permitted under the Section 7.2 carve-out unless and until Customer sends a written revocation.",
        "chosen": "Listing Customer's name and standard logo in a factual website customer roster is expressly allowed under Section 7.2 until Customer revokes permission in writing, unlike issuing a press release.",
        "rejected": "No, Vendor breached Section 7.2 because any public display of Customer's logo—including on a website customer list—requires advance written sign-off."
    },
    {
        "prompt": "Audit the SaaS Transition Assistance clause in Section 14.3: \"Upon expiration or termination (except termination by Provider for Customer's uncured non-payment), Provider shall furnish up to 60 days of reasonable transition assistance at Provider's then-current hourly T&M rates, prepaid monthly.\" Provider terminates the agreement after Customer fails to pay three invoices past the cure period. Must Provider deliver 60 days of transition assistance?",
        "truth": "No. Section 14.3 explicitly carves out termination by Provider for Customer's uncured non-payment, relieving Provider of the obligation to furnish 60 days of transition assistance.",
        "chosen": "Provider is not obligated to provide transition assistance because terminations resulting from Customer's uncured payment default are explicitly carved out of Section 14.3.",
        "rejected": "Yes, Provider must supply up to 60 days of transition assistance following any termination regardless of cause, provided Customer pays for the hours at standard hourly T&M rates."
    }
]


def main():
    assert len(ROWS) == 25
    with OUT.open("w", encoding="utf-8") as f:
        for r in ROWS:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(ROWS)} held-out CONTRACT_OBLIGATION_AUDIT_GENERAL eval pool rows -> {OUT}")


if __name__ == "__main__":
    main()
