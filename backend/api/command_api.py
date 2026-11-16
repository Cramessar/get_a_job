"""AI tools installed on this computer and run as a command: Claude Code and Codex.
Only the fixed commands in config/assistant_kinds.json can run; nothing typed in the website becomes a command."""
import shutil
import subprocess
import sys

from models.assistant_models import AssistantUnavailable, Reply

LONGEST_WAIT = 600  # seconds


def is_installed(command: list[str]) -> bool:
    return shutil.which(command[0]) is not None


def ask_command(system: str, messages: list[dict], *, command: list[str], model: str, label: str) -> Reply:
    if not is_installed(command):
        raise AssistantUnavailable(f"{label} is not installed where this app runs.")
    turns = []
    for message in messages:
        content = message["content"]
        text = content if isinstance(content, str) else "\n\n".join(block["text"] for block in content)
        turns.append(("Your earlier reply:\n" if message["role"] == "assistant" else "") + text)
    prompt = f"{system}\n\n" + "\n\n".join(turns)
    run = []
    for part in command:  # "{model}" marks where the model option goes
        run += (["--model", model] if model else []) if part == "{model}" else [part]
    run[0] = shutil.which(run[0]) or run[0]  # Windows starts an installed ".cmd" tool only by its full path
    # The desktop app has no console, so a command-line tool would otherwise flash a black window.
    hidden = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)} if sys.platform == "win32" else {}
    try:  # the prompt goes in on standard input, never on the command line
        done = subprocess.run(run, input=prompt, capture_output=True, text=True, timeout=LONGEST_WAIT, check=False, **hidden)
    except subprocess.TimeoutExpired as error:
        raise AssistantUnavailable(f"{label} took too long to answer.") from error
    except OSError as error:
        raise AssistantUnavailable(f"{label} could not be started.") from error
    if done.returncode != 0 or not done.stdout.strip():
        reason = (done.stderr or done.stdout).strip().splitlines()[-1:] or ["no reason given"]
        raise AssistantUnavailable(f"{label} did not answer: {reason[0][:200]} Check that it is signed in.")
    return Reply(text=done.stdout.strip(), content=done.stdout.strip(), model=model or label)
