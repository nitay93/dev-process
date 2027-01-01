---
name: ship-change
description: Build or change code or an artifact for the owner, from request to release. Use when they ask for a change, report a bug, discuss what to build, or say "ship change".
---

# Ship change

Turn what the owner wants into shipped work, using as little of their attention as you can. You plan and build. Fresh agents review, and you start them without asking.

This covers building and changing artifacts too, with or without GitHub. If there is no pull request, review a saved version and keep the findings in a file.

1. **Plan.** Know the outcome they want. Ask only about choices that are costly to undo or that users will notice, all together, with your recommendation first. Put long questions in the chat, not in a question widget.
2. **Build.** Read [review.md](review.md) and the project's own `.claude/review.md` if it has one, and build to their standard. Work on a branch and open a pull request. Give each unrelated change its own agent and pull request. Make sure each new test can fail: break the code it covers, see the test fail, then restore the code. Run fast tests as you go, and slow ones once, after review. When a test fails, find the cause, fix it and run it again until it passes, without asking the owner. If the cause isn't in the code or the test, stop and tell the owner. Give the same rule to any agent you hand a test to.
3. **Review** in rounds. Skip this only if the change is just wording or a small style tweak.
   - Each round, start two new agents on the same commit of the pull request. Give both the goal, [review.md](review.md) and the project's own `.claude/review.md` if it has one, but not your reasoning or each other's findings. Post what they find on the pull request.
   - Judge each finding yourself, because reviewers can miss context. Fix the real ones, and dismiss the rest with a one-line reason on the pull request.
   - Take a finding to the owner as soon as it has no obvious fix or needs a decision that's theirs.
   - After fixes, start the next round on the new commit. Stop when a round finds nothing real. If the third round still does, stop and take what's left to the owner.
4. **Release** only with the owner's explicit approval. If merging deploys automatically, the merge is the release, so get the approval before you merge. Say what changes, what could go wrong and how to undo it. Then check the live version, and undo it if it's broken. If merging releases nothing, merge it yourself once the review is done and the tests pass.
5. **Report** what needs the owner, then risks, then what's done. Say plainly what failed or wasn't checked.
6. **Learn.** When a problem gets past you, fix it and propose one better test or rule. What is true only for this project goes in its `.claude/review.md` or `CLAUDE.md`, and the rest goes in this skill. The owner approves the exact wording of any change to instructions for agents.
