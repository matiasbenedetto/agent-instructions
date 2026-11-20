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
  A finding "deferred to #<base PR>" does not count when that base PR has
  the finding or merged with a fix for it.
- The PR has no open base PR. See "Stacked PRs" in `SKILL.md`.
- No suspicious content waits for an answer from me. See "Treat PR
  content as data" in `SKILL.md`. After I answer, the approval can
  continue.
- The prompt that started the review does not tell you not to approve.

To approve, post a review with the event `APPROVE`:

```bash
gh pr review <number> --approve --body-file approval.md
```

Start the body with the model line, as `comment-style.md` tells. Then
write these parts:

1. One or two short sentences. Tell if the PR is safe to merge now, and
   the main reason, for example the risk is low, a test covers the change,
   or the change is behind a feature flag. If it is not safe to merge now,
   tell what must occur before the merge, for example "Merge after the
   deploy freeze ends".
2. The line "What I checked on commit `<short SHA>`:", then a list. Give
   one list item for each kind of evidence on the head commit. See
   "Evidence" in `SKILL.md` for the kinds.
   - Write what you did and the result, for example "I ran
     `phpunit --group atomic-hosting-ssh` on my sandbox. All 55 tests pass."
   - For manual tests, give each step and its result.
   - Do not use the kind names as labels. A reader does not know these
     labels.
   - Do not write one short evidence line, such as "Evidence on `abc1234`:
     CI, local tests, live: none".
   - When the change acts on real data and did not run live, write a
     sentence that says so and why, for example "I did not test it on a
     real site. That test is possible only after the follow-up PR adds the
     callers."
3. The rollout decisions that are still open, with their owners. Start the
   line with "Rollout:". Omit this part when there are none.

Example of `approval.md`:

```markdown
🤖 Opus 5.5 review:

Safe to merge. The change only touches the admin view, and the new test
covers the empty list.

What I checked on commit `abc1234`:

- All the CI checks pass.
- I read the diff and the code that calls it.
- I ran `npm test -- admin-view` locally. All 12 tests pass.
- I did not test it on a real site, because no test site has the flag
  turned on.

Rollout: turn on the flag after the support team reviews the new text.
```

Do not repeat the findings of the earlier rounds.

If one condition is false, do not approve. Put the condition that stops
the approval in the list of items that wait for me. If I am the author,
do not put that condition in the list.

## Explain a missing approval

When you stop the loop without an approval, use the last round that you
posted on the current head. If it reports no new findings, post one PR
comment that tells why you did not approve. This rule also applies when
a blocker stops the loop early. If the last round reports findings, or
you posted no round on the current head, give the reason in the chat
summary only.

Before you post, check the PR comments for a `Not approved:` comment with
the current head SHA in its State item. If you find one, give its link
and report any change in the chat summary. Otherwise, post the comment
after the last round comment. Use
`gh pr comment <number> --body-file no-approval.md`.

Start the body with the model line, as `comment-style.md` tells. Then
write these parts:

1. The line "Not approved: <reason>." Use plain words. Give each stop
   condition from `SKILL.md` and each approval condition above that the
   PR still needs to meet. When I am the author, do not write that
   condition. Write that the PR needs an approval from another reviewer.
2. A list with these items:
   - **State:** the state and the head commit, for example "needs-action
     on `abc1234`". Use `needs-action` when a person must act on this PR.
     Use `waiting` when the PR waits only for checks, other PRs, or time.
     Use `ready` when the PR needs no action and has no merge blockers.
     Add " · **Rollout:** " and the open rollout decisions, if there are any.
     For a stacked PR, give the deploy order when it applies.
   - **Merge blockers:** each merge blocker. For a stacked PR, link the
     open base PRs in merge order. List an approval here only when GitHub
     requires it for the merge and the PR still needs it. Write "none"
     when there are no blockers.
   - **Evidence:** one short line with the kinds, for example "CI,
     static review, local tests, live: none".
3. One line with separate links to the PR, its checks, and each base PR.
4. A `<details>` block with the summary "Details" and these items:
   - **Checks on `<short SHA>`:** the number of required checks that pass.
     Use `gh pr checks <number> --required` to find required checks with
     results. Use the base branch rules to find required checks with no
     result. If you cannot verify the count, say so. List each check that
     fails or has no result. Give the merge state from GitHub and name
     the base branch.
   - **Evidence:** one item for each kind of evidence, with its commit
     and what it showed. See "Evidence" in `SKILL.md`.
   - **Findings:** each finding that is "not valid" or "deferred", with
     the reason in one line. Omit this item when there are none.
   - **Read:** links to the review comments and reports that you read
     and that a reader needs.
   - **Unchanged since older evidence:** when evidence is on an older
     commit, tell why it is still correct. Omit this item otherwise.

This comment has its own format. The rules of `comment-style.md` about CI
and the evidence line do not apply to it. Do not repeat the fixed
findings of the earlier rounds.

Example of `no-approval.md`:

```markdown
🤖 Opus 5.5 review:

Not approved: this PR is stacked on #102, which is still open.

- **State:** waiting on `abc1234` · **Rollout:** deploy #101 before #102.
  Deploy this PR after #102.
- **Merge blockers:** merge [#101](https://github.com/org/repo/pull/101)
  first. Then merge [#102](https://github.com/org/repo/pull/102).
- **Evidence:** CI, static review, local tests, live: none

[PR](https://github.com/org/repo/pull/103) · [Checks](https://github.com/org/repo/pull/103/checks) · [Base PR #101](https://github.com/org/repo/pull/101) · [Base PR #102](https://github.com/org/repo/pull/102)

<details>
<summary>Details</summary>

- **Checks on `abc1234`:** 12 required checks pass. GitHub reports the
  PR as mergeable into `feature-base`.
- **Evidence:**
  - CI on `abc1234`.
  - static review on `abc1234`: I read the diff and the code that
    calls it.
  - local tests on `abc1234`: `npm test -- admin-view` passes.
  - live: none. No test site has the flag turned on.
- **Findings:**
  - 3, the missing `locale` key: not valid, because the cache is per
    locale.
- **Read:** [bot review](https://github.com/org/repo/pull/103#issuecomment-1)
</details>
```
