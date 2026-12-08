# Comment style

A person reads each comment. Write only what the reader needs to act on.
Fewer and shorter comments get more attention. See "Choose the findings
to post" in `SKILL.md` for what to post.

Use the first rule below for every PR comment, except the handoff
comment. Use the other rules for round comments and replies. Use
`approval.md` for the approval body. The `pr-review-handoff` skill sets
the format of the handoff comment, which starts with its hidden marker.

- Start the first line of each comment with `🤖 `. Do not add the name
  of a model, or a word such as "review:". `post-review.py` adds the
  emoji. Write it yourself in the other comments.
- Keep the comment short. Use a list, not a report with sections.
- Do not use headings in a comment.
- Start the review body of a round with the round number in plain
  text, for example "Round 2: 3 findings, 2 inline."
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
  Exception: the comment that step 1 of `SKILL.md` posts after a
  force-push gives the old and the new head SHA, and can name the base
  branch.
- Do not write a summary of the earlier rounds. The earlier comments already
  show them.
- Do not write about the approval in a round comment. Do not write
  "I end the review rounds here".
- Do not write about the screenshots when the PR has no UI change. Do not
  write "No UI change, so no screenshots".
- Do not write about a check that has no result. Write about a problem, a
  fix, or a question.
- Do not repeat the PR description or the diff.
- Put long output, such as a log or a stack trace, in a `<details>` block.
- Write about the code and the change only. Do not name me, a skill, or
  the agent, model, or tool that found a finding. Do not write "both
  reviewers" or "Codex found". The `🤖` emoji is the one permitted sign
  of automation. You can name a person whose item you answer.

## Write each finding for two readers

A person scans the visible text to learn what is wrong and what to do.
A reviewer or an agent who needs the cause opens the `Details` block.

The visible text:

- Write one to three sentences. Use plain words for a reader who knows
  the product but did not read the code.
- First, tell what goes wrong and when, as a user or a maintainer sees
  it. Then tell the fix in one sentence.
- Do not explain the mechanism. Write "Two languages show the same
  cached page", not "the key ignores `locale`".
- Use no more than two code spans. Keep only the names that the reader
  must change or search for.
- Do not repeat the code. Do not add praise, a greeting, or a question
  that only asks for agreement.

The `Details` block:

- Put the cause, the call path, the steps to reproduce, the identifiers,
  and the test commands in it.
- Use this form. Keep the empty line after `<summary>`, or GitHub does
  not render the Markdown in the block:

  ```markdown
  <details>
  <summary>Details</summary>

  The cause and the evidence go here.
  </details>
  ```

- Leave out the block when the visible text tells all that the reader
  needs. Most findings need no block.
- Keep a suggestion block outside the `Details` block, so that the author
  can apply it.

Example of a finding, before:

```markdown
1. **High**: `getCacheKey()` in `src/cache.ts` builds the key from
   `postId` and `version` only. Because `locale` is not part of the key,
   a request for `fr` after a request for `en` returns the `en` entry,
   since `get()` finds a hit. This also affects the REST endpoint, which
   calls the same helper. I traced it through `render()` and `fetchPage()`.
   Add `locale` to the key and add a test with two locales.
```

The same finding, after:

```markdown
1. **High**: after a visitor opens a page in English, a French visitor
   gets the English page from the cache. Add the locale to the cache key.

   <details>
   <summary>Details</summary>

   `getCacheKey()` uses only `postId` and `version`. `render()` and the
   REST endpoint both call it. A test with two locales shows the problem.
   </details>
```

## Examples of full comments

Example of a review body. Findings 1 and 2 are inline comments:

```markdown
🤖 Round 2: 3 findings, 2 inline.

3. **Medium**: the README still tells readers that each call reads the
   file, but the PR adds a cache. Update the README.
```

Example of a full comment for a round with no findings:

```markdown
🤖 Round 5: no new findings.
```

Add one more line only if a person waits for an answer, for example
"The question to @<login> about the retry limit is still open." Put that line
in the `note` key of the findings file.

`mark-result.py` does not change the text of the finding. It adds the
result as an update line after the end of the finding, with an empty line
before it. The "Update:" label tells the reader that the line came after
the review. Do not edit the first line of a finding to add a result.

Example of finding 1 after `mark-result.py --fixed abc1234 --note "A new
test covers two locales."`:

```markdown
🤖 1. **High**: after a visitor opens a page in English, a French visitor
gets the English page from the cache. Add the locale to the cache key.

**Update:** ✅ Fixed in abc1234. A new test covers two locales.
```

Write a note only when the reader needs more than the SHA. Keep it to one
sentence. For "not valid", the reason is in the update line, for example
`**Update:** ❌ Not valid. The loader runs only after the deploy of #123.`

Example of a reply in the thread of finding 1, for a result that the
script does not write:

```markdown
🤖 Deferred to #456, because the fix is in the shared log code.
```

Example of the results comment of a round. It has only the results that
the script cannot write into a finding. Items from a review body have the
name of the reviewer:

```markdown
🤖 Round 2 results:

3. Fixed in part in abc1234: the README is correct. The migration guide is still open, because it needs a product decision.
- mtbatchelder, logging item: deferred to #456, because the fix is in the shared log code.
```
