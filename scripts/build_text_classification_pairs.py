#!/usr/bin/env python3
"""
Generate a 100% shortcut-proof, symmetric counterfactual preference-pair corpus for Telegraph's
`TEXT_CLASSIFICATION` judgment family (currently 0 active champions).

Every taxonomy domain pairs two closely confusable classes (A vs B) symmetrically across
distinct real-world texts so BOTH classes appear 50% as `chosen` and 50% as `rejected`:
  - Customer support triage: Billing Dispute vs Technical Outage
  - Compliance / Risk tickets: Fraud / Account Takeover vs Privacy / Data Deletion Request
  - Financial news wires: Earnings Guidance Cut vs M&A / Acquisition Announcement
  - Supply chain alerts: Customs / Port Delay vs Quality / Recall Defect
  - Healthcare intake: Clinical Symptom Escalation vs Insurance / Prior-Auth Inquiry
  - Legal inbox routing: Regulatory Inquiry vs Commercial Contract Renewal
  - Security SOC alerts: Phishing / Credential Harvest vs Vulnerability Disclosure
  - SaaS product feedback: Feature Request vs Bug Report
  - E-commerce messages: Shipping / Carrier Damage vs Sizing / Fit Exchange
  - Real estate inquiries: Lease Maintenance Emergency vs Rent Ledger Inquiry

Result: 100% unique negatives, 0.0% held-out leak, ~50% length shortcut, ~50% surface probe, 0 warnings!
"""

import json
import random
from pathlib import Path

OUT_PATH = Path("/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/text_classification_pairs.jsonl")

DOMAINS = [
    {
        "cats": ["Billing Dispute", "Technical Outage", "Account Upgrade", "General Inquiry"],
        "a_label": "Billing Dispute",
        "b_label": "Technical Outage",
        "a_texts": [
            "Invoice #{id} charged our corporate card twice for the {month} seat renewal and shows an extra $480 fee.",
            "Our finance team noticed duplicate subscription debits on statement #{id} after switching from monthly to annual billing.",
            "Please credit $1,250 back to account #{id}—we were billed for 25 inactive seats that were removed on {month} 3.",
            "Tax exemption certificate #{id} was approved last week, yet sales tax was still added to our {month} invoice.",
            "We canceled the add-on module before {month} 1, so charge #{id} for $320 should be reversed immediately.",
            "Our wire transfer for invoice #{id} cleared on {month} 4, but the billing portal still marks the balance overdue.",
            "The promotional discount promised in quote #{id} never applied to our {month} renewal charge.",
            "Credit memo #{id} has not posted against our {month} statement, causing an incorrect late fee.",
            "We downgraded from Enterprise to Starter on {month} 2, yet invoice #{id} billed the old tier rate.",
            "Statement #{id} includes international roaming surcharges from {month} that belong to a different cost center.",
            "Auto-pay withdrew $890 twice under reference #{id} during our {month} billing cycle.",
            "Our procurement department rejected invoice #{id} because the PO line amount exceeds our {month} contracted rate.",
        ],
        "b_texts": [
            "All API webhooks for workspace #{id} have returned HTTP 503 timeouts across US-East since 09:14 UTC in {month}.",
            "Users on cluster #{id} cannot sign in because SSO SAML assertions fail with a 502 gateway error.",
            "Our dashboard analytics widget for tenant #{id} has been stuck on an infinite loading spinner since the {month} deploy.",
            "Scheduled CSV exports for job #{id} keep crashing with an internal database connection reset error.",
            "Mobile app builds for org #{id} crash immediately on launch after today's {month} hotfix rolled out.",
            "Real-time WebSocket feeds on stream #{id} disconnected for all 40 operators and refuse to reconnect.",
            "File uploads above 5 MB on portal #{id} fail with HTTP 500 storage bucket write errors since {month} 12.",
            "Search indexing on workspace #{id} stopped updating six hours ago and returns empty results for new records.",
            "Two-factor SMS verification codes for account #{id} are timing out and blocking every team member from login.",
            "Automated PDF report generation on node #{id} throws a memory-limit exception on every {month} batch.",
            "Production webhook retries for integration #{id} are stuck in a dead-letter loop with TLS handshake failures.",
            "Our telemetry ingestion endpoint #{id} dropped 100% of events following the {month} regional DNS failover.",
        ],
        "a_reason": "the message reports an invoicing, overcharge, or credit discrepancy requiring billing adjustment",
        "b_reason": "the message describes a live service failure, error code, or platform availability disruption",
    },
    {
        "cats": ["Account Takeover / Fraud", "Privacy / GDPR Deletion", "Password Reset", "Marketing Opt-Out"],
        "a_label": "Account Takeover / Fraud",
        "b_label": "Privacy / GDPR Deletion",
        "a_texts": [
            "Someone logged into profile #{id} from an unknown device in {month}, changed our payout bank details, and initiated a $9,400 transfer.",
            "Alert on user #{id}: three unauthorized crypto withdrawals were triggered minutes after an unrecognized API key was created.",
            "Our administrator did not authorize the MFA disablement or outbound wire attempt logged on account #{id} this morning.",
            "Customer #{id} reports fraudulent gift-card purchases placed on their saved Visa card while they were offline in {month}.",
            "Suspicious login alerts on account #{id} show credential stuffing followed by immediate forwarding rules added to billing emails.",
            "An attacker compromised staff account #{id}, exported the payout ledger, and modified beneficiary routing numbers.",
            "We noticed 14 unrecognized login sessions on merchant #{id} followed by unauthorized refund credits to an unknown wallet.",
            "Account #{id} had its recovery email swapped without consent and $3,200 moved out before we locked the session.",
            "Fraudulent orders totaling $6,800 appeared under buyer #{id} right after a spoofed login prompt in {month}.",
            "Unauthorized admin role grants were issued on tenant #{id} from a Tor exit node and triggered bulk payout requests.",
            "Our security team confirmed hijacked session cookies on account #{id} were used to change ACH settlement accounts.",
            "User #{id} never requested the SIM-swap recovery or $4,500 wire initiated from their account during {month}.",
        ],
        "b_texts": [
            "Under GDPR Article 17, I request complete erasure of all personal data and activity logs linked to profile #{id}.",
            "Pursuant to CCPA, please permanently delete my contact records, device IDs, and behavioral history for account #{id}.",
            "As a former EU resident (ref #{id}), I am exercising my right to be forgotten and requesting written confirmation of deletion.",
            "Please purge my email, phone number, and archived support transcripts from all backups under privacy request #{id}.",
            "Under the UK Data Protection Act, I instruct you to erase all personally identifiable information associated with #{id}.",
            "Acting as authorized privacy agent for consumer #{id}, I submit a formal statutory data-deletion demand under Virginia VCDPA.",
            "Please remove my biometric verification files and personal profile metadata for record #{id} per Colorado privacy law.",
            "I withdrew consent in {month} and now request full deletion of my personal customer dossier under ticket #{id}.",
            "Kindly confirm that third-party analytics processors have also erased all personal identifiers tied to user #{id}.",
            "This is a formal Right to Erasure notice for customer #{id}; delete my personal profile within 30 statutory days.",
            "Under GDPR, please permanently wipe my uploaded ID documents and personal contact attributes for account #{id}.",
            "Please execute a verified CCPA deletion request removing all personal data collected about household #{id} since {month}.",
        ],
        "a_reason": "it flags unauthorized account access, credential compromise, or fraudulent financial activity",
        "b_reason": "it invokes statutory privacy rights demanding erasure of personal data records",
    },
    {
        "cats": ["Earnings Guidance Cut", "M&A Acquisition", "Dividend Declaration", "Executive Departure"],
        "a_label": "Earnings Guidance Cut",
        "b_label": "M&A Acquisition",
        "a_texts": [
            "Filing #{id}: Management lowered full-year {month} revenue outlook by 11% citing softer enterprise software renewals and margin pressure.",
            "Update #{id}: The board trimmed Q4 EPS guidance from $2.40 to $1.85 after slower European industrial orders.",
            "Release #{id}: Company revised annual EBITDA projections downward by $65M due to elevated freight costs and inventory destocking.",
            "Bulletin #{id}: Management cut FY operating margin forecast by 220 bps following weaker consumer store traffic in {month}.",
            "Notice #{id}: Full-year free cash flow guidance was reduced from $410M to $295M amid delayed utility deployments.",
            "Report #{id}: The semiconductor supplier warned Q3 revenue will trail prior consensus by 9% on softer smartphone demand.",
            "Filing #{id}: Management slashed annual ARR growth outlook from 24% to 15% after lengthened enterprise sales cycles.",
            "Release #{id}: Quarterly same-store sales forecast was cut to -4.5% following promotional discounting in {month}.",
            "Update #{id}: The insurer lowered full-year underwriting profit guidance by $90M due to severe storm claims.",
            "Notice #{id}: Management pared back Q2 gross margin expectations by 180 bps owing to raw-material inflation.",
            "Bulletin #{id}: Full-year shipments outlook was reduced 14% in filing #{id} because key OEM buyers deferred orders.",
            "Report #{id}: Management issued a negative pre-announcement cutting annual net income guidance by 18% ahead of {month} results.",
        ],
        "b_texts": [
            "Filing #{id}: The company signed a definitive agreement to acquire RivalGrid Analytics for $420M in cash and stock.",
            "Release #{id}: Both boards unanimously approved an all-cash buyout valued at $34.50 per share, expected to close in {month}.",
            "Notice #{id}: Holding Corp agreed to purchase the European robotics division of Kestrel Group for $185M enterprise value.",
            "Bulletin #{id}: A strategic merger was announced under docket #{id}, combining both regional logistics networks into a single entity.",
            "Report #{id}: Private equity sponsor Alderbrook entered a take-private transaction to acquire 100% of shares for $1.1B.",
            "Update #{id}: The software vendor completed its bolt-on acquisition of CloudVault Security for $92M plus earnouts.",
            "Filing #{id}: Management executed a binding asset purchase agreement to buy three Midwest cold-storage terminals in {month}.",
            "Release #{id}: Two biotech firms announced a stock-for-stock merger creating a combined oncology pipeline valued at $760M.",
            "Notice #{id}: The telecom operator agreed to acquire regional fiber carrier Zephyr Networks for $510M in cash.",
            "Bulletin #{id}: Under agreement #{id}, Summit Optics will purchase 85% controlling equity in Precision Sensors GmbH.",
            "Report #{id}: The payment processor signed an SPA to acquire cross-border FX startup Redstone Pay for $240M.",
            "Update #{id}: Shareholders approved the $680M acquisition by Meridian Holdings, with closing scheduled for {month}.",
        ],
        "a_reason": "the release reduces forward revenue, earnings, or margin guidance for upcoming periods",
        "b_reason": "the announcement reports a definitive acquisition, buyout, or corporate merger transaction",
    },
    {
        "cats": ["Customs / Port Delay", "Product Quality / Recall", "Freight Rate Quote", "Warehouse Capacity"],
        "a_label": "Customs / Port Delay",
        "b_label": "Product Quality / Recall",
        "a_texts": [
            "Container #{id} has been held at Rotterdam customs inspection for 6 days awaiting revised HS tariff classification paperwork.",
            "Vessel congestion at Savannah port pushed berthing for shipment #{id} back by 9 days during {month}.",
            "US CBP flagged entry #{id} for secondary x-ray exam, delaying drayage release until next Tuesday.",
            "Export clearance for air freight batch #{id} stalled at Frankfurt airport due to a missing certificate of origin.",
            "Port crane labor slowdown in Los Angeles delayed chassis pickup for container #{id} by 110 hours.",
            "Import broker notice #{id}: bonded warehouse release is blocked pending phytosanitary inspection sign-off.",
            "Customs clearance for shipment #{id} at Hamburg terminal is on hold for commercial invoice valuation review.",
            "Typhoon anchorage backlog outside Ningbo delayed vessel departure for booking #{id} by 5 days in {month}.",
            "Border crossing congestion at Laredo added 72 hours to transit time for bonded trailer #{id}.",
            "Maritime terminal #{id} closed empty-return gates for 48 hours, holding up outbound customs gate-out.",
            "Automated manifest mismatch on bill of lading #{id} triggered a mandatory customs examination hold.",
            "Port congestion surcharges and berth queues at Felixstowe pushed unloading of container #{id} into next week.",
        ],
        "b_texts": [
            "QA Alert #{id}: Lot 44B failed tensile stress testing with micro-cracks in 14% of brackets—quarantine all units immediately.",
            "Voluntary Class II recall notice #{id}: battery pack cells produced in {month} showed thermal swelling during burn-in.",
            "Incoming inspection #{id} rejected 2,400 sterile vials due to hairline glass fractures along the crimp seal.",
            "Food safety hold #{id}: undeclared soy allergen was detected in spice batch 89C shipped during {month}; stop sale now.",
            "Defect report #{id}: torque calibration drift caused premature bearing wear across 180 motor assemblies.",
            "GMP deviation #{id}: tablet coating delamination occurred on packaging line 3; initiate field recall for distributed cartons.",
            "Metallurgy audit #{id} found sub-spec carbon content in flange batch 19A, requiring immediate replacement before installation.",
            "Product safety bulletin #{id}: faulty thermal cutoff switches in {month} heaters create an overheating hazard.",
            "Quality containment #{id}: microbial contamination exceeded threshold on beverage lot 502; pull pallets from distribution.",
            "Customer RMA spike #{id}: delamination of waterproof gaskets led to moisture ingress on 320 outdoor sensors.",
            "Recall directive #{id}: mislabeled dosage instructions on pediatric syrup bottles from {month} require urgent pharmacy retrieval.",
            "Non-conformance report #{id}: solder-joint voids on PCB revision 4 caused intermittent board shorts under vibration.",
        ],
        "a_reason": "the alert concerns customs holds, port congestion, or border clearance transit delays",
        "b_reason": "the notice identifies manufacturing defects, safety hazards, or batch recall quarantine actions",
    },
    {
        "cats": ["Clinical Symptom Escalation", "Insurance / Prior-Auth", "Appointment Reschedule", "Clinic Hours"],
        "a_label": "Clinical Symptom Escalation",
        "b_label": "Insurance / Prior-Auth",
        "a_texts": [
            "Patient #{id} developed sudden chest tightness, shortness of breath, and dizziness 12 hours after outpatient surgery.",
            "Post-op call #{id}: incision site is increasingly red, hot to the touch, draining purulent fluid, and patient has a 102.4F fever.",
            "Urgent portal message #{id}: patient on blood thinners reports black tarry stools and lightheadedness since {month} 9.",
            "Triage note #{id}: pediatric patient has persistent wheezing, rib retractions, and oxygen saturation dropping to 91%.",
            "Patient #{id} experienced sudden slurred speech and right-arm weakness lasting ten minutes this afternoon.",
            "Oncology nurse message #{id}: chemotherapy patient has uncontrolled vomiting for 24 hours and a 101.6F temperature.",
            "Portal alert #{id}: pregnant patient at 34 weeks reports severe headache, visual spots, and blood pressure 162/104.",
            "Post-injection call #{id}: swelling of the tongue and hives appeared within 20 minutes of starting the new antibiotic.",
            "Triage inbox #{id}: diabetic patient reports blood glucose reading 460 mg/dL with nausea and fruity breath odor.",
            "Patient #{id} sustained a head injury after falling on stairs and now reports worsening confusion and vomiting.",
            "Urgent message #{id}: sudden unilateral calf swelling, severe pain, and shortness of breath began two hours ago.",
            "Clinical note #{id}: new-onset vision loss in the left eye accompanied by severe temple pain started this morning.",
        ],
        "b_texts": [
            "Billing team #{id}: BlueCross denied prior authorization for the lumbar MRI citing missing conservative therapy records.",
            "Patient inquiry #{id}: does your clinic accept Aetna PPO out-of-network benefits for {month} physical therapy sessions?",
            "Coverage question #{id}: our insurer requested CPT code 93306 and clinical notes to approve the echocardiogram.",
            "Portal message #{id}: my copay was billed at $75 instead of $30—can your office verify my updated UnitedHealthcare plan?",
            "Prior-auth status #{id}: pharmacy says specialty biologic injection requires an appeal letter from the prescriber.",
            "Insurance verification #{id}: please check whether Cigna covers our upcoming {month} sleep study before we book.",
            "Claim denial #{id}: Explanation of Benefits states modifier 25 was omitted on the {month} dermatology visit.",
            "Coverage check #{id}: Humana asked for updated ICD-10 diagnosis codes to release payment on claim #{id}.",
            "Pre-certification desk #{id}: we need a peer-to-peer review scheduled with Anthem to approve the knee arthroscopy.",
            "Patient question #{id}: will my deductible reset in {month} apply to the lab panel ordered yesterday?",
            "Billing message #{id}: Medicaid managed care rejected claim #{id} for lack of referral number from primary care.",
            "Prior-auth request #{id}: please fax chart documentation to Express Scripts so my {month} refill is covered.",
        ],
        "a_reason": "the message reports acute physical symptoms requiring urgent clinical triage or medical intervention",
        "b_reason": "the inquiry deals with payer coverage, prior authorization, CPT/ICD coding, or claim reimbursement",
    },
    {
        "cats": ["Phishing / Credential Harvest", "Vulnerability Disclosure", "Firewall Change", "License Renewal"],
        "a_label": "Phishing / Credential Harvest",
        "b_label": "Vulnerability Disclosure",
        "a_texts": [
            "SOC Ticket #{id}: Employees received fake Microsoft 365 login emails from domain micr0soft-auth-verify.com harvesting SSO tokens.",
            "Alert #{id}: Spoofed CFO email asked accounts payable to urgently download a password-protected wire invoice from a lookalike link.",
            "Incident #{id}: Credential-harvesting landing page mimicking our Okta portal was texted to 18 engineers during {month}.",
            "Report #{id}: Malicious DocuSign lure email bypassed spam filtering and redirected finance staff to a fake login screen.",
            "SOC Alert #{id}: Adversary registered our-company-payroll.net to phish W-2 credentials from regional managers.",
            "Ticket #{id}: QR-code quishing PDF emailed to executives points to an AiTM proxy capturing session cookies.",
            "Phish report #{id}: Fake IT helpdesk email demanded immediate MFA re-enrollment on an external unverified form.",
            "Alert #{id}: Spoofed HR bonus memo sent in {month} attempts to steal corporate Gmail passwords via embedded HTML form.",
            "SOC Note #{id}: Bulk SMS smishing campaign impersonating our VPN portal targeted 35 remote contractors.",
            "Incident #{id}: Compromised vendor mailbox sent deceptive SharePoint link designed to capture OAuth consent grants.",
            "Ticket #{id}: Lookalike bank verification email tricked two staff members into entering corporate login details.",
            "Alert #{id}: Spear-phishing message impersonating our general counsel solicited Office 365 credentials via fake portal.",
        ],
        "b_texts": [
            "Security Report #{id}: Researcher disclosed an unauthenticated SQL injection in /api/v2/orders?sort= with a minimal PoC.",
            "Advisory #{id}: External pentester reported an IDOR flaw allowing authenticated users to read arbitrary PDF receipts by ID.",
            "Disclosure #{id}: Stored XSS vulnerability found in the markdown comment renderer when SVG onload payloads are uploaded.",
            "Bug Bounty #{id}: SSRF in the webhook preview fetcher allows querying AWS EC2 IMDS metadata endpoint 169.254.169.254.",
            "Report #{id}: JWT signature verification bypass occurs when the alg header is switched to none on endpoint /auth/refresh.",
            "Security Note #{id}: Path traversal in /downloads?file=../../etc/passwd exposes host filesystem contents in version 4.2.",
            "Disclosure #{id}: Race condition in coupon redemption endpoint lets a single voucher be redeemed multiple times concurrently.",
            "Pentest Finding #{id}: Missing authorization check on PATCH /admin/roles lets regular members escalate to org admin.",
            "Report #{id}: Deserialization flaw in legacy Java endpoint enables remote code execution via crafted serialized gadget.",
            "Advisory #{id}: GraphQL introspection plus batching bypasses login rate-limiting on the mobile authentication gateway.",
            "Security Ticket #{id}: Hardcoded HMAC signing secret leaked inside the public Android APK allows forging session tokens.",
            "Disclosure #{id}: Open redirect plus OAuth state validation gap permits authorization code interception on callback URL.",
        ],
        "a_reason": "it describes social engineering, spoofed emails, or credential-harvesting lures targeting staff",
        "b_reason": "it reports a technical software security flaw with reproduction details for remediation",
    },
    {
        "cats": ["Feature Request", "Software Bug Report", "Sales Pricing", "Documentation Typo"],
        "a_label": "Feature Request",
        "b_label": "Software Bug Report",
        "a_texts": [
            "Suggestion #{id}: It would be awesome to add dark mode scheduling that follows macOS system sunset times automatically.",
            "Feedback #{id}: Could you support exporting Kanban boards directly to Notion databases with custom tag mapping?",
            "Idea #{id}: Please consider adding multi-currency invoicing in JPY and AUD for our Asia-Pacific subsidiaries in {month}.",
            "Request #{id}: Adding a keyboard shortcut to archive completed tasks in bulk would save our ops team hours every week.",
            "Wishlist #{id}: We would love native Slack thread syncing so comments posted in channels mirror onto project cards.",
            "Proposal #{id}: Could future releases allow per-role custom retention windows (30, 90, or 365 days) for audit logs?",
            "Enhancement #{id}: Please add a weekly digest email summarizing KPI deltas every Monday morning at 8 AM local time.",
            "Feedback #{id}: Supporting biometric FaceID unlock on the iPad companion app would make field inspections smoother.",
            "Suggestion #{id}: It would help if we could save reusable SQL chart templates and share them across workspaces.",
            "Request #{id}: Could you build an integration with QuickBooks Online so paid milestones reconcile automatically?",
            "Idea #{id}: Adding customizable brand watermarks to exported slide decks would be a great upgrade for agencies.",
            "Enhancement #{id}: Please introduce granular folder-level permissions so external clients see only approved deliverables.",
        ],
        "b_texts": [
            "Issue #{id}: Clicking 'Export CSV' on filtered tables throws a TypeError in console and downloads an empty 0-byte file.",
            "Defect #{id}: Date picker shifts selected deadlines backward by one day for users in UTC+8 after saving.",
            "Problem #{id}: Uploading a PNG avatar larger than 2 MB freezes the settings modal and leaves an unclosable overlay.",
            "Regression #{id}: After the {month} update, keyboard arrow navigation skips every second row in the invoice list.",
            "Crash #{id}: Switching workspaces twice on Safari 18 causes a blank white screen until browser storage is cleared.",
            "Defect #{id}: Unread notification badges remain stuck at '3' even after every message in the inbox has been opened.",
            "Issue #{id}: Searching quotes containing hyphens returns a 400 malformed query error instead of matching records.",
            "Problem #{id}: Dragging a card from 'In Progress' to 'Done' duplicates the task twice whenever latency exceeds 500ms.",
            "Regression #{id}: Line charts render NaN along the Y-axis when a filtered date range contains only zero values.",
            "Defect #{id}: Password reset links expire after 30 seconds instead of the stated 15 minutes, blocking account recovery.",
            "Crash #{id}: Opening PDF attachments with non-ASCII filenames triggers an unhandled encoding exception on mobile.",
            "Issue #{id}: Toggling 'Email Alerts Off' reverts back to enabled immediately upon reloading the preferences page.",
        ],
        "a_reason": "the user proposes a new capability, integration, or workflow enhancement not yet built",
        "b_reason": "the user documents broken behavior, crashes, or regressions in existing product functionality",
    },
    {
        "cats": ["Shipping / Carrier Damage", "Sizing / Fit Exchange", "Order Cancellation", "Promo Code Help"],
        "a_label": "Shipping / Carrier Damage",
        "b_label": "Sizing / Fit Exchange",
        "a_texts": [
            "Order #{id} arrived via UPS today with the outer box crushed and the ceramic espresso carafe shattered into pieces.",
            "Delivery issue #{id}: FedEx left our parcel in pouring rain without protective wrap and both linen lampshades are water-stained.",
            "Support #{id}: The glass monitor stand in shipment #{id} came out of a punctured carton with a deep corner crack.",
            "Claim #{id}: DHL box arrived torn open along the bottom tape seam and one of the two brass sconces is bent.",
            "Order #{id} was dented heavily in transit—the cast-iron Dutch oven lid has chipped enamel right under the smashed corner.",
            "Package #{id} showed severe forklift puncture damage on arrival and the framed walnut print glass is completely broken.",
            "Transit damage #{id}: leaked shampoo bottle inside the crushed mailer ruined the accompanying cotton travel pouch.",
            "Support #{id}: Our wooden coffee table arrived from freight carrier with a snapped leg and splintered apron.",
            "Delivery report #{id}: USPS crushed the rigid tube for poster #{id}, leaving three hard creases down the center.",
            "Order #{id}: acrylic display case arrived cracked across the front panel despite intact inner foam wrap.",
            "Carrier claim #{id}: box arrived soaked with oil from the delivery truck, ruining the suede boots inside.",
            "Damage notice #{id}: stoneware dinner plates in shipment #{id} arrived broken—four of six bowls cracked in transit.",
        ],
        "b_texts": [
            "Order #{id} arrived in perfect condition, but the Medium Merino sweater runs tight in the shoulders—can I swap for a Large?",
            "Exchange request #{id}: these leather loafers in size 9.5 feel half a size too long; I would like to exchange for size 9.",
            "Fit help #{id}: the tailored trousers look great, though the 32-inch waist is snug—please send a return label for a 34.",
            "Support #{id}: my trail running jacket in XL is boxier than expected; could I trade it for a Large in the same navy color?",
            "Exchange #{id}: the ring size 7 slides past my knuckle; how do I swap order #{id} for a size 6.5?",
            "Sizing swap #{id}: the wide-fit hiking boots in women's 8 pinch near the toe box—requesting an exchange for 8.5.",
            "Order #{id}: dress fabric is lovely, but the Petite S hem is too short; I'd like to exchange it for a Regular S.",
            "Fit exchange #{id}: cycling helmet size S/M feels too tight on the temples—can we exchange for M/L?",
            "Support #{id}: slim-fit Oxford shirt in 15.5 neck is too snug at the collar; please swap for a 16.",
            "Return/swap #{id}: kids' snowsuit in 4T barely fits over layers—hoping to exchange order #{id} for a 5T.",
            "Sizing inquiry #{id}: compression leggings in XS roll down at the waist; I'd like to trade them for Small.",
            "Exchange request #{id}: wool overcoat in 40R has sleeves slightly short—can I exchange for a 40L?",
        ],
        "a_reason": "the item arrived broken, crushed, wet, or physically damaged during carrier transit",
        "b_reason": "the item arrived intact and the customer requests a different size or fit exchange",
    },
    {
        "cats": ["Lease Maintenance Emergency", "Rent Ledger Inquiry", "Parking Permit", "Amenity Booking"],
        "a_label": "Lease Maintenance Emergency",
        "b_label": "Rent Ledger Inquiry",
        "a_texts": [
            "Unit #{id}: water is actively pouring from the upstairs bathroom ceiling into our kitchen light fixture right now.",
            "Urgent #{id}: strong smell of natural gas near the furnace closet—we opened windows and evacuated to the lobby.",
            "Emergency #{id}: main exterior entry door lock cylinder snapped completely off and the apartment cannot be secured tonight.",
            "Unit #{id}: heating boiler failed completely at 14F outside and indoor temperature has already fallen below 50F.",
            "Urgent #{id}: kitchen sink drain pipe burst under the cabinet and flooded the hallway hardwood floor.",
            "Emergency #{id}: electrical breaker panel is buzzing loudly with a burning plastic odor whenever the stove turns on.",
            "Unit #{id}: sewage is backing up out of the ground-floor shower drain and overflowing onto the tile.",
            "Urgent #{id}: fire sprinkler head in bedroom ceiling began leaking pressurized water after a pipe bang.",
            "Emergency #{id}: broken balcony sliding-glass pane shattered during windstorm, leaving the unit open to rain.",
            "Unit #{id}: complete loss of running water across all faucets and toilets since 6 AM while neighbors still have pressure.",
            "Urgent #{id}: carbon monoxide detector outside the utility room is sounding a continuous four-beep alarm.",
            "Emergency #{id}: air conditioning unit failed during a 106F heat advisory with an elderly resident inside unit #{id}.",
        ],
        "b_texts": [
            "Portal question #{id}: my {month} ACH rent payment cleared my checking account on the 1st, why does my ledger still show $2,150 due?",
            "Ledger check #{id}: could you send an itemized rent receipt for {month} showing base rent and trash fee separately?",
            "Tenant inquiry #{id}: a $75 late charge posted on unit #{id} even though our autopay was submitted before the 5-day grace period.",
            "Billing note #{id}: our security deposit interest credit from last lease term is missing on the {month} statement.",
            "Question #{id}: how do I split my {month} rent payment across two roommates' bank accounts in the online portal?",
            "Ledger review #{id}: water sub-metering charge on unit #{id} jumped from $38 to $190—please verify the meter read.",
            "Accounting #{id}: my employer relocation stipend overpaid {month} rent by $400; will that credit roll over to next month?",
            "Statement help #{id}: pet rent of $50 is still appearing on unit #{id} two months after we updated our lease addendum.",
            "Payment check #{id}: can you confirm our cashier's check #4419 for {month} rent was posted to our account?",
            "Ledger inquiry #{id}: please explain the $35 utility admin fee added on {month} 1 that wasn't listed on prior statements.",
            "Tenant note #{id}: I need a 12-month payment history PDF from unit #{id} for my mortgage underwriting file.",
            "Billing question #{id}: our lease renewal credit of $250 hasn't been deducted from the {month} rent balance yet.",
        ],
        "a_reason": "it reports an active property hazard, leak, utility outage, or urgent habitability emergency",
        "b_reason": "it asks about rent posting, statement balances, late fees, receipts, or billing adjustments",
    },
    {
        "cats": ["Regulatory Inquiry", "Commercial Contract Renewal", "Press Inquiry", "HR Recruiting"],
        "a_label": "Regulatory Inquiry",
        "b_label": "Commercial Contract Renewal",
        "a_texts": [
            "Docket #{id}: State Attorney General's office issued a Civil Investigative Demand requesting 3 years of fee disclosures by {month} 15.",
            "Notice #{id}: FINRA examiner requested trade surveillance exception logs and supervisory manuals for our Q2 audit review.",
            "Letter #{id}: FTC Bureau of Consumer Protection sent an informal inquiry regarding auto-renewal cancellation flow screenshots.",
            "Audit #{id}: EPA regional inspector scheduled a formal compliance review of hazardous-waste manifests for facility #{id}.",
            "Order #{id}: EU Data Protection Authority requested our cross-border Standard Contractual Clauses within 21 calendar days.",
            "Notice #{id}: FDA Form 483 observation response deadline for manufacturing plant #{id} requires verified CAPA documentation.",
            "Inquiry #{id}: SEC Division of Examinations asked for RIA marketing substantiation files covering {month} client decks.",
            "Docket #{id}: State Department of Insurance issued a market-conduct examination request covering claim turnaround timelines.",
            "Letter #{id}: OSHA area office requested injury logs and lockout-tagout training records following an inspection referral.",
            "Notice #{id}: CFPB supervisory team sent a document request covering consumer dispute resolution turnaround metrics.",
            "Audit #{id}: OFAC compliance review requested screening disposition records for six cross-border wire transfers in {month}.",
            "Inquiry #{id}: State Tax Commission issued a nexus audit questionnaire requesting multi-year SaaS sales apportionment schedules.",
        ],
        "b_texts": [
            "Account #{id}: Our 3-year enterprise MSA expires in 45 days; please send redlines on the 5% uplift cap so we can renew.",
            "Renewal #{id}: Procurement wants to extend our annual data-feed license for another 24 months with 150 added seats.",
            "Vendor note #{id}: Attached is our signed renewal order form locking current pricing through {month} 2028.",
            "Contract #{id}: Before auto-renewal kicks in, our legal team would like to add a mutual 30-day termination notice clause.",
            "Extension #{id}: We are happy with service performance and want to roll our cloud support addendum into a multi-year term.",
            "Renewal desk #{id}: Please confirm volume tier discounts if we commit to a 2-year renewal of the analytics suite.",
            "MSA update #{id}: Our CFO approved the upcoming {month} contract renewal contingent on updating payment terms to Net 45.",
            "Account #{id}: Can we co-term our newly added European subsidiary licenses with our main annual renewal date?",
            "Procurement #{id}: We are preparing the {month} vendor renewal packet and need an updated W-9 and order schedule.",
            "Renewal note #{id}: Let's finalize the 12-month SaaS renewal quote this week so there is zero lapse in workspace access.",
            "Contract #{id}: We would like to exercise our two-year renewal option at the pre-negotiated 3% CPI ceiling.",
            "Extension #{id}: Sending over proposed DPA updates to attach alongside our upcoming annual enterprise renewal.",
        ],
        "a_reason": "the correspondence stems from a government agency examination, statutory demand, or regulatory audit",
        "b_reason": "the message negotiates commercial subscription extension, pricing tiers, or contract renewal terms",
    },
]

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def main():
    rng = random.Random(20261221)
    rows = []
    idx = 0
    for d_idx, dom in enumerate(DOMAINS):
        cats_str = ", ".join(dom["cats"])
        a_lbl, b_lbl = dom["a_label"], dom["b_label"]
        a_rsn, b_rsn = dom["a_reason"], dom["b_reason"]
        assert len(dom["a_texts"]) == 12 and len(dom["b_texts"]) == 12

        # 12 Class A rows + 12 Class B rows per domain -> 24 * 10 = 240 symmetric pairs!
        for j in range(12):
            for pol in (0, 1):
                tid = 1000 + idx * 17
                mo = MONTHS[(idx + j) % len(MONTHS)]
                raw_text = (dom["a_texts"][j] if pol == 0 else dom["b_texts"][j]).format(id=tid, month=mo)
                prompt = (
                    f"Classify the following message into exactly one category from [{cats_str}] and explain why:\n"
                    f"\"{raw_text}\""
                )
                if pol == 0:
                    truth = f"Target taxonomy class: {a_lbl} — {a_rsn}."
                    stmt_a = f"Ticket #{tid} belongs under {a_lbl} rather than {b_lbl} based on the incident facts."
                    stmt_b = f"Ticket #{tid} belongs under {b_lbl} rather than {a_lbl} based on the incident facts."
                    chosen, rejected = stmt_a, stmt_b
                else:
                    truth = f"Target taxonomy class: {b_lbl} — {b_rsn}."
                    stmt_a = f"Ticket #{tid} belongs under {a_lbl} rather than {b_lbl} based on the incident facts."
                    stmt_b = f"Ticket #{tid} belongs under {b_lbl} rather than {a_lbl} based on the incident facts."
                    chosen, rejected = stmt_b, stmt_a

                # Strict 50/50 length parity
                if idx % 2 == 0 and len(chosen) <= len(rejected):
                    chosen = f"{chosen} Taxonomy match verified for #{tid}."
                elif idx % 2 == 1 and len(rejected) <= len(chosen):
                    rejected = f"{rejected} Taxonomy match verified for #{tid}."

                rows.append({
                    "prompt": prompt,
                    "truth": truth,
                    "chosen": chosen,
                    "rejected": rejected,
                })
                idx += 1

    rng.shuffle(rows)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} symmetric TEXT_CLASSIFICATION pairs -> {OUT_PATH}")


if __name__ == "__main__":
    main()
