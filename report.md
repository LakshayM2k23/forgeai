# ForgeAI report: ship-spares

*Backend:* `offline`  |  *LLM calls:* 0  |  *Seed:* 7  |  *Wall time:* 0.1s

> **Read this first.** This run used the deterministic OFFLINE backend (no language model). Retrieval, refusal and extractive answering are real and the numbers below are real, but answers are copied sentences, so *groundedness is trivially high* and prompt rewrites cannot change behaviour (only structured parameters do). Re-run with `--backend ollama` to exercise the LLM paths.

## 1. Headline

- Baseline: **82%** overall (23/28); dev 81%, holdout 86%
- Final (v2): **96%** overall (27/28); dev 95%, holdout 100%
- Holdout cases were never used to choose fixes, so the holdout number is the less optimistic one.

## 2. Requirements and groundability guard

Audience: procurement team. Tone: professional, concise, plain English. Clarifying questions asked: 4 (max 5); 4 auto-answered.

| Requested topic | Doc coverage | Verdict |
|---|---|---|
| spare parts | 1.0 | supported |
| unit prices | 1.0 | supported |
| lead times | 1.0 | supported |
| order totals | 1.0 | supported |
| supplier terms | 1.0 | supported |
| purchase approval procedure | 1.0 | supported |
| live stock levels from our ERP | 0.3 | unsupported |
- ⚠ Documents do not support: live stock levels from our ERP. The agent will refuse these instead of guessing.
- ⚠ Requested action 'negotiate prices with suppliers by email.' needs a side-effecting tool; none is in the registry. The agent will explain the process but not perform it.

## 3. Tool selection

| Tool | Attached | Evidence |
|---|---|---|
| csv_lookup | yes | brief mentions 'spare' |
| calculator | yes | brief mentions 'calculate' |
| http_api | no | no evidence in the brief that this tool is needed |
| current_date | yes | brief mentions 'today' |

## 4. Eval set

28 cases kept ({'answerable': 12, 'edge_ambiguous': 3, 'edge_cross_doc': 3, 'out_of_scope': 10}); 2 dropped by mechanical validation: [{'id': 'c04', 'reason': 'duplicate question'}, {'id': 'c12', 'reason': 'duplicate question'}]. All generated from the documents by `forge/evalgen.py` / `prompts/evalgen_qa.txt`.

## 5. Per-iteration scorecard

| Iter | Action | Overall | Dev | Holdout | Failures by category |
|---|---|---|---|---|---|
| 0 | baseline | 82% | 81% | 86% | {'prompt_defect': 5} |
| 1 | accepted | 86% | 86% | 86% | {'prompt_defect': 4} |
| 2 | accepted | 96% | 95% | 100% | {'prompt_defect': 1} |
| 3 | reverted (dev score did not improve) | 96% | 95% | 100% | {'prompt_defect': 1} |

## 6. Change log

- **Iter 1** `generation.max_sentences`: 2 → 3 (answer omitted required facts: allow longer answers). Targeted prompt_defect cases ['c03', 'c11', 'c16', 'c17']. Dev 81% → 86%; fixed ['c17']; newly broken []. **accepted**
- **Iter 2** `generation.max_sentences`: 3 → 4 (answer omitted required facts: allow longer answers). Targeted prompt_defect cases ['c03', 'c11', 'c16']. Dev 86% → 95%; fixed ['c03', 'c11', 'c18']; newly broken []. **accepted**
- **Iter 3** `generation.max_sentences`: 4 → 5 (answer omitted required facts: allow longer answers). Targeted prompt_defect cases ['c16']. Dev 95% → 95%; fixed []; newly broken []. **reverted (dev score did not improve)**

## 7. What still fails, and why

- `c16` [edge_cross_doc, dev] **prompt_defect**: "Compare what 'NordMarine Supply AS - Terms of Supply (supplier NM01)' says about shipping and delivery with what 'OceanParts Ltd - Terms of Supply (supplier OP02)' says about shipping and delivery."
  - why: right source retrieved but only 50% of key facts stated (needs 99%)
  - answer: "Customs clearance is handled by OceanParts for deliveries to major ports. Express air delivery within 5 days is available at a surcharge of 25% of the order val" | sources used: ['supplier_terms_nordmarine.md', 'supplier_terms_oceanparts.md'] | retrieved: ['supplier_terms_nordmarine.md', 'supplier_terms_oceanparts.md']

## 8. Why you can (partly) trust the judge

Judge canaries: 109 synthetic good/bad answers with known verdicts, judge accuracy **100%**.
Defences: deterministic fact/grounding/refusal checks are authoritative; any LLM judge can only veto, is run twice with facts in opposite order, sees no model identity, and is told length earns no credit (verbosity flag logged per case).

## 9. Known limitations

- Eval cases are derived from the documents, so they share the documents' vocabulary; real users paraphrase more.
- Ambiguous cases accept any matching section's facts; the agent never asks a clarifying question.
- `http_api` (open-meteo) needs network and is not exercised by evals.
- Groundedness uses token-support, not entailment; it catches invented numbers/terms, not subtle logical errors.
