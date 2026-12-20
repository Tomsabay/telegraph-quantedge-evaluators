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

    print(f"\nTotal verified training pairs across 11 families: {total_train_pairs:,} ({len(train_prompts):,} unique prompts)")

    print("\n=== 2. VERIFYING HELD-OUT EVAL POOL INTEGRITY & ZERO LEAKAGE ===")
    pool_path = DATA / "eval_pool_s2p2_200.jsonl"
    pool_rows = [json.loads(l) for l in pool_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    pool_qs = [str(r.get("question") or r.get("query") or r.get("prompt") or "").strip().lower() for r in pool_rows]
    dup_counts = {q: c for q, c in Counter(pool_qs).items() if c > 1}
    overlap = set(pool_qs) & train_prompts
    by_intent = Counter(r.get("intent") or r.get("intent_id") for r in pool_rows)

    assert len(pool_rows) == 200, f"Expected 200 eval pool rows, got {len(pool_rows)}"
    assert len(dup_counts) == 0, f"Duplicate questions found: {len(dup_counts)}"
    assert len(overlap) == 0, f"Train/Eval leakage detected: {len(overlap)}"

    print(f"  PASS eval_pool_s2p2_200.jsonl: {len(pool_rows)} rows | 0 duplicates | 0 train-set overlap | {len(by_intent)} intents:")
    for intent_id, cnt in sorted(by_intent.items()):
        print(f"    - {intent_id}: {cnt} held-out pairs")

    print("\nALL 11 ADAPTERS + 200-ROW HELD-OUT EVAL POOL VERIFIED 100% CLEAN.")


if __name__ == "__main__":
    main()
