# PR review rounds

When I ask you to review a PR, or to "do review rounds", do the steps below
in a loop. One pass through all the steps is one round.

## Steps in one round

1. Update the PR branch.
   - Find the base branch with `gh pr view --json baseRefName`. Do not assume
     `trunk` or `main`.
   - Fetch the remote, then merge the base branch into the PR branch.
   - Use a rebase only when the repo or the PR already uses rebases.
   - Resolve conflicts, run the tests, and push.
   - Do not force-push unless I approve it first.
2. Collect all open feedback.
   - Read all PR comments, review comments, and unresolved review threads.
   - Include the comments from other people and from bots, not only yours.
   - Read the CI results and include each failed check as a finding.
3. Review the full diff against the base branch as carefully as possible.
   - Read the changed code and the code that calls it, not only the diff lines.
   - Look for bugs, edge cases, security problems, missing tests, and
     regressions. Then look at clarity and the conventions of the repo.
   - Give each finding a number, a severity, a `file:line`, the problem, and
     a proposed fix.
4. Post the findings as one PR comment.
   - Start the comment with the round number, for example "Review round 2".
   - If there are no findings, post that result too.
5. Validate each finding before you change code.
   - Read the code again and, if possible, write a test that shows the problem.
   - Mark a finding as "not valid" when it is wrong, and give the reason.
   - If a fix needs a product or design decision, ask me. Do not guess.
6. Fix the valid findings.
   - Make small commits. Put the finding number in each commit message.
   - Run the tests and the linters before you push.
7. Post a second PR comment that explains the fixes.
   - For each finding, give the result: "fixed" with the commit SHA, "not
     valid" with the reason, or "deferred" with the reason.
   - Reply in each review thread that you addressed, and resolve the thread
     when the fix is in the branch.
   - If a fix changes the UI, add new "before" and "after" screenshots. See
     `/home/matias/agent-instructions/topics/ui-screenshots.md`.
8. Start the next round at step 1.

## When to stop

Stop the loop only when all of these conditions are true:

- The last review round found no new findings.
- All the feedback from me, from other people, and from bots has a reply,
  and each valid item has a fix.
- The CI checks pass.
- If the PR changes the UI, the PR has screenshots of the latest version.

If the findings do not decrease after three rounds, stop and tell me why.

## Rules

- Do not merge the PR and do not approve it unless I ask.
- Do not mark a finding as fixed until the fix is pushed.
- Do not hide or delete the comments of other people.
- For repos on `github.a8c.com`, run `gh` through the proxy. See
  `/home/matias/agent-instructions/topics/github-enterprise.md`.
- At the end, give me a summary: the number of rounds, the findings that you
  fixed, the findings that you rejected, and the items that wait for me.
