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

On a PR in the `Automattic` org, the approval can clear the team request.
After the approval, obey `/home/matias/agent-instructions/topics/pr-reviewers.md`.

If one condition is false, do not approve. Put the condition that stops
the approval in the list of items that wait for me. If I am the author,
do not put that condition in the list.

## Explain a missing approval

When you stop the loop without an approval, use the last round that you
posted on the current head. If it reports no new findings, update the
handoff comment of the PR. This rule also applies when a blocker stops
the loop early. If the last round reports findings, or you posted no
round on the current head, give the reason in the chat summary only.

Use the `pr-review-handoff` skill. If you cannot load skills, read and
obey
`/home/matias/dev/a8c/team-skills-big-river-trunk/skills/pr-review-handoff/SKILL.md`.
The skill finds the handoff, edits it in place, and checks the body with
its `handoff-check.mjs` script before each post. Its `handoff-format.md`
links to `ste100.md` with a relative path. Read it at
`/home/matias/dev/a8c/team-skills-big-river-trunk/references/ste100.md`.

- This rule is my approval to post or edit the handoff. It is not an
  approval to push, resolve threads or merge.
- Do not post a `Not approved:` comment. The handoff replaces it.
- Give the reason for the missing approval in the action line. Put it
  in **Merge blockers** too when it stops the merge. Give each stop condition from `SKILL.md` and each
  approval condition above that the PR still needs to meet. When I am
  the author, write that the PR needs an approval from another reviewer.
- Use the state and the owner terms of the handoff skill. The `ready`
  state of earlier rounds is `ready-to-merge` in the handoff.
- If my account does not have write access to the repo, the skill does
  not post. Give the draft handoff in the chat summary.

## Update the handoff after an approval

When you approve the PR and the PR already has a handoff, update that
handoff with the `pr-review-handoff` skill. Otherwise, the old handoff can
still show a blocker that is gone. When the PR has no handoff, do not post
one.
