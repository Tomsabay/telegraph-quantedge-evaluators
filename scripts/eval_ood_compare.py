#!/usr/bin/env python3
"""
Independent OOD Natural-Prose A/B Benchmark on winpc RTX 4060:
Compares Raw MiniCheck Foundation vs. Old LoRA-v2 Adapter vs. New Natural-Prose LoRA-v3 Adapter
on `v3_ood_benchmark.jsonl` (60 completely unseen natural-prose pairs, 10 per intent).

Uses the EXACT `render_with_ref` input format and `logit[1] - logit[0]` scoring formula
from `float_runtime/train_adapter.py` to faithfully simulate Anjoman's hidden competition!
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForSequenceClassification, PreTrainedTokenizerFast

sys.path.insert(0, str(Path(__file__).resolve().parent))
from float_runtime.train_adapter import NODE_MAX_LEN, TRAINING_BASE_DIR, render_with_ref


def score_texts(model, tokenizer, device, texts: list[str], batch_size: int = 8) -> list[float]:
    scores: list[float] = []
    model.eval()
    with torch.no_grad():
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            enc = tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=NODE_MAX_LEN,
                return_tensors="pt",
            ).to(device)
            logits = model(**enc).logits
            diff = (logits[:, 1] - logits[:, 0]).float().cpu().tolist()
            scores.extend(diff)
    return scores


def eval_rows(model, tokenizer, device, rows: list[dict]) -> dict:
    ch_texts = [render_with_ref(r["prompt"], r["truth"], r["chosen"]) for r in rows]
    rj_texts = [render_with_ref(r["prompt"], r["truth"], r["rejected"]) for r in rows]
    ch_s = score_texts(model, tokenizer, device, ch_texts)
    rj_s = score_texts(model, tokenizer, device, rj_texts)
    wins = sum(1 for c, r in zip(ch_s, rj_s) if c > r)
    ties = sum(1 for c, r in zip(ch_s, rj_s) if c == r)
    margins = [c - r for c, r in zip(ch_s, rj_s)]
    return {
        "n": len(rows),
        "wins": wins,
        "ties": ties,
        "acc": round(wins / max(1, len(rows)), 4),
        "mean_margin": round(sum(margins) / max(1, len(margins)), 4),
        "min_margin": round(min(margins), 4) if margins else 0.0,
    }


def main() -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    base_dir = Path(TRAINING_BASE_DIR)
    tok = PreTrainedTokenizerFast(
        tokenizer_file=str(base_dir.parent / "tokenizer.json"),
        unk_token="[UNK]", sep_token="[SEP]", pad_token="[PAD]", cls_token="[CLS]", mask_token="[MASK]",
    )
    ood_path = Path("v3_data/v3_ood_benchmark.jsonl")
    all_rows = [json.loads(x) for x in ood_path.read_text(encoding="utf-8").splitlines() if x.strip()]

    intents = [
        "FINANCIAL_DATA",
        "VULNERABILITY_TRIAGE",
        "CODE_PATCH_VERIFY",
        "SECURITY_REVIEW",
        "ACADEMIC_SEARCH",
        "TEXT_CLASSIFICATION",
    ]

    report: dict[str, dict] = {}
    base_model = AutoModelForSequenceClassification.from_pretrained(str(base_dir), num_labels=2).to(device)
    print(f"Loaded foundation base on {device}")

    for intent in intents:
        rows = [r for r in all_rows if r["intent"] == intent]
        f_res = eval_rows(base_model, tok, device, rows)
        report[intent] = {"foundation": f_res}

    del base_model
    torch.cuda.empty_cache()

    for intent in intents:
        rows = [r for r in all_rows if r["intent"] == intent]
        for label, peft_dir in [
            ("v2", Path(f"runs/{intent}/adapter")),
            ("v3", Path(f"runs_v3/{intent}/adapter")),
        ]:
            if not peft_dir.exists():
                report[intent][label] = {"missing": str(peft_dir)}
                continue
            m = AutoModelForSequenceClassification.from_pretrained(str(base_dir), num_labels=2)
            # Load saved classifier head if exported separately or via peft modules_to_save
            pm = PeftModel.from_pretrained(m, str(peft_dir)).to(device)
            res = eval_rows(pm, tok, device, rows)
            report[intent][label] = res
            del pm, m
            torch.cuda.empty_cache()

        f = report[intent]["foundation"]
        v2 = report[intent].get("v2", {})
        v3 = report[intent].get("v3", {})
        print(
            f"{intent:22s} | Foundation: {f['acc']*100:5.1f}% (m={f['mean_margin']:+.2f}) | "
            f"v2: {v2.get('acc', -1)*100:5.1f}% (m={v2.get('mean_margin', 0):+.2f}) | "
            f"v3: {v3.get('acc', -1)*100:5.1f}% (m={v3.get('mean_margin', 0):+.2f})"
        )

    out_path = Path("runs_v3/ood_ab_comparison.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved OOD A/B comparison -> {out_path}")


if __name__ == "__main__":
    main()
