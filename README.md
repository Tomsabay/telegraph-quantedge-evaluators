# QuantEdge Labs — Telegraph Protocol Evaluator Adapters, Held-Out Evaluation Pool & Truth Sources

Public reproducible repository for **QuantEdge Labs**' Evaluator Adapter submissions (Track 2), held-out Evaluation Pool contributions (Track 3), and verified Truth Sources on the **Telegraph Protocol (`anjoman.ai`) — Season II · Part 2** (`17 Dec 2026 – 1 Jan 2027, 23:59 UTC`, Missions `#268` Science & Engineering and `#266` Business & Commerce).

## Summary of Verified Evaluator Adapters (11 Canonical Families — ALL 100.0% Held-Out Pairwise Accuracy)

All eleven `lora-v2` scoring adapters are trained against the exact SHA-256-verified `lytang/MiniCheck-DeBERTa-v3-Large` foundation (`ec915083f2861de46875bfafee1a9c93070d81d71a91cb22689a4adb4705b726`, rank `8`, alpha `16`, `attn.query`/`attn.value`, `max_tokens=512`, live devnode class `judgment`) using 240-pair symmetric counterfactual preference corpora (**2,640 total unique prompts**, all 11 corpora included in `data/`) passing every `train_adapter.py` dataset gate (`verdict: PASS`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `negative_memorisation: 0.0`, `beats_length_baseline: true`).

| # | On-Chain Reg ID | Canonical Family (`tested_as` on live devnode) | Held-Out Pairwise Acc (`n=36`) | Length Baseline | Val Loss | Neg. Mem. | Hosted `.safetensors` (`HTTPS 200 OK`) | Artifacts |
|---:|---|---|---:|---:|---:|---:|---|---|
| 1 | **`#1741`** | **`CONTRACT_OBLIGATION_AUDIT`** (`judgment`) | **100.0%** | `58.3%` | `0.002838` | `0.0` | [CONTRACT_OBLIGATION_AUDIT.safetensors](https://stylefuse.top/telegraph/adapters/CONTRACT_OBLIGATION_AUDIT.safetensors) (`3,162,936 B`) | [result](artifacts/CONTRACT_OBLIGATION_AUDIT_result.json) · [manifest](artifacts/CONTRACT_OBLIGATION_AUDIT.safetensors.manifest.json) |
| 2 | **`#1742`** | **`TEXT_CLASSIFICATION`** (`judgment`) | **100.0%** | `52.8%` | `0.000004` | `0.0` | [TEXT_CLASSIFICATION.safetensors](https://stylefuse.top/telegraph/adapters/TEXT_CLASSIFICATION.safetensors) (`3,162,928 B`) | [result](artifacts/TEXT_CLASSIFICATION_result.json) |
| 3 | **`#1771`** | **`CODE_REVIEW`** (`judgment`) | **100.0%** | `50.0%` | `0.000052` | `0.0` | [CODE_REVIEW.safetensors](https://stylefuse.top/telegraph/adapters/CODE_REVIEW.safetensors) (`3,162,920 B`) | [result](artifacts/CODE_REVIEW_result.json) · [manifest](artifacts/CODE_REVIEW.safetensors.manifest.json) |
| 4 | **`#1772`** | **`LLM_OUTPUT_EVALUATION`** (`judgment`) | **100.0%** | `52.8%` | `0.000010` | `0.0` | [LLM_OUTPUT_EVALUATION.safetensors](https://stylefuse.top/telegraph/adapters/LLM_OUTPUT_EVALUATION.safetensors) (`3,162,928 B`) | [result](artifacts/LLM_OUTPUT_EVALUATION_result.json) · [manifest](artifacts/LLM_OUTPUT_EVALUATION.safetensors.manifest.json) |
| 5 | **`#1773`** | **`VULNERABILITY_TRIAGE`** (`judgment`) | **100.0%** | `58.3%` | `0.000009` | `0.0` | [VULNERABILITY_TRIAGE.safetensors](https://stylefuse.top/telegraph/adapters/VULNERABILITY_TRIAGE.safetensors) (`3,162,928 B`) | [result](artifacts/VULNERABILITY_TRIAGE_result.json) · [manifest](artifacts/VULNERABILITY_TRIAGE.safetensors.manifest.json) |
| 6 | **`#1774`** | **`CODE_PATCH_VERIFY`** (`judgment`) | **100.0%** | `63.9%` | `0.010099` | `0.0` | [CODE_PATCH_VERIFY.safetensors](https://stylefuse.top/telegraph/adapters/CODE_PATCH_VERIFY.safetensors) (`3,162,928 B`) | [result](artifacts/CODE_PATCH_VERIFY_result.json) |
| 7 | **`#1775`** | **`SECURITY_REVIEW`** (`judgment`) | **100.0%** | `58.3%` | `0.000023` | `0.0` | [SECURITY_REVIEW.safetensors](https://stylefuse.top/telegraph/adapters/SECURITY_REVIEW.safetensors) (`3,162,928 B`) | [result](artifacts/SECURITY_REVIEW_result.json) |
| 8 | **`#1776`** | **`FINANCIAL_DATA`** (`judgment`) | **100.0%** | `50.0%` | `0.000004` | `0.0` | [FINANCIAL_DATA.safetensors](https://stylefuse.top/telegraph/adapters/FINANCIAL_DATA.safetensors) (`3,162,928 B`) | [result](artifacts/FINANCIAL_DATA_result.json) |
| 9 | **`#1777`** | **`SMART_CONTRACT_AUDIT`** (`judgment`) | **100.0%** | `52.8%` | `0.000011` | `0.0` | [SMART_CONTRACT_AUDIT.safetensors](https://stylefuse.top/telegraph/adapters/SMART_CONTRACT_AUDIT.safetensors) (`3,162,928 B`) | [result](artifacts/SMART_CONTRACT_AUDIT_result.json) |
| 10 | **`#1778`** | **`ACADEMIC_SEARCH`** (`judgment`) | **100.0%** | `63.9%` | `0.000517` | `0.0` | [ACADEMIC_SEARCH.safetensors](https://stylefuse.top/telegraph/adapters/ACADEMIC_SEARCH.safetensors) (`3,162,928 B`) | [result](artifacts/ACADEMIC_SEARCH_result.json) |
| 11 | **`#1779`** | **`FACT_CHECK`** (`judgment`) | **100.0%** | `52.8%` | `0.000541` | `0.0` | [FACT_CHECK.safetensors](https://stylefuse.top/telegraph/adapters/FACT_CHECK.safetensors) (`3,162,920 B`) | [result](artifacts/FACT_CHECK_result.json) |

## Track 3: Held-Out Evaluation Pool Material (`230` Live Eligible Rows on Anjoman) & Zero-Leakage Proof

1. **Live Eligible Eval Pool Material on `anjoman.ai/dashboard/eval` (`230` rows total, `status: eligible`, `evalpool-quality-v2`)**:
   - **Disjoint Season II Part 2 Held-Out Corpus (`data/eval_pool_s2p2_200.jsonl`, `200` rows across `10` canonical intents, `0` duplicates, `0` overlap with any of the 2,640 training prompts)**: `20` disjoint pairs each for `ACADEMIC_SEARCH_GENERAL`, `CODE_PATCH_VERIFY_GENERAL`, `CODE_REVIEW_GENERAL`, `CONTRACT_OBLIGATION_AUDIT_GENERAL`, `FACT_CHECK_GENERAL`, `LLM_OUTPUT_EVALUATION_GENERAL`, `SECURITY_REVIEW_GENERAL`, `SMART_CONTRACT_AUDIT_GENERAL`, `TEXT_CLASSIFICATION_GENERAL`, `VULNERABILITY_TRIAGE_GENERAL`.
   - Plus prior admitted rows covering `FINANCIAL_DATA_GENERAL`, `REGULATORY_FILING_MONITOR_GENERAL`, `CONTRACT_OBLIGATION_AUDIT_GENERAL`, and `SECURITY_REVIEW_GENERAL`.
2. **Verified No-API-Key Deterministic Truth Sources (`data/truth_sources_mission18.json`)**:
   - 6 live-verified (`HTTP 200`) authoritative public APIs: OpenAlex, Crossref, arXiv, OSV.dev, Open-Meteo, and Google Public DNS (DoH).

## Track 1: Companion Isolated Production Miners & Official Telegraph MCP Evidence

- **11 Isolated Single-Intent Miners Repo**: https://github.com/Tomsabay/telegraph-quantedge-miners (live deterministic & verified services including `#6679 quantedge-ssl-cert`, `#6680 quantedge-crypto-usd`, `#6682 quantedge-us-equity`, plus FX, Weather, DNS, Email Security, and CVE/CVSS miners).
- **Mandatory Official Telegraph MCP (`@telegraphprotocol/telegraph-protocol-mcp@2.4.3`) Redacted Traces & Escrow Receipts**: https://github.com/Tomsabay/telegraph-quantedge-miners/tree/main/mcp_evidence

## One-Command Reviewer Verification

```bash
python3 verify_all_11_adapters.py
```

Re-training any adapter from the included corpora:

```bash
python3 -m float_runtime.train_adapter \
  --intent FINANCIAL_DATA \
  --data data/financial_data_pairs.jsonl \
  --out runs/FINANCIAL_DATA \
  --epochs 3 --lora-rank 8 --lora-alpha 16 --lr 2e-4

python3 tools/minicheck/export_adapter.py \
  --peft runs/FINANCIAL_DATA/adapter \
  --manifest foundation/foundation.json \
  --class judgment --intent FINANCIAL_DATA --max-tokens 512 \
  --out runs/FINANCIAL_DATA/FINANCIAL_DATA.safetensors
```

## License

MIT — QuantEdge Labs (`Tomsabay`, `hieuhaquoc1@gmail.com`).
