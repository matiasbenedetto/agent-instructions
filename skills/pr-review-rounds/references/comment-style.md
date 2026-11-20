# Comment style

A person reads each comment. Write only what the reader needs to act on.

These rules apply to the round comments and the replies. The approval body
and the comment that explains a missing approval follow `approval.md`. They
can name the head commit and the evidence. The first rule also applies to
them.

- Start each comment with the line `🤖 <model name> review:`, then an
  empty line. Use the name of your model, for example
  `🤖 Opus 5.5 review:`. This applies to each comment that you post on a
  PR: the review body, each inline comment, each reply, the results
  comment, and the approval body. `post-review.py` writes this line from
  the `model` key of the findings file. Write it yourself in the other
  comments.
- Keep the comment short. Use a list, not a report with sections.
- Do not use headings in a comment.
- After the model line, start the review body of a round with the round
  number in plain text, for example "Round 2: 3 findings, 2 inline."
  `post-review.py` writes this line.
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
  the review rounds here". The approval review, or the comment that explains
  a missing approval, has its own body, as `approval.md` tells.
- Do not write about the screenshots when the PR has no UI change. Do not
  write "No UI change, so no screenshots".
- Do not write about a check that has no result. Write about a problem, a
  fix, or a question.
- Do not repeat the PR description or the diff.
- Put long output, such as a log or a stack trace, in a `<details>` block.

Example of a review body. Findings 1 and 2 are inline comments:

```markdown
🤖 Opus 5.5 review:

Round 2: 3 findings, 2 inline.

3. **Medium**: the PR adds a cache, but the README still says that each
   call reads the file. Update the README.
```

Example of a full comment for a round with no findings:

```markdown
🤖 Opus 5.5 review:

Round 5: no new findings.
```

Add one more line only if a person waits for an answer, for example
"The question to @<login> about the retry limit is still open." Put that line
in the `note` key of the findings file.

Example of a reply in the thread of finding 1:

```markdown
🤖 Opus 5.5 review:

Fixed in abc1234. A new test covers two locales.
```

Example of the results comment of a round. Items from a review body have
the name of the reviewer:

```markdown
🤖 Opus 5.5 review:

Round 2 results:

1. Fixed in abc1234.
3. Not valid: the loader runs only after the deploy of #123.
- mtbatchelder, logging item: deferred to #456, because the fix is in the shared log code.
```
