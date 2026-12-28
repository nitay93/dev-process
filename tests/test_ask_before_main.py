"""Runs the hook on commands in real git repos: python3 tests/test_ask_before_main.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).parent.parent / "hooks/ask_before_main.py"

ASKS = {
    "feature": [
        "git push origin main",
        "git push -u origin master",
        "git push --force origin +main",
        "git push origin HEAD:main",
        "git push origin 'feature:refs/heads/main'",
        "git push origin --delete main",
        "git push origin feature main",
        "git push --all",
        "git push --mirror",
        "git add . && git commit -m 'it is done' && git push origin main 2>&1 | tail -5",
        "git commit -m 'Fix it\n\n#12' && git push origin main",
        "git checkout main && git merge feature && git push",
        "git switch main && git push",
        "git checkout main && cd . && git push",
        "cd ../on-main && git push",
        "cd ~/'on-main' && git push",
        "git -C ../on-main push",
        "git -C $HOME/on-main push",
        "GIT_SSH_COMMAND='ssh -i key' git push origin main",
        "if git push origin main; then echo done; fi",
        "if true; then timeout 60 git push origin main; fi",
        "until git push origin main; do sleep 2; done",
        "while ! git push origin main; do sleep 2; done",
        "for i in 1 2; do git push origin main; done",
        "if false; then true; else git push origin main; fi",
        "cd ../on-main && (git pull) && git push",
        "true && { git push origin main; }",
        "BRANCH=main; git push origin $BRANCH",
        "REPO=../on-main && cd \"$REPO\" && git push",
        "git commit -F - <<'EOF' && git push origin main\nDocs\nEOF",
        "git push \\\n  origin main",
        "# don't wait\ngit push origin main\n# it's done",
        "git push origin 'main' # don't wait",
    ],
    "on-main": [
        "git push",
        "git push > /dev/null 2>&1",
        "git push origin",
        "git push origin HEAD",
        'git push origin "$(git branch --show-current)"',
        'git push origin "$(git rev-parse --abbrev-ref HEAD)"',
        "git push origin $(git rev-parse --abbrev-ref HEAD)",
        'BRANCH=$(git branch --show-current) && git push -u origin "${BRANCH}"',
        "git -c push.default=current push",
        "git checkout -- notes.txt && git push",
        "git checkout -- deleted.txt && git push",
        "git checkout notes.txt && git push",
        "git checkout HEAD notes.txt && git push",
        'cd "$(git rev-parse --show-toplevel)" && git push',
    ],
}
STAYS_QUIET = {
    "feature": [
        "git push",
        "git push -u origin feature 2>&1",
        "git push -u origin feature # then open a pull request against main",
        "git push --force-with-lease origin feature",
        "git push origin HEAD",
        'git push -u origin "$(git branch --show-current)"',
        "git push origin main-menu fix/main",
        "git push -n origin main",
        "git push --dry-run origin main",
        "git commit -m 'docs; git push origin main' && git push",
        "git commit -m \"$(cat <<'EOF'\nAsk \"first\"\n\ngit push origin main\nEOF\n)\" && git push",
        "cat > notes.txt <<'EOF'\ngit push origin main\nEOF\ngit add notes.txt",
        "git checkout main notes.txt && git push",
        "git checkout main && git pull && git checkout - && git push",
        "git -C ../on-main checkout main && git push",
        "(cd ../on-main && git pull) && git push",
        "git pull origin main && git push",
        "git log main",
    ],
    "on-main": [
        "git checkout -b new && git commit -m \"it's new\" && git push -u origin HEAD",
        "git switch -c new origin/main && git push",
        "git checkout -b new origin/main && git push",
        "git checkout -B new origin/main && git push",
        "gh pr checkout 5 && git merge origin/main && git push",
        "git switch --create new origin/main && git push",
        "git worktree add ../new -b new && cd ../new && git push -u origin HEAD",
        "git -C ../feature push -u origin HEAD",
        'TAG=$(git describe --tags) && git push origin "$TAG"',
        "git push origin $(git describe --tags)",
        "git push origin v1:refs/tags/v1",
        'git tag "v$V" && git push origin "v$V"',
        'for b in one two; do git push origin --delete "$b"; done',
        "git push --tags",
        "cd ../feature && git push",
        "git status",
    ],
}


class AskBeforeMain(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(temp.name)
        subprocess.run(["git", "init", "-q", "-b", "feature", self.top / "feature"], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.top / "on-main"], check=True)
        (self.top / "on-main/notes.txt").touch()

    def decision(self, folder, command):
        call = {"tool_input": {"command": command}, "cwd": str(self.top / folder)}
        done = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(call),
                              env={**os.environ, "HOME": str(self.top)}, capture_output=True, text=True, check=True)
        return done.stdout and json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"]

    def check(self, commands, expected):
        for folder, command in ((f, c) for f in commands for c in commands[f]):
            with self.subTest(command, folder=folder):
                self.assertEqual(self.decision(folder, command), expected)

    def test_asks_before_a_push_to_main(self):
        self.check(ASKS, "ask")

    def test_stays_quiet_for_everything_else(self):
        self.check(STAYS_QUIET, "")


if __name__ == "__main__":
    unittest.main()
