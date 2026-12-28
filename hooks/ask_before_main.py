"""Makes Claude Code ask the user before a command pushes straight to main.

It reads the command as written, so it misses pushes inside scripts and aliases.
"""
import json
import os
import re
import subprocess
import sys

MAIN = {"main", "master"}
REDIRECT = r"\d*[<>]+&?\s*[^\s;&|]*"
BEFORE_GIT = r"(\w+=\S*|then|do|else)$"


def pushes_to_main(command, folder):
    branch = None  # known only once the command itself switches branch
    command = re.sub(REDIRECT, " ", command.replace("\\\n", " "))
    for part in re.split(r"[;&|()\n]+", command):
        words = [word.strip("'\"") for word in part.split()]
        while words and re.match(BEFORE_GIT, words[0]):
            words.pop(0)
        if words[:1] == ["cd"]:
            folder = os.path.join(folder, *words[1:2])
        if not words or os.path.basename(words.pop(0)) != "git":
            continue
        where = folder
        while words and words[0].startswith("-"):
            if words.pop(0) in ("-C", "-c") and words:
                value = words.pop(0)
                where = os.path.join(folder, value) if "=" not in value else where
        verb, flags = words[:1], {word for word in words if word.startswith("-")}
        names = [word for word in words[1:] if word not in flags]
        if verb in (["checkout"], ["switch"]) and names and "--" not in flags:
            branch = names[0]
        if verb != ["push"] or flags & {"-n", "--dry-run"}:
            continue
        if flags & {"--all", "--branches", "--mirror"}:
            return True
        targets = [name.split(":")[-1].lstrip("+") for name in names[1:]]
        if not targets and "--tags" not in flags:
            targets = ["HEAD"]
        for target in targets:
            if target in ("HEAD", "@") or "$" in target:
                target = branch or current_branch(where)
            if target.removeprefix("refs/heads/") in MAIN:
                return True
    return False


def current_branch(folder):
    git = ["git", "-C", os.path.expanduser(folder), "branch", "--show-current"]
    return subprocess.run(git, capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    call = json.load(sys.stdin)
    if pushes_to_main(call["tool_input"]["command"], call["cwd"]):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "This pushes straight to main, without a pull request.",
        }}))
