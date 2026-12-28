# Dev process

A Claude Code plugin with one skill, `ship-change`. It runs a code change the same way in every repo: plan, build, fresh review, release, learn.

It also makes Claude Code ask you before it pushes straight to `main` or `master`. Where nobody can answer, as in a scheduled run, the push is refused. It reads each command as written, so it misses pushes inside scripts and aliases. It needs Python 3.9 or later.

## Install

**For your Claude account:** in your claude.ai plugin settings, add this repo as a marketplace, then add **Dev process**.

**On one computer:**

```bash
claude plugin marketplace add nitay93/dev-process
claude plugin install dev-process@shared-dev-process
```

## Make it fit a project

- **How to review it:** every project gets the shared [review.md](skills/ship-change/review.md). To add checks for one project, put them in its `.claude/review.md`. Reviewers get both files, so don't copy the shared one.
- **How to test and release it, and what is risky:** put this in the project's `CLAUDE.md`.

This repo is public, so nothing in it describes a real project.
