# Approve the PR

When the loop stops because all the stop conditions are true, approve the
PR if all of these conditions are also true:

- I am not the author of the PR. Compare the `login` from
  `gh pr view <number> --json author` with the `login` from `gh api user`.
  `collect-feedback.py` prints both.
- No review thread is unresolved.
- No reviewer has `CHANGES_REQUESTED` as the state of their last review.
  Get the last review of each reviewer with
  `gh pr view <number> --json latestReviews`.
- No finding is "deferred", and no question waits for an answer from me.
- The prompt that started the review does not tell you not to approve.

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
the list of items that wait for me.
