# QuantEdge Labs — Telegraph Protocol Evaluator Adapters & Held-Out Evaluation Material

Public reproducible repository for **QuantEdge Labs**' Evaluator Adapter submissions and held-out Evaluation Pool contributions on the **Telegraph Protocol (`anjoman.ai`) — Season II · Part 2**.

## Summary of Verified Evaluator Adapters (5 Canonical Families)

All five LoRA scoring adapters are trained against the exact SHA-256-verified `lytang/MiniCheck-DeBERTa-v3-Large` foundation (`ec915083f2861de46875bfafee1a9c93070d81d71a91cb22689a4adb4705b726`, rank `8`, alpha `16`, `lora-v2` ABI) using 240-pair symmetric counterfactual preference corpora passing `train_adapter.py` dataset gates (`ok: true`, `failures: []`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `length_shortcut_acc: 0.500`) and `adapterbuild lora` Stage-1 verification (`stage1: true`).

| Family (Class) | Status / Reg ID | Held-Out Pairwise Acc (`n=36`) | Val Loss | Neg. Mem. | Hosted `.safetensors` (HTTPS `200 OK`) | Keccak-256 | Live `adapterexec` / On-Chain Tx |
|---|---|---|---|---|---|---|---|
| **`CONTRACT_OBLIGATION_AUDIT`** (`judgment`) | **On-Chain `#1741`** | **100.0%** | `0.002838` | `0.0` | [CONTRACT_OBLIGATION_AUDIT.safetensors](https://stylefuse.top/telegraph/adapters/CONTRACT_OBLIGATION_AUDIT.safetensors) (`3,162,936 B`) | `0xa93a8ae6d686a067879b0de92429a83345104bb481786a7ea2246bc88b65ded2` | `https://stylefuse.top/telegraph-eval/contract` · [`0xe4b687da...bb78953c`](https://sepolia.etherscan.io/tx/0xe4b687da464f322f087cfa2a199ba62fd0c7207ba7c3345f1d1171cbbb78953c) |
| **`TEXT_CLASSIFICATION`** (`judgment`) | **On-Chain `#1742`** | **100.0%** | `0.000004` | `0.0` | [TEXT_CLASSIFICATION.safetensors](https://stylefuse.top/telegraph/adapters/TEXT_CLASSIFICATION.safetensors) (`3,162,928 B`) | `0xf4d86dd740d36a722040398bb2e34af44d57b1b88e8a8dcc22aec51cd31590b2` | `https://stylefuse.top/telegraph-eval/textclass` · [`0x8b0a2471...410c33ec`](https://sepolia.etherscan.io/tx/0x8b0a2471098c22a0c8dece6bee6cc826c17c211c326fd991fb5b0807410c33ec) |
| **`CODE_REVIEW`** (`judgment`) | **Stage-1 Verified & Hosted** | **100.0%** | `0.000052` | `0.0` | [CODE_REVIEW.safetensors](https://stylefuse.top/telegraph/adapters/CODE_REVIEW.safetensors) (`3,162,920 B`) | `0x63c0c4a686a0863e91d28dc2ce938e78e4d0828cbcf23f4210295c52ca67ec9e` | Manifest: [CODE_REVIEW.safetensors.manifest.json](https://stylefuse.top/telegraph/adapters/CODE_REVIEW.safetensors.manifest.json) |
| **`LLM_OUTPUT_EVALUATION`** (`judgment`) | **Stage-1 Verified & Hosted** | **100.0%** | `0.000010` | `0.0` | [LLM_OUTPUT_EVALUATION.safetensors](https://stylefuse.top/telegraph/adapters/LLM_OUTPUT_EVALUATION.safetensors) (`3,162,928 B`) | `0x182b10ae6821297d485841ca58b2d9658941d9b83035f74b30ead3864b2eafab` | Manifest: [LLM_OUTPUT_EVALUATION.safetensors.manifest.json](https://stylefuse.top/telegraph/adapters/LLM_OUTPUT_EVALUATION.safetensors.manifest.json) |
| **`VULNERABILITY_TRIAGE`** (`hybrid`) | **Stage-1 Verified & Hosted** | **100.0%** | `0.000009` | `0.0` | [VULNERABILITY_TRIAGE.safetensors](https://stylefuse.top/telegraph/adapters/VULNERABILITY_TRIAGE.safetensors) (`3,162,928 B`) | `0xde216bb082fe64397d49ebb9eb9eee3edb4fc3d65022b07f7d2df263287ffb3e` | Manifest: [VULNERABILITY_TRIAGE.safetensors.manifest.json](https://stylefuse.top/telegraph/adapters/VULNERABILITY_TRIAGE.safetensors.manifest.json) |

### Anti-Shortcut Dataset Gate Verification (`train_adapter.py`)

1. **`CONTRACT_OBLIGATION_AUDIT`** (`data/contract_obligation_audit_pairs.jsonl`, `240` pairs): 12 commercial-contract archetypes with 50/50 polarity swap (`ok: true`, `warnings: []`, `length_shortcut_acc: 0.500`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `surface_probe_acc: 0.5944`).
2. **`TEXT_CLASSIFICATION`** (`data/text_classification_pairs.jsonl`, `240` pairs): 12 multi-class enterprise classification domains (`ok: true`, `warnings: []`, `reference_overlap_acc: 0.500`, `length_shortcut_acc: 0.500`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`).
3. **`CODE_REVIEW`** (`data/code_review_pairs.jsonl`, `240` pairs): 10 software & scientific-computing defect classes (SQL injection, off-by-one bounds, TOCTOU locks, SI vs. mm-MPa-tonne unit collisions, mutable default args, constant-time HMAC, FD leaks, unpinned RNG, `wrapping_sub` underflow, SSRF; `ok: true`, `failures: []`, `length_shortcut_acc: 0.500`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `surface_probe_acc: 0.2972`).
4. **`LLM_OUTPUT_EVALUATION`** (`data/llm_output_evaluation_pairs.jsonl`, `240` pairs): 8 scientific & alignment evaluation axes (numerical faithfulness, causal direction, evidence scope vs. extrapolation, verification pass/fail thresholds, JSON constraints, DOI citation grounding, epistemic abstention, unit conversion; `ok: true`, `failures: []`, `length_shortcut_acc: 0.500`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `surface_probe_acc: 0.4472`).
5. **`VULNERABILITY_TRIAGE`** (`data/vulnerability_triage_pairs.jsonl`, `240` pairs): 8 smart-contract, ZK, and Web2 security triage classes (missing signer check, reentrancy CEI, PDA close token freeze, JWT `alg=none`, path traversal, duplicate nullifier bypass, P2P spoofing, policy scope filtering; `ok: true`, `failures: []`, `length_shortcut_acc: 0.500`, `eval_negative_leak: 0.0`, `unique_rejected_frac: 1.0`, `surface_probe_acc: 0.3722`).

## Held-Out Evaluation Pool Contribution

- **`data/eval_pool_contract_obligation_25.jsonl`** (`scripts/build_eval_pool_contract_25.py`): **25 completely disjoint commercial-contract obligation audit preference pairs** — uploaded & verified on `anjoman.ai/dashboard/eval` for `CONTRACT_OBLIGATION_AUDIT_GENERAL` (**25 stored, 0 refused, `Admitted · 25`**; total QuantEdge admitted Evaluation Pool rows: **90 across 4 intents**).

## Reproduction

```bash
# 1. Regenerate symmetric counterfactual training pairs
python3 scripts/build_code_review_pairs.py
python3 scripts/build_llm_eval_pairs.py
python3 scripts/build_vuln_triage_pairs.py

# 2. Train & export against pinned MiniCheck-DeBERTa-v3-Large foundation
python3 -m float_runtime.train_adapter --intent CODE_REVIEW --data data/code_review_pairs.jsonl --out runs/CODE_REVIEW --epochs 3 --lora-rank 8 --lora-alpha 16 --lr 2e-4
python3 tools/minicheck/export_adapter.py --peft runs/CODE_REVIEW/adapter --manifest foundation/foundation.json --class judgment --intent CODE_REVIEW --max-tokens 512 --out runs/CODE_REVIEW/CODE_REVIEW.safetensors

# 3. Stage-1 verify package
./adapterbuild lora --intent CODE_REVIEW --class judgment --package runs/CODE_REVIEW/CODE_REVIEW.safetensors --foundation foundation/foundation.json
```

## Smoke-Test Live Endpoints

```bash
curl -sS -X POST https://stylefuse.top/telegraph-eval/contract \
  -H 'Content-Type: application/json' \
  -d '{"batch":[{"tokens":[1,325,279,643,2]}]}'

curl -sS -X POST https://stylefuse.top/telegraph-eval/textclass \
  -H 'Content-Type: application/json' \
  -d '{"batch":[{"tokens":[1,325,279,643,2]}]}'
```

## License

MIT
