"""Runs the hook on commands in real git repos: python3 tests/test_ask_before_main.py"""
import json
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
        "git add . && git commit -m 'it is done' && git push origin main 2>&1 | tail -5",
        "git checkout main && git merge feature && git push",
        "cd ../on-main && git push",
        "git -C ../on-main push",
        "GIT_TRACE=0 git push origin main",
        "if true; then git push origin main; fi",
        "git push \\\n  origin main",
    ],
    "on-main": [
        "git push",
        "git push > /dev/null 2>&1",
        "git push origin",
        "git -c push.default=current push",
        "git checkout -- notes.txt && git push",
        "git push origin HEAD",
        'git push origin "$(git branch --show-current)"',
    ],
}
STAYS_QUIET = {
    "feature": [
        "git push",
        "git push -u origin feature 2>&1",
        "git push --force-with-lease origin feature",
        "git push origin HEAD",
        'git push -u origin "$(git branch --show-current)"',
        "git push origin main-menu fix/main",
        "git push -n origin main",
        "git commit -m 'never git push origin main' && git push",
        "git pull origin main && git push",
        "git log main",
    ],
    "on-main": [
        "git checkout -b new && git commit -m \"it's new\" && git push -u origin HEAD",
        "git push origin v1:refs/tags/v1",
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

    def decision(self, folder, command):
        call = {"tool_input": {"command": command}, "cwd": str(self.top / folder)}
        done = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(call),
                              capture_output=True, text=True, check=True)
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
