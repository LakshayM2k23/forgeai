#!/usr/bin/env python3
"""ForgeAI CLI.
  build : brief + docs folder -> tested agent definition + report (unattended with --auto)
  chat  : run any produced definition
  eval  : re-run a saved eval set against a definition (regression mode)"""
import argparse, json, os, sys
from forge.llm import get_llm
from forge.pipeline import PROMPTS, build
from forge.runner import chat
from forge.util import read_json, write_json


def main():
    ap = argparse.ArgumentParser(prog="forgeai")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--brief", required=True, help="one-paragraph brief, or @file.txt")
    b.add_argument("--docs", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--auto", action="store_true", help="unattended: auto-answer clarifying questions")
    b.add_argument("--answers", help="JSON file with answers keyed audience_tone/must_answer/must_refuse/gaps")
    b.add_argument("--approve", action="store_true", help="pause for human approval of requirements.json")
    b.add_argument("--max-iter", type=int, default=3)
    b.add_argument("--budget-seconds", type=int)
    for p in (b, sub.add_parser("chat"), sub.add_parser("eval")):
        p.add_argument("--backend", default="auto", choices=["auto", "ollama", "offline"])
        p.add_argument("--model", default="qwen2.5:3b")
        p.add_argument("--judge-model", help="a different model for the LLM judge (avoids self-preference)")
        p.add_argument("--host", default="http://localhost:11434")
    c = sub.choices["chat"]
    c.add_argument("definition")
    c.add_argument("--ask", help="single question, non-interactive")
    e = sub.choices["eval"]
    e.add_argument("definition")
    e.add_argument("--evalset", required=True)
    e.add_argument("--out", help="write results json")
    a = ap.parse_args()
    llm = get_llm(a.backend, a.model, a.host)
    if a.cmd == "build":
        brief = open(a.brief[1:], encoding="utf-8").read().strip() if a.brief.startswith("@") else a.brief
        interactive = not a.auto and not a.answers and sys.stdin.isatty()
        answers = read_json(a.answers) if a.answers else None
        build(brief, a.docs, a.out, llm, "interactive" if interactive else "auto", answers, a.max_iter, a.budget_seconds, a.judge_model, a.approve)
    elif a.cmd == "chat":
        chat(a.definition, llm, a.ask)
    else:
        from forge.agent import resolve_folder
        from forge.optimizer import evaluate, score
        d = read_json(a.definition)
        res = evaluate(d, resolve_folder(d, a.definition), read_json(a.evalset), llm, PROMPTS, a.judge_model)
        print(json.dumps(score(res), indent=2))
        for r in res:
            if not r["passed"]:
                print(f"FAIL {r['id']} [{r['category']}] {r['question']}  -> {r['why']}")
        if a.out:
            write_json(a.out, res)


if __name__ == "__main__":
    main()
