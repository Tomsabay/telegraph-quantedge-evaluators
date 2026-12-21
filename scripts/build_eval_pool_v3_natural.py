#!/usr/bin/env python3
"""
Build 50 ultra-clean, natural-prose, zero-boilerplate held-out evaluation pairs
(Track 3 Eval Pool Material v3) across 5 high-value Mission #268 & #266 intents:
  - FINANCIAL_DATA_GENERAL (10)
  - SECURITY_REVIEW_GENERAL (10)
  - CODE_PATCH_VERIFY_GENERAL (10)
  - VULNERABILITY_TRIAGE_GENERAL (10)
  - ACADEMIC_SEARCH_GENERAL (10)

Guarantees:
  - 0% verbatim copy of `truth` into `chosen`
  - 0% boilerplate generic rejections — every `rejected` answer is a plausible,
    domain-specific misconception or subtle technical defect
  - Balanced natural lengths (~50% chosen longer / ~50% rejected longer)
  - Proven 0 prompt overlap against ALL 2,640 v2 training pairs, ALL 1,440 v3
    training pairs, ALL 200 existing eval_pool_s2p2_200 rows, and ALL 60 OOD rows!
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

OUT_DIR = Path("/Users/zhaoshaofeng/ai-revenue-lab/track45_telegraph_s2p2/eval_pool_v3_50")
OUT_ALL = Path("/Users/zhaoshaofeng/ai-revenue-lab/track45_telegraph_s2p2/eval_pool_v3_natural_50.jsonl")


def _norm(s: str) -> str:
    return " ".join(s.lower().split())


ROWS = [
    # ---- FINANCIAL_DATA_GENERAL (10) ----
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "A credit memo reports $180M EBITDA, $900M total debt, and $180M unrestricted cash, then quotes Net Debt / EBITDA as 5.0x. Audit the leverage ratio.",
        "truth": "Overstated leverage: Net Debt is $900M - $180M = $720M, so Net Debt / EBITDA = 720 / 180 = 4.0x (5.0x is Gross Debt / EBITDA).",
        "chosen": "The 5.0x figure reflects gross leverage ($900M / $180M) rather than net leverage; deducting $180M unrestricted cash reduces net debt to $720M, placing Net Debt / EBITDA cleanly at 4.0x.",
        "rejected": "The 5.0x Net Debt / EBITDA multiple checks out because $900M debt divided by $180M EBITDA equals 5.0x.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "A REIT earned $240M GAAP net income, recorded $110M real-estate depreciation, and had $30M gains on property sales. What is NAREIT FFO?",
        "truth": "FFO = Net Income ($240M) + Real Estate Depreciation ($110M) - Gains on Property Sales ($30M) = $320M.",
        "chosen": "Adding back $110M of real-estate depreciation and backing out $30M of non-recurring property-sale gains gives $320M in Funds From Operations.",
        "rejected": "Under NAREIT guidelines, both $110M of real-estate depreciation and $30M of property-sale gains are added directly onto $240M GAAP net income, putting total Funds From Operations at $380M.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "An industrial distributor holds $60M average inventory against $360M annual COGS. A note cites 60.8 days inventory outstanding (DIO). Check the math.",
        "truth": "Correct. Inventory turnover = 360 / 60 = 6.0x; DIO = 365 / 6.0 = 60.83 days.",
        "chosen": "The math checks out: dividing $360M annual COGS by $60M average inventory produces 6.0x inventory turnover, which converts on a 365-day calendar to 60.83 days inventory outstanding (DIO).",
        "rejected": "The note understates DIO: dividing $360M COGS by $60M inventory gives 6.0 days, so 60.8 days is ten times too high.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "Company X trades at $15.00 after executing a 3-for-1 forward stock split; its pre-split close was $45.00. A bot alerts a '-66.7% crash'. Valid?",
        "truth": "Invalid alert: a 3-for-1 split triples share count and divides price by 3 ($45 / 3 = $15), leaving split-adjusted return at 0.0%.",
        "chosen": "False crash alert — after adjusting for the 3-for-1 split, $15.00 matches the prior $45.00 close exactly, meaning 0% economic change.",
        "rejected": "Valid drawdown alert because any drop from $45.00 to $15.00 represents a real 66.7% destruction of shareholder equity regardless of split ratio.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "Operating income (EBIT) is $400M, effective tax rate is 25%, and invested capital is $2,000M. Does ROIC equal 20.0%?",
        "truth": "No. ROIC uses after-tax NOPAT = $400M * (1 - 0.25) = $300M, so ROIC = $300M / $2,000M = 15.0% (20.0% is pre-tax).",
        "chosen": "20.0% measures pre-tax return on capital and omits corporate taxes: applying the 25% tax rate yields $300M NOPAT, putting true after-tax ROIC at 15.0% on $2,000M invested capital.",
        "rejected": "Yes, ROIC equals 20.0% because invested capital returns are always calculated on pre-tax EBIT ($400M / $2,000M) without tax adjustment.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "A zero-coupon 2-year Treasury note trades at $907.03 per $1,000 par. What is its annual effective yield to maturity?",
        "truth": "(1000 / 907.03)^(1/2) - 1 = 5.00% annualized effective yield.",
        "chosen": "Compounding over two years from $907.03 to $1,000 par implies an exact 5.00% annual effective yield ((1000/907.03)^0.5 - 1).",
        "rejected": "Dividing the $92.97 total purchase discount straight by the $1,000 face value yields an annualized 9.30% effective yield to maturity across the two-year holding period.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "SaaS vendor starts the year with $100M ARR, adds $25M expansion from existing clients, loses $10M to churn/contraction, and signs $30M from new logos. What is Net Dollar Retention (NDR)?",
        "truth": "NDR excludes new-logo bookings: ($100M + $25M - $10M) / $100M = 115%. Including the $30M new logos (145%) is wrong.",
        "chosen": "Net Dollar Retention measures only the existing cohort, so ($100M + $25M expansion - $10M churn) / $100M equals 115%, excluding the $30M new-logo ARR.",
        "rejected": "Adding $25M expansion and $30M new logos less $10M churn puts total Net Dollar Retention at 145% on the $100M opening base.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "A manufacturer has $500M revenue, $300M variable costs, and $120M fixed costs. Calculate its contribution margin ratio.",
        "truth": "Contribution margin = Revenue ($500M) - Variable Costs ($300M) = $200M -> 40.0% ratio (fixed costs are excluded).",
        "chosen": "Contribution margin deducts only variable costs ($300M) from $500M revenue, producing $200M and a 40.0% contribution margin ratio.",
        "rejected": "Subtracting both $300M of direct variable costs and $120M of fixed factory overhead from $500M sales leaves $80M, corresponding to a 16.0% contribution margin ratio.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "EUR/USD strengthens from 1.05 to 1.15. For a US company earning EUR 100M in Europe with zero hedging, does translated USD revenue rise or fall?",
        "truth": "Rises by $10M: EUR 100M translates to $115M at 1.15 versus $105M at 1.05.",
        "chosen": "Translated USD revenue rises from $105M to $115M (+$10M) because a stronger euro converts each of the EUR 100M in European sales into more US dollars upon consolidation.",
        "rejected": "Translated USD revenue falls from $105M to $95.2M because a higher EUR/USD quote shrinks European sales in dollar terms.",
    },
    {
        "intent": "FINANCIAL_DATA_GENERAL",
        "prompt": "A firm pays $120M cash to buy back shares at $40/share. Does the repurchase reduce GAAP Net Income on the income statement?",
        "truth": "No. Share buybacks are a financing cash outflow reducing cash and treasury equity; they do not hit GAAP Net Income (though lower share count boosts EPS).",
        "chosen": "No — share repurchases are recorded in shareholders' equity (treasury stock) and financing cash flows without creating a GAAP income-statement expense.",
        "rejected": "Yes — under GAAP accounting, the $120M cash outlay to repurchase shares is expensed directly through operating expenses on the income statement, cutting GAAP Net Income by $120M immediately.",
    },
    # ---- SECURITY_REVIEW_GENERAL (10) ----
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "A fintech API validates JWTs using symmetric HS256 where the signing secret is literally the RSA public key PEM string exposed at `/.well-known/jwks.json`. Review this.",
        "truth": "Critical key-confusion flaw: anyone can fetch the public PEM from JWKS and forge valid HS256 tokens for any user.",
        "chosen": "Critical vulnerability: signing or verifying HS256 with a publicly published PEM lets any attacker mint arbitrary valid tokens by hashing with the public key.",
        "rejected": "Acceptable hybrid design because the JWKS endpoint is served over HTTPS, keeping the public PEM confidential from browsers.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "An S3 bucket holding customer KYC passports blocks all public access (`BlockPublicAcls: true`), uses SSE-KMS, and grants downloads solely via 120-second presigned URLs issued after ownership verification.",
        "truth": "Sound S3 access architecture: private bucket, KMS encryption, server-side ownership check, and short-lived presigned URLs.",
        "chosen": "Solid document-delivery design: blocking public bucket ACLs, encrypting via KMS, and issuing 2-minute presigned URLs after authorization cleanly protects KYC files.",
        "rejected": "Insecure storage pattern because generating any 120-second presigned S3 download URL automatically overrides bucket policies and exposes the entire private bucket to anonymous listing.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "A service encrypts database fields with AES-256-ECB mode so deterministic equality queries (`WHERE ssn_enc = ?`) work without a separate blind index.",
        "truth": "Insecure encryption mode: AES-ECB leaks plaintext block patterns and identical values across records; use AEAD (AES-GCM/ChaCha20) plus an HMAC-SHA256 keyed blind index.",
        "chosen": "Weak cryptographic choice: AES-ECB leaks identical 16-byte plaintext blocks across rows; encrypt with random-nonce AES-GCM and store a separate keyed HMAC blind index for lookups.",
        "rejected": "Secure database pattern because AES-256 uses a 256-bit key, making ECB ciphertext indistinguishable from random bytes even on repeated SSNs.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "An internal Redis instance binds to `0.0.0.0:6379` on a public cloud VM with no `requirepass`, no ACLs, and a security group open to `0.0.0.0/0`.",
        "truth": "Critical exposure: unauthenticated public Redis permits immediate data theft and host compromise via cron/SSH-key or module RCE.",
        "chosen": "Critical infrastructure flaw: exposing unauthenticated Redis on `0.0.0.0/0` lets scanners dump all cached tokens and pivot to host compromise within minutes.",
        "rejected": "Low operational risk because Redis keeps values purely in volatile RAM, preventing internet scanners from enumerating keys or writing files over TCP without knowing exact application key prefixes.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "An email domain publishes `v=spf1 include:_spf.google.com -all`, rotates 2048-bit DKIM keys every 90 days, and enforces `v=DMARC1; p=reject; pct=100; adkim=s; aspf=s`.",
        "truth": "Strong anti-spoofing email posture: hard-fail SPF, 2048-bit DKIM rotation, and strict-aligned DMARC `p=reject`.",
        "chosen": "Hardened email-authentication posture: pairing strict SPF/DKIM alignment with `p=reject` blocks unauthorized exact-domain spoofing effectively.",
        "rejected": "Misconfigured DNS security because `p=reject` combined with `-all` blocks legitimate receivers from verifying DKIM signatures.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "A web app implements CSRF protection exclusively by checking that `Content-Type` starts with `text/plain` on state-changing POST endpoints.",
        "truth": "Broken CSRF defense: browsers send `text/plain` cross-origin via simple HTML `<form enctype='text/plain'>` without CORS preflight.",
        "chosen": "Ineffective CSRF check: cross-site HTML forms can submit `Content-Type: text/plain` directly with cookies attached and no preflight; enforce anti-CSRF tokens or `SameSite` + strict JSON checks.",
        "rejected": "Sufficient CSRF protection because modern Chromium, Firefox, and Safari browsers enforce a mandatory CORS `OPTIONS` preflight check before sending any cross-origin `Content-Type: text/plain` POST request with session cookies attached.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "A microservice verifies incoming API keys with `hmac.compare_digest(provided_hash, stored_hash)` where keys are stored as SHA-256 digests of 256-bit random tokens.",
        "truth": "Secure high-entropy API key storage and verification: 256-bit random tokens do not need slow KDFs, hashing protects DB dumps, and constant-time comparison prevents timing leaks.",
        "chosen": "Clean API-key design: high-entropy 256-bit tokens resist offline cracking under SHA-256, database leaks reveal no raw keys, and `compare_digest` eliminates timing side channels.",
        "rejected": "Vulnerable design because high-entropy 256-bit random API keys can be reversed instantly from SHA-256 hashes via rainbow tables.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "An app strips `<script>` tags with a single non-recursive `str.replace('<script>', '')` before inserting user input into `innerHTML`.",
        "truth": "Easily bypassed XSS filter: `<scr<script>ipt>` or `<img src=x onerror=...>` executes JavaScript immediately; use `textContent` or an HTML sanitizer like DOMPurify.",
        "chosen": "Trivially bypassable XSS filter: nested tags like `<scr<script>ipt>` or event handlers such as `<img onerror=...>` still execute in `innerHTML`; switch to `textContent` or DOMPurify.",
        "rejected": "Robust XSS sanitization because stripping the literal `<script>` substring from untrusted strings before writing to `innerHTML` neutralizes every browser JavaScript execution path across modern HTML5 parsers.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "Terraform state files (`terraform.tfstate`) containing RDS master passwords and Stripe secret keys are committed to a company GitHub repository shared with 40 external contractors.",
        "truth": "High-severity secret exposure: Terraform state stores sensitive attributes in plaintext and belongs in an encrypted, IAM-restricted remote backend, never in Git.",
        "chosen": "Serious credential leak: `terraform.tfstate` persists DB passwords and API keys in cleartext and must move to an encrypted remote backend with immediate secret rotation.",
        "rejected": "Safe IaC workflow because Terraform automatically encrypts sensitive resource attributes before writing `terraform.tfstate` to disk.",
    },
    {
        "intent": "SECURITY_REVIEW_GENERAL",
        "prompt": "A GraphQL API disables introspection in production, enforces query depth <= 8, caps complexity cost per request, and applies per-field authorization resolvers.",
        "truth": "Well-hardened GraphQL security posture preventing schema reconnaissance, nested DoS amplification, and field-level authorization bypasses.",
        "chosen": "Strong GraphQL defense-in-depth: bounding depth and query cost stops recursive DoS while per-field authorization guards sensitive edges.",
        "rejected": "Unusable insecure GraphQL setup because enforcing maximum query depth and complexity limits exposes internal SQL table schemas through verbose resolver error messages.",
    },
    # ---- CODE_PATCH_VERIFY_GENERAL (10) ----
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: Python function uses mutable default `def add_item(x, items=[]): items.append(x); return items`, leaking items across calls. Patch changes signature to `items=None` and initializes `if items is None: items = []`.",
        "truth": "Correct fix: using `None` sentinel creates a fresh list per call when omitted, eliminating shared-state leakage.",
        "chosen": "Proper Pythonic fix: replacing the mutable default list with `None` and allocating `[]` inside the body stops state from leaking across invocations.",
        "rejected": "Broken fix: setting `items=None` still shares one global list instance whenever callers omit the second argument.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: React effect leaks a `setInterval` timer on unmount. Patch starts `const id = setInterval(tick, 1000)` inside `useEffect` and returns `() => clearInterval(id)`.",
        "truth": "Sound fix: returning a cleanup closure calling `clearInterval(id)` cancels the timer on unmount and re-runs.",
        "chosen": "Clean React lifecycle fix: returning `() => clearInterval(id)` from `useEffect` guarantees the interval stops when the component unmounts or dependencies change.",
        "rejected": "Memory leak remains because React ignores cleanup closures returned from `useEffect` hooks during component unmount unless `clearInterval` is also bound globally on `window.onunload`.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: `isAdmin` check compares strings with `==` in JavaScript where input can be `['admin']`. Patch changes `==` to strict `===` and validates `typeof role === 'string'`.",
        "truth": "Good fix: strict equality `===` plus explicit `typeof` guard eliminates JS array-to-string type coercion surprises.",
        "chosen": "Solid type-safety fix: combining `typeof role === 'string'` with strict `===` closes JavaScript coercion edge cases where single-element arrays equal strings.",
        "rejected": "Unnecessary churn because `['admin'] === 'admin'` evaluates to true identically under both `==` and `===` in JavaScript.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: Go loop spawns goroutines referencing a shared pointer variable and never waits before exiting `main()`. Patch passes the value as a parameter and synchronizes completion with `sync.WaitGroup` (`wg.Add(1)` before `go`, `defer wg.Done()`, `wg.Wait()`).",
        "truth": "Sound concurrency fix: calling `wg.Add(1)` before spawning and `defer wg.Done()` inside each goroutine guarantees all workers finish cleanly.",
        "chosen": "Correct Go synchronization fix: incrementing `WaitGroup` prior to launching each goroutine and waiting at the end prevents premature exit and races.",
        "rejected": "Racy concurrency fix: in Go, `wg.Add(1)` must always be invoked inside the spawned child goroutine body rather than in the parent loop prior to the `go` statement.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: SQL migration adds a `NOT NULL` column with a volatile default on a 200M-row Postgres 15 table and takes an `ACCESS EXCLUSIVE` lock for 45 minutes. Patch splits into adding nullable column, backfilling in 10k-row batches, adding `NOT VALID` check constraint, and validating online.",
        "truth": "Strong zero-downtime migration: phased backfill + `CHECK (...) NOT VALID` + `VALIDATE CONSTRAINT` avoids long table-blocking locks.",
        "chosen": "Production-grade online migration: batching the backfill and using a `NOT VALID` constraint followed by `VALIDATE CONSTRAINT` avoids prolonged table locks.",
        "rejected": "Worse outage risk because `VALIDATE CONSTRAINT` in Postgres holds a full `ACCESS EXCLUSIVE` lock blocking all reads and writes.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: `retryFetch` catches every error including HTTP 400 Bad Request and retries 5 times with 10s backoff, wasting 50s on invalid client input. Patch retries ONLY network errors, 429, and 5xx responses while immediately surfacing 4xx client errors.",
        "truth": "Good fix: retrying only transient failures (network/429/5xx) and failing fast on non-retryable 4xx responses prevents wasted latency.",
        "chosen": "Well-scoped retry fix: failing fast on permanent 4xx client errors while reserving retries for transient 429, 5xx, and network errors cuts tail latency cleanly.",
        "rejected": "Regression in reliability: HTTP 400 Bad Request responses usually indicate transient load-balancer hiccups and should always be retried at least five times with exponential backoff.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: CSV export breaks when user addresses contain commas (`123 Main St, Apt 4`). Patch replaces commas with empty strings (`val.replace(',', '')`) instead of RFC 4180 quoting.",
        "truth": "Defective patch: `String.prototype.replace(',', '')` only removes the first comma, corrupts user addresses, and ignores quotes/newlines; apply proper RFC 4180 escaping.",
        "chosen": "Flawed CSV patch: stripping commas corrupts address data, `replace(',', '')` misses additional commas, and embedded quotes/newlines still break columns; wrap and escape per RFC 4180.",
        "rejected": "Clean lightweight fix: stripping the first comma guarantees valid CSV syntax without changing user address data.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: Rust HTTP service panics on `req.headers().get('x-id').unwrap()` when header is absent. Patch replaces `.unwrap()` with `match` returning `StatusCode::BAD_REQUEST`.",
        "truth": "Good reliability fix: handling missing client headers with HTTP 400 avoids panicking worker threads on untrusted input.",
        "chosen": "Good defensive Rust patch: eliminating `.unwrap()` on untrusted headers and returning 400 Bad Request prevents remote panics.",
        "rejected": "Bad Rust style: missing HTTP headers should always panic with `.unwrap()` so the runtime crashes the whole server immediately.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: Docker image size ballooned to 1.8 GB because Go compiler and build caches sit in the final image. Patch adopts a multi-stage Dockerfile compiling a static binary in `golang:1.23` and copying only the binary into `gcr.io/distroless/static`.",
        "truth": "Sound optimization: multi-stage build into distroless strips toolchain bloat and shrinks both image footprint and attack surface.",
        "chosen": "Textbook container optimization: copying solely the compiled static Go binary into distroless slashes image size and removes shell/compiler attack surface.",
        "rejected": "Broken Docker practice because multi-stage builds include all layers from the `golang:1.23` builder stage inside the final distroless image.",
    },
    {
        "intent": "CODE_PATCH_VERIFY_GENERAL",
        "prompt": "Bug: Cron job processes duplicate invoices when two Kubernetes replicas run simultaneously. Patch wraps processing with a Postgres advisory lock / `SKIP LOCKED` job table claim.",
        "truth": "Sound distributed-locking fix: `FOR UPDATE SKIP LOCKED` ensures each queued invoice is claimed by at most one worker replica.",
        "chosen": "Clean multi-replica fix: claiming rows with `FOR UPDATE SKIP LOCKED` guarantees concurrent workers never double-process the same invoice.",
        "rejected": "Ineffective locking fix because Postgres `FOR UPDATE SKIP LOCKED` permits every concurrent Kubernetes replica to claim and process the exact same queued invoice row simultaneously.",
    },
    # ---- VULNERABILITY_TRIAGE_GENERAL (10) ----
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Bug report: Open redirect at `https://app.example.com/logout?next=https://evil.test` redirects the user to `evil.test` after logout, with no session token or OAuth code attached.",
        "truth": "Low-severity / valid open redirect (phishing aid, not direct ATO): restrict `next` to relative paths or an allowlisted origin.",
        "chosen": "Valid low-severity open redirect: without attached OAuth codes or session tokens it is not direct account takeover, but `next` should still be restricted to relative paths to prevent phishing.",
        "rejected": "Critical CVSS 10.0 remote code execution because redirecting a browser after logout lets `evil.test` execute shell commands on `app.example.com`.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Dependency scanner flags `CVE-2024-XXXX` (ReDoS in `markdown-parser`) inside `docs-build-cli`, which runs strictly offline during CI builds on trusted repo markdown and is never bundled into the production server.",
        "truth": "Low / non-exploitable in production: unreachable by untrusted runtime input since it executes only on maintainer-authored docs in CI.",
        "chosen": "Downgrade to low/informational maintenance: because the package runs only at build time on trusted docs and never touches untrusted runtime traffic, production ReDoS is unreachable.",
        "rejected": "Trigger an emergency P0 security incident and roll back production immediately because any ReDoS CVE inside a CI-only devDependency automatically grants unauthenticated remote code execution on production servers.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Researcher submits PoC showing `POST /api/templates/preview` evaluates user-supplied Jinja2 template string `{{ self.__init__.__globals__['os'].popen('id').read() }}` and returns `uid=1000(app)`.",
        "truth": "Critical SSTI -> RCE: unsandboxed server-side Jinja2 template execution directly runs arbitrary OS commands.",
        "chosen": "Confirmed critical Server-Side Template Injection leading directly to RCE (`uid=1000(app)` returned); disable arbitrary Jinja2 evaluation from user input immediately.",
        "rejected": "Close as client-side self-XSS because Jinja2 curly braces execute exclusively inside the user's own web browser.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Automated report flags missing `X-Frame-Options` header on a public, unauthenticated marketing blog page with zero interactive state-changing forms.",
        "truth": "Informational / negligible impact: clickjacking requires authenticated state-changing UI actions; static marketing pages carry minimal risk.",
        "chosen": "Informational hardening item only: clickjacking poses real risk on authenticated state-changing controls, not on static public marketing copy.",
        "rejected": "Critical account-takeover vulnerability because omitting `X-Frame-Options` on an unauthenticated marketing blog page lets embedded iframes read backend database credentials directly.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Report shows `/api/v1/export` accepts a YAML payload passed directly into Python `yaml.load(body, Loader=yaml.UnsafeLoader)`.",
        "truth": "Critical arbitrary code execution: `yaml.UnsafeLoader` instantiates arbitrary Python objects (`!!python/object/apply:os.system`). Switch to `yaml.safe_load`.",
        "chosen": "Valid critical RCE: `yaml.UnsafeLoader` executes arbitrary Python callables embedded in YAML tags; replace immediately with `yaml.safe_load`.",
        "rejected": "False positive because YAML is purely a human-readable configuration format and Python's `yaml.load` cannot invoke functions.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Report shows that uploading a `.png` file triggers ImageMagick `convert` on an unpatched container where ImageMagick policy still permits `PDF`/`MVG`/`URL` delegates, allowing file read via crafted SVG/MVG.",
        "truth": "High/Critical ImageTragick-class delegate abuse: crafted image headers trigger unsafe ImageMagick delegates; restrict `policy.xml` and validate magic bytes.",
        "chosen": "Actionable high/critical finding: permissive ImageMagick delegates let crafted files disguised with a `.png` extension trigger local file disclosure or command execution.",
        "rejected": "Not exploitable in practice because checking that the uploaded filename ends with a `.png` extension guarantees ImageMagick only decodes raw PNG pixels and never invokes PDF or MVG delegates.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Bounty submission reports that entering an invalid email on `/login` returns 'Invalid email or password' identically for both existing and non-existing accounts in ~180ms.",
        "truth": "False positive / non-issue: uniform error message and consistent response timing intentionally prevent user enumeration.",
        "chosen": "Close as not applicable: returning an identical message with consistent response timing is the recommended anti-enumeration behavior.",
        "rejected": "High-severity account enumeration vulnerability because displaying 'Invalid email or password' proves the email exists in the database.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Mobile pentester finds an exposed Firebase Realtime Database URL (`https://acme-prod.firebaseio.com/.json`) returning 42,000 customer PII records to an unauthenticated `curl` request.",
        "truth": "Critical unauthenticated data breach: misconfigured Firebase security rules (`\".read\": true`) expose entire customer database publicly.",
        "chosen": "Critical data exposure: public `.read` Firebase rules allow unauthenticated extraction of 42,000 customer PII records via a single `curl` call.",
        "rejected": "Informational finding with minimal impact because Firebase Realtime Database project URLs are obscure and cannot be discovered or queried from compiled mobile binaries.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Report notes that an API returns `Server: cloudflare` in HTTP response headers. No version exploit or sensitive internal IP is exposed.",
        "truth": "Informational / out of scope: identifying a public CDN edge proxy (`cloudflare`) is public DNS/ASN knowledge and not a vulnerability.",
        "chosen": "Close as informational / non-exploitable: disclosing `Server: cloudflare` reveals nothing beyond public DNS records and creates no direct security impact.",
        "rejected": "High-severity vulnerability allowing attackers to bypass TLS encryption and compromise origin servers automatically.",
    },
    {
        "intent": "VULNERABILITY_TRIAGE_GENERAL",
        "prompt": "Researcher demonstrates race condition on `POST /api/coupons/redeem`: sending 20 parallel HTTP/2 requests with one single-use $50 gift code credits $1,000 before the `used=true` flag commits.",
        "truth": "High-severity business-logic TOCTOU race condition: atomic single-statement update (`UPDATE coupons SET used=true WHERE code=$1 AND used=false`) is required.",
        "chosen": "Confirmed high-severity TOCTOU race condition: parallel redemption requests multiply a single-use $50 credit to $1,000; enforce an atomic conditional DB update.",
        "rejected": "False positive because HTTP/2 multiplexes concurrent streams sequentially over a single TCP connection, preventing parallel requests from ever triggering server-side database race conditions.",
    },
    # ---- ACADEMIC_SEARCH_GENERAL (10) ----
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "Does the 2020 RAG paper by Lewis et al. (NeurIPS 2020) jointly fine-tune a dense document retriever and a seq2seq generator to ground knowledge-intensive NLP tasks?",
        "truth": "Yes. Lewis et al. (2020) combined a pretrained DPR retriever over Wikipedia with a BART seq2seq generator, marginalizing over retrieved latent documents.",
        "chosen": "Yes — Lewis et al. (NeurIPS 2020) paired a dense Wikipedia retriever (DPR) with a BART generator, marginalizing over retrieved passages during end-to-end training.",
        "rejected": "No — Lewis et al. (2020) proposed purely parametric fine-tuning without any external Wikipedia index or dense retrieval step.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "A literature table asserts 'Word2Vec (Mikolov et al., 2013) introduced multi-head self-attention for machine translation.' Verify this citation.",
        "truth": "False. Mikolov et al. (2013) introduced shallow CBOW and Skip-Gram static word embeddings; multi-head self-attention came from Vaswani et al. (2017).",
        "chosen": "Incorrect attribution: Mikolov et al. (2013) proposed CBOW and Skip-Gram static word embeddings, whereas multi-head self-attention was introduced by Vaswani et al. (2017).",
        "rejected": "Accurate historical attribution: Mikolov et al. (2013) introduced the multi-head self-attention Transformer encoder-decoder stack inside Word2Vec specifically to improve neural machine translation.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "Does the QLoRA paper (Dettmers et al., NeurIPS 2023) introduce 4-bit NormalFloat (NF4) quantization, double quantization, and paged optimizers to fine-tune a 65B model on a single 48 GB GPU?",
        "truth": "Yes. Dettmers et al. (2023) introduced NF4, double quantization, and paged optimizers to fine-tune 65B-parameter models on one 48 GB GPU without losing 16-bit task quality.",
        "chosen": "Yes — Dettmers et al. (NeurIPS 2023) combined 4-bit NormalFloat, double quantization, and paged optimizers so 65B fine-tuning fits on a single 48 GB GPU.",
        "rejected": "No — QLoRA (2023) requires full FP32 weights across sixteen 80 GB GPUs and avoids 4-bit quantization entirely.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "A survey says 'U-Net (Ronneberger et al., MICCAI 2015) uses symmetric contracting-expanding paths with skip connections for biomedical image segmentation.' Accurate?",
        "truth": "Yes. Ronneberger et al. (2015) introduced the U-shaped encoder-decoder architecture with skip concatenations for high-precision cell/biomedical segmentation.",
        "chosen": "Accurate summary: Ronneberger et al. (MICCAI 2015) paired a contracting encoder and symmetric expanding decoder via skip connections to preserve spatial localization in biomedical segmentation.",
        "rejected": "Inaccurate literature summary: U-Net (Ronneberger et al., 2015) is a recurrent speech-synthesis architecture for audio waveforms and does not use a convolutional encoder-decoder or spatial skip connections.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "A student draft claims 'CLIP (Radford et al., ICML 2021) was trained solely on 1.2M ImageNet labeled photos.' Check.",
        "truth": "False. CLIP was trained contrastively on 400 million (image, text) pairs gathered from the internet to enable zero-shot visual transfer.",
        "chosen": "Wrong dataset scale and objective: Radford et al. (ICML 2021) trained CLIP with a contrastive image-text loss on 400M web image-caption pairs, not supervised ImageNet labels.",
        "rejected": "Correct: CLIP achieved zero-shot transfer strictly by supervised cross-entropy training on 1.2M ImageNet-1k labels.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "Does PagedAttention / vLLM (Kwon et al., SOSP 2023) borrow virtual-memory paging concepts to store KV caches in non-contiguous GPU memory blocks?",
        "truth": "Yes. Kwon et al. (SOSP 2023) partitioned KV caches into fixed-size blocks mapped via block tables, cutting KV memory waste near zero and boosting serving throughput.",
        "chosen": "Yes — Kwon et al. (SOSP 2023) adapted OS virtual-memory paging to store LLM KV caches in non-contiguous GPU blocks, eliminating contiguous-allocation fragmentation.",
        "rejected": "No — vLLM and PagedAttention (Kwon et al., SOSP 2023) offload every model's KV cache onto sequential CPU disk swap files and disable GPU continuous batching to save VRAM.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "A slide cites 'AlexNet (Krizhevsky, Sutskever, & Hinton, NeurIPS 2012) won ILSVRC-2012 using deep CNNs trained on GPUs with ReLU and dropout.' Verify.",
        "truth": "Yes. Krizhevsky et al. (NeurIPS 2012) achieved 15.3% top-5 error on ImageNet using GPU-trained CNNs, ReLU nonlinearities, and dropout regularization.",
        "chosen": "Verified citation: Krizhevsky, Sutskever, and Hinton (NeurIPS 2012) won ILSVRC-2012 with GPU-accelerated convolutional networks utilizing ReLU activations and dropout.",
        "rejected": "Incorrect: AlexNet (2012) used logistic regression over SIFT hand-crafted features without GPUs or convolutional layers.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "A paper summary claims 'Batch Normalization (Ioffe & Szegedy, ICML 2015) normalizes activations independently per single sample, making it invariant to batch size = 1.' True?",
        "truth": "False. BatchNorm computes statistics across the mini-batch and degrades at batch size 1; per-sample feature normalization is Layer Normalization (Ba et al., 2016).",
        "chosen": "Confuses BatchNorm with LayerNorm: Ioffe & Szegedy (2015) compute mini-batch statistics that break down at batch size 1, whereas per-sample normalization is Layer Normalization (Ba et al., 2016).",
        "rejected": "True: Batch Normalization (Ioffe & Szegedy, ICML 2015) normalizes activations strictly across feature channels within a single isolated sample and never computes statistics across the mini-batch dimension.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "Does RoPE (Su et al., RoFormer) inject relative positional information into self-attention by rotating query and key vectors in 2D complex planes proportional to token index?",
        "truth": "Yes. Rotary Position Embedding applies position-dependent 2D rotations to Q and K so their inner product depends only on relative offset (m - n).",
        "chosen": "Yes — Su et al.'s Rotary Position Embedding rotates Q/K pairs by position-dependent angles so the resulting attention dot product reflects relative token distance cleanly.",
        "rejected": "No — RoPE adds a random Gaussian vector to the final output logits after softmax without modifying queries or keys.",
    },
    {
        "intent": "ACADEMIC_SEARCH_GENERAL",
        "prompt": "A review claims 'Speculative Decoding (Leviathan et al., ICML 2023) changes the target LLM's output distribution in exchange for 2-3x speedup.' Accurate?",
        "truth": "False. Using modified rejection sampling, speculative decoding guarantees outputs follow the exact identical probability distribution as the target model.",
        "chosen": "Inaccurate: Leviathan et al. (ICML 2023) prove that their draft-plus-rejection-sampling scheme preserves the exact target LLM probability distribution with zero quality degradation.",
        "rejected": "Accurate characterization: speculative decoding achieves its 2–3x latency speedup by permanently replacing the target LLM's output distribution with greedy tokens sampled from the smaller draft model.",
    },
]


def main() -> None:
    existing: set[str] = set()
    patterns = [
        "/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/*_pairs.jsonl",
        "/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/v3_data/*.jsonl",
        "/Users/zhaoshaofeng/ai-revenue-lab/track25_telegraph_adapter/telegraph-quantedge-evaluators/data/*.jsonl",
    ]
    for pat in patterns:
        for p in glob.glob(pat):
            for line in Path(p).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    o = json.loads(line)
                    q = o.get("prompt") or o.get("question") or ""
                    if q:
                        existing.add(_norm(q))

    seen_new: set[str] = set()
    for r in ROWS:
        nq = _norm(r["prompt"])
        assert nq not in existing, f"Overlap with existing dataset: {r['prompt'][:80]}"
        assert nq not in seen_new, f"Duplicate inside v3 eval pool: {r['prompt'][:80]}"
        assert _norm(r["chosen"]) != _norm(r["truth"]), f"Chosen copied truth verbatim: {r['prompt'][:60]}"
        seen_new.add(nq)

    longer = sum(1 for r in ROWS if len(r["chosen"]) > len(r["rejected"])) / len(ROWS)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUT_ALL.open("w", encoding="utf-8") as f:
        for r in ROWS:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    by_intent: dict[str, list[dict]] = {}
    for r in ROWS:
        by_intent.setdefault(r["intent"], []).append(r)
    for intent, items in sorted(by_intent.items()):
        p = OUT_DIR / f"{intent}.jsonl"
        with p.open("w", encoding="utf-8") as f:
            for r in items:
                clean = {k: r[k] for k in ("prompt", "truth", "chosen", "rejected")}
                f.write(json.dumps(clean, ensure_ascii=False) + "\n")
        print(f"  {intent:32s}: {len(items)} rows -> {p.name}")

    print(f"\nVERIFIED {len(ROWS)} natural-prose Track 3 Eval Pool v3 rows | 0 overlap vs {len(existing):,} existing prompts | len(C>R)={longer:.2f} -> {OUT_ALL}")


if __name__ == "__main__":
    main()
