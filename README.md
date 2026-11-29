# ForgeAI - the agent that builds agents

`brief + document folder -> requirements -> groundability check -> agent definition -> generated evals -> judge -> critic/optimizer (<=3 iters) -> honest report`

```bash
pip install -r requirements.txt
ollama pull qwen2.5:3b                       # any small open model; or skip and use --backend offline
python forgeai.py build --auto --brief "I need an assistant that ..." --docs path/to/docs --out runs/mine
python forgeai.py chat runs/mine/agent_definition.json          # generic runner: loads ANY produced definition
python forgeai.py eval runs/mine/agent_definition.json --evalset runs/mine/eval_set.json   # regression mode
python tests.py
```
`--auto` = unattended (review mode). Without it (and with a TTY) the interviewer asks up to 5 questions interactively; `--approve` pauses for a human
to edit `requirements.json`. `--answers file.json` supplies answers. `--budget-seconds N` stops the loop early. `--judge-model X` uses a *different*
model for the LLM judge (self-preference defence).

## Core requirements -> where
| # | Requirement | Implementation |
|---|---|---|
| 1 | Intake, <=5 questions, requirements doc | `forge/intake.py` (`build_questions` hard-caps at 5) -> `requirements.json` |
| 2 | Groundability guard | `intake.groundability`: idf-weighted topic coverage vs. the docs + unsupported *actions*; gaps become must-refuse rules and report warnings; if nothing is supported the factory refuses to build (`BLOCKED.json`) |
| 3 | Agent generator | `forge/generator.py`: prompt, chunking/retrieval params from doc stats, **evidence-gated tool attachment** (every tool decision + reason is logged), output contract |
| 4 | Eval generator (>=20, generated) | `forge/evalgen.py` + `prompts/evalgen_qa.txt`: answerable (with source + key facts), cloze, ambiguous, cross-document, out-of-scope, near-miss, prompt-injection, tool cases. Mechanical validation drops bad cases. 25% held out |
| 5 | Judge | `forge/judge.py`: deterministic facts/grounding/refusal/source checks are authoritative; invented-figure check; LLM judge may only veto, runs twice with facts reordered, is model-blind, verbosity flagged. **Judge canaries** feed known-good/known-bad answers to the judge and report its accuracy |
| 6 | Critic-optimizer | `forge/optimizer.py`: classify (retrieval_miss / prompt_defect / hallucination / wrong_refusal) -> one targeted lever per category -> re-run -> keep only if DEV improves, else revert. Logged in `iteration_log.json` |
| 7 | Honest report | `report.md`: scorecard per iteration, change log, remaining failures with reasons, limitations |
| 8 | Runnable product | `forge/runner.py`, `forgeai.py chat` |
| 9 | Two full demos | `runs/hr_policy/` (3 md + 1 PDF) and `runs/ship_spares/` (CSV + 3 md); all artifacts committed |

Stretch implemented: human checkpoint (`--approve`), budget/early stop, regression mode (`eval`), holdout split. Not implemented: prompt tournament, UI/hosting, human baseline.

## Honesty notes (please read)
* **The committed demo runs used `--backend offline`** (deterministic; no language model was available where this was built). Offline, every stage uses its
  rule-based path: BM25 retrieval + extractive answers. The numbers are real for that agent, but LLM code paths (`ollama`) were **not exercised against a real model**
  here; they are defensive (JSON validated, any failure falls back to the deterministic path and is logged). **Re-run both demos with Ollama before submitting**:
  `python forgeai.py build --auto --backend ollama --model qwen2.5:3b --brief "..." --docs demos/hr_policy/docs --out runs/hr_policy`
  (the exact briefs are in `demos/briefs.txt`).
* Eval sets come from the same documents the agent reads, so they under-test paraphrase. The offline agent also refused a natural question once during development
  that the eval set had not caught (see git history / `tests.py`), which is why `forge/util.py` has a question-phrasing stoplist.
* `http_api` (open-meteo) is implemented but needs network and is not covered by evals.
