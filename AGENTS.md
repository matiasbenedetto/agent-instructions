# Rules for the agent-instructions repo

This file has the rules for work in this repo only. The global instruction
file for all my agents is `global/AGENTS.md`. `~/AGENTS.md` links to it. See
`README.md`.

## Changes

These rules apply when I ask for a change in `/home/matias/agent-instructions`.
Do all the steps below without a question to me. This rule is my approval to
open the PR, to push to it, and to merge it.

Caution: keep the checkout in `/home/matias/agent-instructions` on `main`.
All my agents read `global/AGENTS.md` from it, and the scheduled tasks read
their prompts from it. A branch there changes the rules of all sessions.

1. Fetch `origin`. Make a git worktree in your scratchpad folder, with a new
   branch from `origin/main`. Use the branch name `update/<short-topic>`.
2. Make the change in the worktree. Run `./check.sh` in the worktree. Before
   the commit, only the "uncommitted changes" line can fail. A link to a file
   that the change moves also fails until step 6.
3. Commit the change, push the branch, and open a PR against `main`.
4. Review the PR. Use the `pr-review-rounds` skill:
   `/home/matias/agent-instructions/skills/pr-review-rounds/SKILL.md`.
   - Commit the fixes for the valid findings to the PR branch.
   - Continue the rounds until the stop conditions of the skill are true.
   - I am the author, so do not approve the PR. Merge it instead.
5. Merge the PR with a merge commit: `gh pr merge <number> --merge
   --delete-branch`.
6. Check `main` again:
   - Run `git pull --ff-only` in `/home/matias/agent-instructions`. A change
     applies only after this pull.
   - If the change moves a file that a link in `README.md` points to, make
     the link again right after the pull.
   - Run `./check.sh` there. All the checks must pass.
   - Read the changed files on `main`, and check that they have the change.
   - Remove the worktree.
7. Give me the PR link, the number of review rounds and fixes, and the
   result of `./check.sh`.

Stop and ask me when one of these is true:

- A fix needs a decision from me. The "Decisions" rules of
  `global/AGENTS.md` apply.
- The checkout in `/home/matias/agent-instructions` has changes that are
  not part of my request. Do not commit them, and do not discard them.
- The merge or the pull fails, for example because of a conflict.
