# QuantEdge Labs — Telegraph Protocol Evaluator Adapters, Held-Out Evaluation Pool & Truth Sources

Public reproducible repository for **QuantEdge Labs**' Evaluator Adapter submissions, held-out Evaluation Pool contributions, and no-API-key Truth Sources on the **Telegraph Protocol (`anjoman.ai`) — Season II · Part 2** (Missions `#268` Science & Engineering and `#266` Business & Commerce).

## Summary of Verified Evaluator Adapters (11 Canonical Families — ALL 100.0% Held-Out Pairwise Accuracy)

All eleven `lora-v2` scoring adapters are trained against the exact SHA-256-verified `lytang/MiniCheck-DeBERTa-v3-Large` foundation (`ec915083f2861de46875bfafee1a9c93070d81d71a91cb22689a4adb4705b726`, rank `8`, alpha `16`, `attn.query`/`attn.value`, `max_tokens=512`, live devnode class `judgment`) using 240-pair symmetric counterfactual preference corpora passing all `train_adapter.py` dataset gates (`verdict: PASS`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `negative_memorisation: 0.0`).

| # | Canonical Family (`tested_as` on live devnode) | Held-Out Pairwise Acc (`n=36`) | Val Loss | Neg. Mem. | Hosted `.safetensors` (HTTPS `200 OK`) | SHA-256 | Artifacts / On-Chain Reg |
|---:|---|---:|---:|---:|---|---|---|
| 1 | **`CONTRACT_OBLIGATION_AUDIT`** (`judgment`) | **100.0%** | `0.002838` | `0.0` | [CONTRACT_OBLIGATION_AUDIT.safetensors](https://stylefuse.top/telegraph/adapters/CONTRACT_OBLIGATION_AUDIT.safetensors) (`3,162,936 B`) | — | **On-Chain `#1741`** · [`0xe4b687da...bb78953c`](https://sepolia.etherscan.io/tx/0xe4b687da464f322f087cfa2a199ba62fd0c7207ba7c3345f1d1171cbbb78953c) |
| 2 | **`TEXT_CLASSIFICATION`** (`judgment`) | **100.0%** | `0.000004` | `0.0` | [TEXT_CLASSIFICATION.safetensors](https://stylefuse.top/telegraph/adapters/TEXT_CLASSIFICATION.safetensors) (`3,162,928 B`) | — | **On-Chain `#1742`** · [`0x8b0a2471...410c33ec`](https://sepolia.etherscan.io/tx/0x8b0a2471098c22a0c8dece6bee6cc826c17c211c326fd991fb5b0807410c33ec) |
| 3 | **`CODE_REVIEW`** (`judgment`) | **100.0%** | `0.000052` | `0.0` | [CODE_REVIEW.safetensors](https://stylefuse.top/telegraph/adapters/CODE_REVIEW.safetensors) (`3,162,920 B`) | `9cc063b5c8b66abf...` | [result](artifacts/CODE_REVIEW_result.json) · [manifest](artifacts/CODE_REVIEW.safetensors.manifest.json) |
| 4 | **`LLM_OUTPUT_EVALUATION`** (`judgment`) | **100.0%** | `0.000010` | `0.0` | [LLM_OUTPUT_EVALUATION.safetensors](https://stylefuse.top/telegraph/adapters/LLM_OUTPUT_EVALUATION.safetensors) (`3,162,928 B`) | `b2f6450932067f85...` | [result](artifacts/LLM_OUTPUT_EVALUATION_result.json) · [manifest](artifacts/LLM_OUTPUT_EVALUATION.safetensors.manifest.json) |
| 5 | **`VULNERABILITY_TRIAGE`** (`judgment`) | **100.0%** | `0.000009` | `0.0` | [VULNERABILITY_TRIAGE.safetensors](https://stylefuse.top/telegraph/adapters/VULNERABILITY_TRIAGE.safetensors) (`3,162,928 B`) | `15823473ecd61d13...` | [result](artifacts/VULNERABILITY_TRIAGE_result.json) (re-exported `--class judgment` matching live devnode) |
| 6 | **`CODE_PATCH_VERIFY`** (`judgment`) | **100.0%** | `0.010099` | `0.0` | [CODE_PATCH_VERIFY.safetensors](https://stylefuse.top/telegraph/adapters/CODE_PATCH_VERIFY.safetensors) (`3,162,928 B`) | `97fc38cdb42bc895...` | [result](artifacts/CODE_PATCH_VERIFY_result.json) |
| 7 | **`SECURITY_REVIEW`** (`judgment`) | **100.0%** | `0.000023` | `0.0` | [SECURITY_REVIEW.safetensors](https://stylefuse.top/telegraph/adapters/SECURITY_REVIEW.safetensors) (`3,162,928 B`) | `ae7c5281dc2aed6e...` | [result](artifacts/SECURITY_REVIEW_result.json) |
| 8 | **`FINANCIAL_DATA`** (`judgment`) | **100.0%** | `0.000004` | `0.0` | [FINANCIAL_DATA.safetensors](https://stylefuse.top/telegraph/adapters/FINANCIAL_DATA.safetensors) (`3,162,928 B`) | `3d9adc8201b265a3...` | [result](artifacts/FINANCIAL_DATA_result.json) |
| 9 | **`SMART_CONTRACT_AUDIT`** (`judgment`) | **100.0%** | `0.000011` | `0.0` | [SMART_CONTRACT_AUDIT.safetensors](https://stylefuse.top/telegraph/adapters/SMART_CONTRACT_AUDIT.safetensors) (`3,162,928 B`) | `8931a0b32124c9ea...` | [result](artifacts/SMART_CONTRACT_AUDIT_result.json) |
| 10 | **`ACADEMIC_SEARCH`** (`judgment`) | **100.0%** | `0.000517` | `0.0` | [ACADEMIC_SEARCH.safetensors](https://stylefuse.top/telegraph/adapters/ACADEMIC_SEARCH.safetensors) (`3,162,928 B`) | `4a13357f90f98101...` | [result](artifacts/ACADEMIC_SEARCH_result.json) |
| 11 | **`FACT_CHECK`** (`judgment`) | **100.0%** | `0.000541` | `0.0` | [FACT_CHECK.safetensors](https://stylefuse.top/telegraph/adapters/FACT_CHECK.safetensors) (`3,162,920 B`) | `cc6f1f65746666d7...` | [result](artifacts/FACT_CHECK_result.json) |

## Track C: Held-Out Evaluation Pool Material & Verified Truth Sources

1. **On-Chain Admitted Eval Material (`110` rows currently live on `anjoman.ai/dashboard/eval`)**:
   - `FINANCIAL_DATA_GENERAL` (`40`), `CONTRACT_OBLIGATION_AUDIT_GENERAL` (`25`), `SECURITY_REVIEW_GENERAL` (`25`), `REGULATORY_FILING_MONITOR_GENERAL` (`20`).
2. **New Held-Out Season II Part 2 Corpus (`data/eval_pool_s2p2_200.jsonl`, `200` pairs across `10` canonical intents, `0` training overlap)**:
   - `20` disjoint pairs each for `ACADEMIC_SEARCH_GENERAL`, `CODE_PATCH_VERIFY_GENERAL`, `CODE_REVIEW_GENERAL`, `CONTRACT_OBLIGATION_AUDIT_GENERAL`, `FACT_CHECK_GENERAL`, `LLM_OUTPUT_EVALUATION_GENERAL`, `SECURITY_REVIEW_GENERAL`, `SMART_CONTRACT_AUDIT_GENERAL`, `TEXT_CLASSIFICATION_GENERAL`, `VULNERABILITY_TRIAGE_GENERAL`.
3. **Verified No-API-Key Deterministic Truth Sources (`data/truth_sources_mission18.json`)**:
   - 6 live-verified (`HTTP 200`) authoritative public APIs: OpenAlex, Crossref, arXiv, OSV.dev, Open-Meteo, and Google Public DNS (DoH).

## Track A: Live Production Miners

- **`Reg #6520` (`quantedge-labs-verified5`)**: `https://stylefuse.top/telegraph/quantedge-verified4-miner.yaml` (`SSL_VERIFICATION_CERT`, `CRYPTO_PRICE_USD`, `WEATHER_CHECK_TEMPERATURE` Passed; `DNS_RECORD_LOOKUP_GENERAL` queued).
- Live HTTPS endpoints (`200 OK`): `/x402/telegraph/{academic-search,ssl-check,dns-lookup,cve-lookup,weather,email-security,financial-data,crypto-price,stock-price,tvl-lookup,crypto-yield,regulatory-filings}`.

## Reproduction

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

MIT
