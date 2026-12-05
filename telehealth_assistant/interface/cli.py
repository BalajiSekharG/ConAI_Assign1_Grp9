"""Command-line chat client.

Run:  python -m telehealth_assistant.interface.cli [--debug] [--session ID]
"""
from __future__ import annotations

import argparse
import json

from .service import AssistantService


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Telehealth Setup Assistant (CLI)")
    parser.add_argument("--debug", action="store_true", help="show intent, confidence, entities and state each turn")
    parser.add_argument("--session", help="resume an existing session id")
    args = parser.parse_args(argv)

    service = AssistantService()
    if args.session and service.get_state(args.session):
        session_id = args.session
        print(f"Resumed session {session_id}.")
    else:
        session_id, welcome = service.start_session()
        print(f"[session {session_id}]\nAssistant: {welcome}")
    print("(type 'quit' to exit)")

    while True:
        try:
            text = input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nAssistant: Goodbye! Your progress is saved.")
            break
        result, state = service.chat(session_id, text)
        print(f"\nAssistant: {result.reply}")
        if args.debug:
            summary = service.manager.summary(state)
            print(f"  [intent={result.intent} conf={result.confidence} entities={result.entities} actions={result.actions}]")
            print(f"  [progress={summary['progress']} pending={summary['pending']} slots={json.dumps(summary['slots'])}]")
        if result.intent == "goodbye":
            break


if __name__ == "__main__":
    main()
