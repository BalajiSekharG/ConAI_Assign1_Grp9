"""Template-based natural-language generation (deterministic, auditable responses)."""
from __future__ import annotations

from ..knowledge import GuideEntry, SetupChecklist, Step

DEVICE_QUESTION = ("Which device will you use for the visit? Reply with one of: "
                   "laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.")
VISIT_CODE_QUESTION = "What is your visit code? It is on your appointment confirmation and looks like TH-1234."
SPEED_QUESTION = "What download/upload speed did the test show (in Mbps)?"

WELCOME = ("Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your "
           "(simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, "
           "connection or app problems, and connect you to the waiting room when you're ready.")

HELP = ("I can help you:\n- check your visit code\n- go through the setup checklist for your device\n"
        "- fix camera, microphone, sound, connection, browser or app problems (with guide references)\n"
        "- show your progress ('what is left?')\n- join the simulated visit when everything is ready ('join my visit')\n"
        "You can correct details at any time, e.g. 'actually I'm on an iPhone' or 'my code is TH-7742'.")

OUT_OF_SCOPE = ("I can only help with setting up and joining your telehealth visit, so I can't answer that. "
                "For medical questions, prescriptions, billing or booking, please contact your clinic.")
URGENT = ("If this is a medical emergency, call your local emergency number now. I can't give medical advice; "
          "I only help with telehealth setup.")


def step_line(step: Step, done: bool) -> str:
    mark = "[x]" if done else "[ ]"
    optional = "" if step.required else " (optional)"
    return f"{mark} {step.title}{optional}"


def checklist_text(checklist: SetupChecklist, device: str | None, completed: list[str]) -> str:
    done, total = checklist.progress(device, completed)
    lines = [step_line(s, s.id in completed) for s in checklist.steps_for(device)]
    return f"Setup checklist for {checklist.device_labels.get(device, 'your device')} ({done}/{total} required done):\n" + "\n".join(lines)


def next_step_text(step: Step, done: int, total: int) -> str:
    return f"Next step ({done}/{total} required done): {step.title}.\n{step.instructions}"


def guide_text(entry: GuideEntry, attempt: int) -> str:
    intro = "Let's try this" if attempt == 1 else "OK, let's try another fix"
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(entry.steps, 1))
    return (f"{intro} - {entry.title}:\n{steps}\n"
            f"Source: Troubleshooting Guide [{entry.id}] \"{entry.title}\".\nDid that fix it? (yes/no)")


def visit_found_text(visit: dict, status: str, opens_at: str | None) -> str:
    base = f"Found your visit {visit['code']}: {visit['department']} with {visit['provider']} at {visit['start']}."
    if status == "too_early" and opens_at:
        base += f" The visit room opens at {opens_at}, but we can finish setup now."
    return base


def human_list(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]
