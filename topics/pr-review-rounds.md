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
     Exception: in a PR for the wpcom codebase, do not include a failed
     `wpcut` check.
3. Review the full diff against the base branch as carefully as possible.
   - Read the changed code and the code that calls it, not only the diff lines.
   - Look for bugs, edge cases, security problems, missing tests, and
     regressions. Then look at clarity and the conventions of the repo.
   - Give each finding a number, a severity, a `file:line`, the problem, and
     a proposed fix.
4. Post the findings as one review.
   - Write the review in the style of "Comment style" below.
   - Post each finding that applies to a line in the diff as an inline
     comment on that line. See "Inline comments" below.
   - Put the other findings in the review body: findings about the whole PR,
     and findings about a line that is not in the diff.
   - Start the review body with the round number in plain text, for example
     "Round 2: 3 findings, 2 inline." Do not make it a heading.
   - If there are no findings, post one PR comment with one line, for example
     "Round 3: no new findings."
5. Validate each finding before you change code.
   - Read the code again and, if possible, write a test that shows the problem.
   - Mark a finding as "not valid" when it is wrong, and give the reason.
   - If a fix needs a product or design decision, ask me. Do not guess.
6. Fix the valid findings.
   - Make small commits. Put the finding number in each commit message.
   - Run the tests and the linters before you push.
7. Report the fixes.
   - For an inline finding, reply in its thread with the result. Resolve the
     thread when the fix is in the branch.
   - For the other findings, post one PR comment with the results.
   - Give each result: "fixed" with the commit SHA, "not valid" with the
     reason, or "deferred" with the reason.
   - Keep each result to one line. Add more text only for "not valid" and
     "deferred".
   - Reply in each review thread from other people that you addressed, and
     resolve the thread when the fix is in the branch.
   - If a fix changes the UI, add new "before" and "after" screenshots. See
     `/home/matias/agent-instructions/topics/ui-screenshots.md`.
8. Start the next round at step 1.

## Inline comments

Post all the inline comments of one round in one review, so that GitHub
sends one notification. Use the event `COMMENT`. Do not use
`REQUEST_CHANGES`. Use `APPROVE` only as "Approve the PR" below tells.

```bash
gh api repos/{owner}/{repo}/pulls/<number>/reviews --input review.json
```

`review.json`:

```json
{
  "commit_id": "<head SHA>",
  "event": "COMMENT",
  "body": "Round 2: 3 findings, 2 inline.\n\n3. **Medium** ...",
  "comments": [
    { "path": "src/cache.ts", "line": 48, "side": "RIGHT",
      "body": "1. **High**: the key ignores `locale`, so two locales share one entry. Add `locale` to the key." }
  ]
}
```

- Use the head SHA of the PR for `commit_id`. Get it with
  `gh pr view <number> --json headRefOid`.
- `line` is the line number in the new file. It must be in a hunk of the
  diff, or GitHub rejects the review. Put a finding for a line outside the
  diff in the review body.
- For a finding that covers many lines, add `start_line` and `start_side`.
- Keep the finding number in each inline comment, so that the commit
  messages and the results can refer to it.
- Use a suggestion block for a fix of a few lines.
- To reply in a thread, use
  `gh api repos/{owner}/{repo}/pulls/<number>/comments/<comment id>/replies -f body=...`.
- To resolve a thread, use the GraphQL mutation `resolveReviewThread` with
  the thread ID. Get the thread IDs from `pullRequest.reviewThreads`.

## Comment style

A person reads each comment. Write only what the reader needs to act on.

- Keep the comment short. Use a list, not a report with sections.
- Do not use headings in a comment.
- Do not state what is always true. Each push passes the tests, so do not
  write "All tests pass" or "CI is green".
- Do not write a "Test evidence" section, and do not list the CI checks.
  When all the checks pass, say nothing about CI.
- Write about the tests only when they give new information: a check fails,
  you cannot run a test, or you add a test that shows a finding. Then name
  only that check or that test. In a PR for the wpcom codebase, do not
  write about a failed `wpcut` check.
- Do not write about the base branch when the PR does not need a merge or a
  rebase. Do not write "a rebase is not necessary". Write about it only when
  there is a conflict, or when a change in the base branch breaks the PR.
- Do not write the head SHA, and do not write "No new commits since round 4".
- Do not write a summary of the earlier rounds. The earlier comments already
  show them.
- Do not write about the approval in a round comment, and do not write "I end
  the review rounds here". The approval review has its own body, as "Approve
  the PR" tells.
- Do not write about the screenshots when the PR has no UI change. Do not
  write "No UI change, so no screenshots".
- Do not write about a check that has no result. Write about a problem, a
  fix, or a question.
- Do not repeat the PR description or the diff.
- Put long output, such as a log or a stack trace, in a `<details>` block.

Example of a review body. Findings 1 and 2 are inline comments:

```markdown
Round 2: 3 findings, 2 inline.

3. **Medium**: the PR adds a cache, but the README still says that each
   call reads the file. Update the README.
```

Example of a full comment for a round with no findings:

```markdown
Round 5: no new findings.
```

Add one more line only if a person waits for an answer, for example
"The question to @<login> about the retry limit is still open."

Example of a reply in the thread of finding 1:

```markdown
Fixed in abc1234. A new test covers two locales.
```

## When to stop

Stop the loop only when all of these conditions are true:

- The last review round found no new findings.
- All the feedback from me, from other people, and from bots has a reply,
  and each valid item has a fix.
- The CI checks pass. In a PR for the wpcom codebase, the `wpcut` check
  can fail. All the other checks must pass.
- If the PR changes the UI, the PR has screenshots of the latest version.

If the findings do not decrease after three rounds, stop and tell me why.

## Approve the PR

When the loop stops because all the conditions above are true, approve the
PR if all of these conditions are also true:

- I am not the author of the PR. Compare the `login` from
  `gh pr view <number> --json author` with the `login` from `gh api user`.
- No review thread is unresolved.
- No reviewer has `CHANGES_REQUESTED` as the state of their last review.
  Get the last review of each reviewer with
  `gh pr view <number> --json latestReviews`.
- No finding is "deferred", and no question waits for an answer from me.

To approve, post a review with the event `APPROVE`:

```bash
gh pr review <number> --approve --body-file approval.md
```

In the body, tell in one or two short lines:

1. If the PR is safe to merge now. If it is not, tell what must occur
   before the merge, for example "Merge after the deploy freeze ends".
2. Why it is safe to merge: the main reason, for example the risk is low,
   a test covers the change, or the change is behind a feature flag.

Example of `approval.md`:

```markdown
Safe to merge. The change only touches the admin view, and the new test
covers the empty list. The `wpcut` failure is not related to this PR.
```

Do not repeat the findings of the earlier rounds.

If one condition is false, do not approve. If I am the author, say nothing
about the approval. Otherwise, put the condition that stops the approval in
the list of items that wait for me. See "Rules" below.

## Rules

- Do not merge the PR unless I ask.
- Do not approve the PR unless "Approve the PR" allows it, or I ask.
- Do not mark a finding as fixed until the fix is pushed.
- Do not hide or delete the comments of other people.
- For repos on `github.a8c.com`, run `gh` through the proxy. See
  `/home/matias/agent-instructions/topics/github-enterprise.md`.
- At the end, give me a summary in the chat of two lines or less. Tell
  what you did, for example the number of rounds and fixes, and whether you
  approved the PR.
- After the summary, list each item that waits for me: a decision, or a
  task that I must do. If no item waits for me, write "Nothing waits for you."
