"""Run the five use cases and edge scenarios and write Markdown transcripts to docs/transcripts/.

Usage:  python scripts/run_scenarios.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from telehealth_assistant.evaluation.scenarios import EDGE_SCENARIOS, FIXED_NOW, SCENARIOS, run_scenario  # noqa: E402

OUT = ROOT / "docs" / "transcripts"


def to_markdown(sc, state, transcript) -> str:
    lines = [f"# {sc.id} - {sc.title}", "", f"**Goal:** {sc.goal}", "",
             f"**Success criteria:** {sc.criteria}", "",
             f"**Simulated clock:** {FIXED_NOW:%Y-%m-%d %H:%M}", "", "---", ""]
    for role, text, res in transcript:
        if role == "user":
            meta = f"intent=`{res.intent}` conf={res.confidence}"
            if res.entities:
                meta += f" entities=`{res.entities}`"
            if res.actions:
                meta += f" actions=`{res.actions}`"
            lines += [f"**User:** {text or '(empty)'}  ", f"<sub>{meta}</sub>", ""]
        else:
            body = text.replace("\n", "  \n")
            lines += [f"**Assistant:**  \n{body}", ""]
    lines += ["---", "", f"**Result:** {'PASS' if sc.success(state) else 'FAIL'}  ",
              f"Final completed steps: {state.completed_steps}  ", f"Outcome: {state.outcome}  ",
              f"Corrections: {state.corrections}  ", f"Escalations: {state.escalations}", ""]
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for sc in SCENARIOS + EDGE_SCENARIOS:
        state, transcript = run_scenario(sc)
        (OUT / f"{sc.id}.md").write_text(to_markdown(sc, state, transcript), encoding="utf-8")
        print(f"{sc.id}: {'PASS' if sc.success(state) else 'FAIL'} -> docs/transcripts/{sc.id}.md")


if __name__ == "__main__":
    main()
