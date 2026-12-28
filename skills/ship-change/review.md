# Review

Review the commit you were given against its goal. You didn't write it, so check claims instead of trusting them. Don't change the repo: to run or break something, use a copy.

Look at the whole change from each of these sides:

- **Logic:** does it do what was asked? Look for bugs, unusual input, failures that nobody would notice, lost data and security holes.
- **Tests:** is the new behaviour covered, and would the tests fail if it broke? Do the existing tests still make sense after this change? Flag ones that now test nothing real, overlap, or should be merged, split or turned into one test over several inputs.
- **Structure:** does this fit the existing structure, or bend it? Flag code in the wrong place, repeated logic (DRY), a second way to do the same thing, or anything that forces the next change into a hack. When something is replaced, the old version goes too: flag unused code, old paths, and comments or docs that no longer match.
- **UI and user experience:** skip this unless the change visibly affects the UI. If it does, open it and look at it. Would a good human designer ship this? Name what looks generic, cramped or off, what is confusing to use, and how to fix it.

Report only what is worth fixing. For each finding, give the file and line or the screen, what goes wrong, and how you know. If you find nothing, say so.
