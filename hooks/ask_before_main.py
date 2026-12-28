"""Makes Claude Code ask the user before a command pushes straight to main.

It reads the command as written, so it can miss one, such as a push inside a script.
"""
import json
import os
import re
import shlex
import subprocess
import sys

MAIN = {"main", "master"}
SEPARATORS = ";&|()\n"
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^\s*\2$", re.S | re.M)
BEFORE_GIT = re.compile(r"(\w+=.*|if|then|else|while|until|do|!|\{|timeout|\d+[smh]?)$", re.S)
REDIRECT_OR_COMMENT = re.compile(r"#|\d*[<>]")
CURRENT_BRANCH = re.compile(r"\$\(git (branch --show-current|rev-parse --abbrev-ref HEAD)\)")
VARIABLE = re.compile(r"\$(\w+)|\$\{(\w+)\}")


def split(command):
    """Yields the words of each simple command, and the separator after it."""
    command = HEREDOC.sub(r"\3", command.replace("\\\n", " ")) + "\n"
    command = re.sub(r"^\s*# .*", "", CURRENT_BRANCH.sub("HEAD", command), flags=re.M)
    lexer = shlex.shlex(command, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    try:
        tokens = list(lexer)
    except ValueError:  # an apostrophe in a comment at the end of a line
        tokens = re.findall(r"[;&|()\n]+|[^\s;&|()]+", re.sub("['\"]", "", command))
    words = []
    for token in tokens:
        if token.strip(SEPARATORS):
            words.append(token)
        else:
            yield words, token
            words = []


def pushes_to_main(command, folder):
    switched = {}  # the branch that the command itself switches each repo to
    variables = dict(os.environ)
    outside = folder
    for words, separator in split(command):
        words = [VARIABLE.sub(lambda m: variables.get(m[1] or m[2], m[0]), word) for word in words]
        while words and BEFORE_GIT.match(words[0]):
            name, _, value = words.pop(0).partition("=")
            variables[name] = value
        if words[:1] == ["cd"]:
            folder = go(folder, *words[1:2])
        elif words[:3] == ["gh", "pr", "checkout"]:
            switched[git(folder, "rev-parse", "--show-toplevel")] = "the pull request's branch"
        elif words[:1] == ["git"] and git_pushes_to_main(words[1:], folder, switched):
            return True
        if "(" in separator:
            outside = folder
        if ")" in separator:
            folder = outside
    return False


def git_pushes_to_main(words, folder, switched):
    while words and words[0] in ("-C", "-c"):
        if words[0] == "-C":
            folder = go(folder, *words[1:2])
        words = words[2:]
    end = next((i for i, word in enumerate(words) if REDIRECT_OR_COMMENT.match(word)), None)
    verb, words = words[:1], words[1:end]
    flags = {word for word in words if word.startswith("-")}
    names = [word for word in words if word not in flags]
    if verb in (["checkout"], ["switch"]):
        repo = git(folder, "rev-parse", "--show-toplevel")
        if "-" in flags:
            switched.pop(repo, None)
        elif flags & {"-b", "-B", "-c", "-C", "--create"} or (
            len(names) == 1 and "--" not in flags and not os.path.exists(os.path.join(folder, names[0]))
        ):
            switched[repo] = names[0]
    if verb != ["push"] or flags & {"-n", "--dry-run"}:
        return False
    targets = [name.split(":")[-1].lstrip("+") for name in names[1:]]
    if not targets and "--tags" not in flags:
        targets = ["HEAD"]
    if "HEAD" in targets:
        repo = git(folder, "rev-parse", "--show-toplevel")
        targets.append(switched.get(repo) or git(folder, "branch", "--show-current"))
    return bool(flags & {"--all", "--mirror"} or MAIN & {t.removeprefix("refs/heads/") for t in targets})


def go(folder, path=""):
    return folder if "$" in path else os.path.join(folder, os.path.expanduser(path))


def git(folder, *args):
    return subprocess.run(["git", "-C", folder, *args], capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    call = json.load(sys.stdin)
    if pushes_to_main(call["tool_input"]["command"], call["cwd"]):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "This pushes straight to main, without a pull request.",
        }}))
