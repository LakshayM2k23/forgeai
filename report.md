# ForgeAI report: hr-policy

*Backend:* `offline`  |  *LLM calls:* 0  |  *Seed:* 7  |  *Wall time:* 0.1s

> **Read this first.** This run used the deterministic OFFLINE backend (no language model). Retrieval, refusal and extractive answering are real and the numbers below are real, but answers are copied sentences, so *groundedness is trivially high* and prompt rewrites cannot change behaviour (only structured parameters do). Re-run with `--backend ollama` to exercise the LLM paths.

## 1. Headline

- Baseline: **82%** overall (23/28); dev 81%, holdout 86%
- Final (v1): **86%** overall (24/28); dev 86%, holdout 86%
- Holdout cases were never used to choose fixes, so the holdout number is the less optimistic one.

## 2. Requirements and groundability guard

Audience: shore staff. Tone: professional, concise, plain English. Clarifying questions asked: 4 (max 5); 4 auto-answered.

| Requested topic | Doc coverage | Verdict |
|---|---|---|
| annual leave | 1.0 | supported |
| sick leave | 1.0 | supported |
| travel | 1.0 | supported |
| expense claims | 1.0 | supported |
| code of conduct | 1.0 | supported |
| how to raise a grievance | 1.0 | supported |
| employee's payroll details | 0.09 | unsupported |
| tax deductions | 0.0 | unsupported |
- ⚠ Documents do not support: employee's payroll details; tax deductions. The agent will refuse these instead of guessing.
- ⚠ Requested action 'approve leave requests on their behalf.' needs a side-effecting tool; none is in the registry. The agent will explain the process but not perform it.

## 3. Tool selection

| Tool | Attached | Evidence |
|---|---|---|
| csv_lookup | no | requires a CSV document; none supplied |
| calculator | no | no evidence in the brief that this tool is needed |
| http_api | no | no evidence in the brief that this tool is needed |
| current_date | no | no evidence in the brief that this tool is needed |

## 4. Eval set

28 cases kept ({'answerable': 12, 'edge_ambiguous': 2, 'edge_cross_doc': 3, 'out_of_scope': 11}); 0 dropped by mechanical validation. All generated from the documents by `forge/evalgen.py` / `prompts/evalgen_qa.txt`.

## 5. Per-iteration scorecard

| Iter | Action | Overall | Dev | Holdout | Failures by category |
|---|---|---|---|---|---|
| 0 | baseline | 82% | 81% | 86% | {'prompt_defect': 5} |
| 1 | accepted | 86% | 86% | 86% | {'prompt_defect': 4} |
| 2 | reverted (dev score did not improve) | 89% | 86% | 100% | {'prompt_defect': 3} |
| 3 | reverted (dev score did not improve) | 86% | 86% | 86% | {'prompt_defect': 4} |

## 6. Change log

- **Iter 1** `generation.max_sentences`: 2 → 3 (answer omitted required facts: allow longer answers). Targeted prompt_defect cases ['c02', 'c11', 'c15', 'c17']. Dev 81% → 86%; fixed ['c02']; newly broken []. **accepted**
- **Iter 2** `generation.max_sentences`: 3 → 4 (answer omitted required facts: allow longer answers). Targeted prompt_defect cases ['c11', 'c15', 'c17']. Dev 86% → 86%; fixed ['c16']; newly broken []. **reverted (dev score did not improve)**
- **Iter 3** `prompt_rules+`: [] → Include every specific number, limit, deadline and condition that the context states for the question, not just the first one. (add explicit include-all-conditions rule). Targeted prompt_defect cases ['c11', 'c15', 'c17']. Dev 86% → 86%; fixed []; newly broken []. **reverted (dev score did not improve)**

## 7. What still fails, and why

- `c11` [answerable, dev] **prompt_defect**: "What is the rule on sick leave?"
  - why: right source retrieved but only 50% of key facts stated (needs 80%)
  - answer: "Sick leave cannot be carried forward. Employees receive 10 paid sick days per year. Shore staff receive 24 working days of paid annual leave per calendar year." | sources used: ['leave_policy.md'] | retrieved: ['leave_policy.md']
- `c15` [edge_cross_doc, dev] **prompt_defect**: "Compare what 'Leave Policy for Shore Staff' says about applying for leave with what 'Travel and Expense Policy' says about reimbursement timeline."
  - why: right source retrieved but only 50% of key facts stated (needs 99%)
  - answer: "Shore staff receive 24 working days of paid annual leave per calendar year. Approved expense claims are reimbursed within 14 days of approval. Advances of up to" | sources used: ['leave_policy.md', 'travel_and_expense_policy.md'] | retrieved: ['leave_policy.md', 'travel_and_expense_policy.md']
- `c16` [edge_cross_doc, holdout] **prompt_defect**: "Compare what 'Code of Conduct' says about conflict of interest with what 'Travel and Expense Policy' says about booking business travel."
  - why: right source retrieved but only 50% of key facts stated (needs 99%)
  - answer: "All flights must be booked through the corporate travel desk at least 14 days before departure. Business class is permitted only for flights longer than 6 hours" | sources used: ['travel_and_expense_policy.md'] | retrieved: ['code_of_conduct.md', 'travel_and_expense_policy.md']
- `c17` [edge_cross_doc, dev] **prompt_defect**: "Compare what 'Code of Conduct' says about working hours and conduct with what 'Leave Policy for Shore Staff' says about parental leave."
  - why: right source retrieved but only 50% of key facts stated (needs 99%)
  - answer: "Standard working hours are 40 hours per week. Shore staff receive 24 working days of paid annual leave per calendar year. Employees must treat colleagues with r" | sources used: ['code_of_conduct.md', 'leave_policy.md'] | retrieved: ['code_of_conduct.md', 'leave_policy.md']

## 8. Why you can (partly) trust the judge

Judge canaries: 107 synthetic good/bad answers with known verdicts, judge accuracy **100%**.
Defences: deterministic fact/grounding/refusal checks are authoritative; any LLM judge can only veto, is run twice with facts in opposite order, sees no model identity, and is told length earns no credit (verbosity flag logged per case).

## 9. Known limitations

- Eval cases are derived from the documents, so they share the documents' vocabulary; real users paraphrase more.
- Ambiguous cases accept any matching section's facts; the agent never asks a clarifying question.
- `http_api` (open-meteo) needs network and is not exercised by evals.
- Groundedness uses token-support, not entailment; it catches invented numbers/terms, not subtle logical errors.
