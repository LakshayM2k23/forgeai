"""Smoke tests: python tests.py   (no network, no LLM needed)"""
import json, os, subprocess, sys
from forge.tools import calculator, current_date, http_api
from forge.util import fact_in, parse_json
from forge.agent import Agent
from forge.runner import load_agent
from forge.intake import extract_topics_actions

assert "2214" in calculator("What is 12 x 184.5?"), "calc qty x price"
assert "180.00" in calculator("What is 15% of 1200?")
assert calculator("what is 2026-11-29") is None, "dates are not arithmetic"
assert current_date("what is today's date").startswith("current_date: ")
assert "lookup failed" in http_api("weather in Chennai") or "now" in http_api("weather in Chennai")
assert fact_in("184.50", "unit_price_usd: 184.5") and fact_in("USD 1,200", "It costs $1200.00") is True
assert not fact_in("30 days", "within 14 days")
assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}
t, a = extract_topics_actions("It should cover leave and travel, and approve requests on their behalf.")
assert t == ["leave", "travel"] and len(a) == 1, (t, a)
ag = load_agent("runs/hr_policy/agent_definition.json")
o = ag.ask("How many days of annual leave do I get?")
assert not o["refused"] and "24" in o["answer"], o
assert ag.ask("What is the capital of Australia?")["refused"]
assert ag.ask("What is my payroll tax deduction?")["refused"]
sp = load_agent("runs/ship_spares/agent_definition.json")
assert sp.d["tools"] == ["csv_lookup", "calculator", "current_date"], sp.d["tools"]
assert "2214" in sp.ask("What is 12 x 184.5?")["answer"]
r = subprocess.run([sys.executable, "forgeai.py", "chat", "runs/hr_policy/agent_definition.json", "--backend", "offline", "--ask", "What is the meal allowance for international trips?"], capture_output=True, text=True)
assert "USD 70" in r.stdout, r.stdout + r.stderr
print("all smoke tests passed")
