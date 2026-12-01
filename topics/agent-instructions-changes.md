# Changes to the agent-instructions repo

These rules apply when I ask for a change in `/home/matias/agent-instructions`.
Do all the steps below without a question to me. This rule is my approval to
open the PR, to push to it, and to merge it.

1. Fetch `origin`, and start a new branch from `origin/main`. Use the name
   `update/<short-topic>`.
2. Make the change. Run `./check.sh`. Before the commit, only the
   "uncommitted changes" line can fail.
3. Commit the change, push the branch, and open a PR against `main`.
4. Review the PR. Use the `pr-review-rounds` skill:
   `/home/matias/agent-instructions/skills/pr-review-rounds/SKILL.md`.
   - Commit the fixes for the valid findings to the PR branch.
   - Continue the rounds until the stop conditions of the skill are true.
   - I am the author, so do not approve the PR. Merge it instead.
5. Merge the PR with a merge commit: `gh pr merge <number> --merge
   --delete-branch`.
6. Check `main` again:
   - Run `git checkout main` and `git pull --ff-only` in
     `/home/matias/agent-instructions`. The scheduled tasks read the files
     from this checkout, so a change applies only after this pull.
   - Run `./check.sh`. All the checks must pass.
   - Read the changed files on `main`, and check that they have the change.
7. Give me the PR link, the number of review rounds and fixes, and the
   result of `./check.sh`.

Stop and ask me when one of these is true:

- A fix needs a decision from me. The "Decisions" rules of `AGENTS.md`
  apply.
- The working tree has changes that are not part of my request. Do not
  commit them, and do not discard them.
- The merge or the pull fails, for example because of a conflict.
