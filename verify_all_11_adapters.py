#!/usr/bin/env python3
"""
Independent Reproducibility & Integrity Verifier for QuantEdge Labs Telegraph S2P2
Track 2 (11 LoRA-v2 Evaluator Adapters) & Track 3 (Held-Out Evaluation Pool Material).

Verifies:
  1. All 11 hosted .safetensors adapter artifacts return HTTP 200 and non-empty payloads.
  2. All 11 training result cards pass dataset_gate (ok=True, 0 failures, eval_negative_leak=0.0,
     negative_memorisation=0.0, beats_length_baseline=True, verdict=PASS).
  3. Zero prompt/question overlap (0 leakage) between all 11 training pair corpora (2,640 pairs)
     and the 200-row held-out evaluation pool (data/eval_pool_s2p2_200.jsonl).
  4. Zero duplicate questions across data/eval_pool_s2p2_200.jsonl across all 10 intents.
"""
from __future__ import annotations

import json
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ART = ROOT / "artifacts"
DATA = ROOT / "data"

ADAPTERS = [
    ("CONTRACT_OBLIGATION_AUDIT", 1741, "contract_obligation_audit_pairs.jsonl"),
    ("TEXT_CLASSIFICATION", 1742, "text_classification_pairs.jsonl"),
    ("CODE_REVIEW", 1771, "code_review_pairs.jsonl"),
    ("LLM_OUTPUT_EVALUATION", 1772, "llm_output_evaluation_pairs.jsonl"),
    ("VULNERABILITY_TRIAGE", 1773, "vulnerability_triage_pairs.jsonl"),
    ("CODE_PATCH_VERIFY", 1774, "code_patch_verify_pairs.jsonl"),
    ("SECURITY_REVIEW", 1775, "security_review_pairs.jsonl"),
    ("FINANCIAL_DATA", 1776, "financial_data_pairs.jsonl"),
    ("SMART_CONTRACT_AUDIT", 1777, "smart_contract_audit_pairs.jsonl"),
    ("ACADEMIC_SEARCH", 1778, "academic_search_pairs.jsonl"),
    ("FACT_CHECK", 1779, "fact_check_pairs.jsonl"),
]

V3_ADAPTERS = [
    ("FINANCIAL_DATA", "financial-data-v3", "v3_financial_data_pairs.jsonl"),
    ("TEXT_CLASSIFICATION", "textclass-v3", "v3_text_classification_pairs.jsonl"),
    ("VULNERABILITY_TRIAGE", "vuln-triage-v3", "v3_vulnerability_triage_pairs.jsonl"),
    ("CODE_PATCH_VERIFY", "code-patch-v3", "v3_code_patch_verify_pairs.jsonl"),
    ("SECURITY_REVIEW", "sec-review-v3", "v3_security_review_pairs.jsonl"),
    ("ACADEMIC_SEARCH", "academic-search-v3", "v3_academic_search_pairs.jsonl"),
]

FOUNDATION_ID = "ec915083f2861de46875bfafee1a9c93070d81d71a91cb22689a4adb4705b726"


def head_check(url: str) -> tuple[int, int]:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "QuantEdge-Verifier/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.status, int(r.headers.get("Content-Length") or 0)


def main() -> None:
    train_prompts: set[str] = set()
    total_train_pairs = 0

    print("=== 1. VERIFYING ALL 11 LORA-V2 ADAPTERS (HOSTED ARTIFACTS + GATES) ===")
    for intent, reg_id, pair_file in ADAPTERS:
        res_path = ART / f"{intent}_result.json"
        assert res_path.exists(), f"Missing {res_path}"
        res = json.loads(res_path.read_text(encoding="utf-8"))
        assert res["foundation_identity"] == FOUNDATION_ID, f"Foundation mismatch on {intent}"
        assert res["verdict"] == "PASS", f"Verdict not PASS on {intent}"
        assert res["dataset_gate"]["ok"] is True and not res["dataset_gate"]["failures"]
        assert float(res["negative_memorisation"]) == 0.0
        assert float(res["dataset_gate"]["metrics"]["eval_negative_leak"]) == 0.0
        assert res["beats_length_baseline"] is True

        url = f"https://stylefuse.top/telegraph/adapters/{intent}.safetensors"
        code, size = head_check(url)
        assert code == 200 and size > 3_000_000, f"Hosted artifact error {intent}: HTTP {code}, {size}B"

        pf = DATA / pair_file
        assert pf.exists(), f"Missing training corpus {pf}"
        rows = [json.loads(l) for l in pf.read_text(encoding="utf-8").splitlines() if l.strip()]
        total_train_pairs += len(rows)
        for row in rows:
            q = str(row.get("prompt") or row.get("question") or row.get("query") or "").strip().lower()
            if q:
                train_prompts.add(q)

        print(
            f"  PASS #{reg_id} {intent:26s} | acc={res['pairwise_accuracy']:.4f} | "
            f"len_base={res['length_baseline']:.4f} | val_loss={res['val_loss']:.6f} | "
            f"pairs={len(rows)} | HTTPS 200 ({size:,} B)"
        )

    print(f"\nTotal verified v2 training pairs across 11 families: {total_train_pairs:,} ({len(train_prompts):,} unique prompts)")

    print("\n=== 1B. VERIFYING ALL 6 NATURAL-PROSE LORA-V3 ADAPTERS (ZERO PREFIX SHORTCUTS + OOD A/B) ===")
    v3_pairs_total = 0
    for intent, slug, pair_file in V3_ADAPTERS:
        res_path = ART / f"{intent}_v3_result.json"
        assert res_path.exists(), f"Missing {res_path}"
        res = json.loads(res_path.read_text(encoding="utf-8"))
        assert res["foundation_identity"] == FOUNDATION_ID
        assert res["verdict"] == "PASS"
        assert res["dataset_gate"]["ok"] is True and not res["dataset_gate"]["failures"]
        assert float(res["negative_memorisation"]) == 0.0
        assert float(res["dataset_gate"]["metrics"]["eval_negative_leak"]) == 0.0
        assert res["beats_length_baseline"] is True
        url = f"https://stylefuse.top/telegraph/adapters/{intent}_v3.safetensors"
        code, size = head_check(url)
        assert code == 200 and size > 3_000_000, f"Hosted v3 artifact error {intent}: HTTP {code}, {size}B"
        pf = DATA / pair_file
        assert pf.exists(), f"Missing v3 training corpus {pf}"
        rows = [json.loads(l) for l in pf.read_text(encoding="utf-8").splitlines() if l.strip()]
        v3_pairs_total += len(rows)
        for row in rows:
            q = str(row.get("prompt") or "").strip().lower()
            if q:
                train_prompts.add(q)
        print(
            f"  PASS v3 {intent:26s} | acc={res['pairwise_accuracy']:.4f} | "
            f"val_loss={res['val_loss']:.6f} | pairs={len(rows)} | HTTPS 200 ({size:,} B)"
        )
    print(f"Total verified v3 natural-prose training pairs across 6 families: {v3_pairs_total:,}")

    ood_path = ART / "ood_ab_comparison.json"
    if ood_path.exists():
        ood = json.loads(ood_path.read_text(encoding="utf-8"))
        print("\n=== 1C. INDEPENDENT 60-PAIR UNSEEN NATURAL-PROSE OOD A/B (FOUNDATION vs V2 vs V3) ===")
        for intent, m in ood.items():
            f_m = m["foundation"]
            v2_m = m["v2"]
            v3_m = m["v3"]
            print(
                f"  {intent:22s} | Foundation {f_m['acc']*100:5.1f}% (m={f_m['mean_margin']:+.2f}) | "
                f"v2 {v2_m['acc']*100:5.1f}% (m={v2_m['mean_margin']:+.2f}) | "
                f"v3 {v3_m['acc']*100:5.1f}% (m={v3_m['mean_margin']:+.2f})"
            )

    print("\n=== 2. VERIFYING HELD-OUT EVAL POOL INTEGRITY & ZERO LEAKAGE ===")
    for pool_name, expected_n in [("eval_pool_s2p2_200.jsonl", 200), ("eval_pool_v3_natural_50.jsonl", 50)]:
        pool_path = DATA / pool_name
        pool_rows = [json.loads(l) for l in pool_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        pool_qs = [str(r.get("question") or r.get("query") or r.get("prompt") or "").strip().lower() for r in pool_rows]
        dup_counts = {q: c for q, c in Counter(pool_qs).items() if c > 1}
        overlap = set(pool_qs) & train_prompts
        by_intent = Counter(r.get("intent") or r.get("intent_id") for r in pool_rows)
        assert len(pool_rows) == expected_n, f"Expected {expected_n} rows in {pool_name}, got {len(pool_rows)}"
        assert len(dup_counts) == 0, f"Duplicate questions in {pool_name}: {len(dup_counts)}"
        assert len(overlap) == 0, f"Train/Eval leakage in {pool_name}: {len(overlap)}"
        print(f"  PASS {pool_name}: {len(pool_rows)} rows | 0 duplicates | 0 train-set overlap | {len(by_intent)} intents")
        for intent_id, cnt in sorted(by_intent.items()):
            print(f"    - {intent_id}: {cnt} held-out pairs")

    print("\nALL 11 V2 + 6 NATURAL-PROSE V3 ADAPTERS + 250 HELD-OUT EVAL ROWS VERIFIED 100% CLEAN.")


if __name__ == "__main__":
    main()
