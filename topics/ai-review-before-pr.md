# AI review before you open a PR

Some repos have an AI code review as a CI check. The bot is `automattor` on
wpcom (TeamCity job "AI Review V2"), and `review-wapuu` on github.com
(`Automattic/ai-review-central`). Both run the `a8c-review` CLI of
`Automattic/ai-review-cli`. Run the same CLI on your branch before you open
the PR, and fix the valid findings first.

Reference: the Field Guide page "AI Review CLI (V2) — Technical Reference",
and `docs/local-review.md` in the CLI repo.

## When the rule applies

Run the review before you open a PR in one of these repos:

- wpcom. It always has the check.
- A repo where the bot posted on a recent PR. Run this test, and use
  `GH_HOST=github.a8c.com` and the proxy of
  `/home/matias/agent-instructions/topics/github-enterprise.md` for a repo on
  `github.a8c.com`:

  ```bash
  gh pr list --repo <owner/repo> --state all --limit 15 --json comments,reviews \
      -q '[.[] | (.comments[].author.login, .reviews[].author.login)]
          | map(select(test("^(automattor|review-wapuu)"))) | unique'
  ```

  A result that is not `[]` means that the repo has the check.

The rule does not apply to a push to a PR that is already open. CI reviews
each new push.

## Where the CLI is

| Repo | CLI | Path to review |
|---|---|---|
| wpcom | `/home/wpcom/ai-review-cli` on the sandbox | the worktree of the branch on the sandbox |
| All other repos | `/home/matias/dev/a8c/ai-review-cli` on this computer | the local checkout |

The sandbox cannot clone the private repo from github.com. The copy on the
sandbox comes from the local checkout through `rsync`.

## Run the review

Caution: each run bills my Claude subscription, about $0.30 for a small
diff. Run the review one time, and one more time after your fixes only.

1. Commit all the changes of the branch. The CLI reviews commits only.
2. Fetch the base branch, so that the base ref is current.
3. Run the CLI from its folder. Use a timeout of 15 minutes.

On this computer:

```bash
cd /home/matias/dev/a8c/ai-review-cli
bin/a8c-review review -q --path=<checkout> --base=origin/<base> --head=HEAD > <scratchpad>/ai-review.json
```

On the sandbox, for wpcom (obey
`/home/matias/agent-instructions/topics/wpcom-sandbox.md`):

```bash
ssh wpcom-sandbox 'cd ~/ai-review-cli && bin/a8c-review review -q \
    --path=<worktree> --base=origin/trunk --head=HEAD' > <scratchpad>/ai-review.json
```

The JSON result goes to stdout, so it comes back to this computer.

4. Read the result in `<scratchpad>` with `jq`:

```bash
jq -r '"\(.outcome) verdict=\(.verdict.decision // "none") cost=\(.usage.cost_usd)"' ai-review.json
jq -r '.findings[] | "\(.severity)\t\(.file):\(.line // "-")\t\(.title)\n\(.description)\n"' ai-review.json
```

The CLI uses the default reviewers on `claude`. CI on github.com uses codex
with `gpt-6.2-sol`, so CI can find other issues.

## Act on the result

- Check each finding against the code. Fix the valid findings, and commit the
  fixes.
- Run the review one more time when you fixed a `critical` or `high` finding.
- Do not change code for a finding that is not valid. Write down why.
- Give me a short report: the outcome, the verdict, the cost, the findings
  that you fixed, and the findings that you did not fix, with the reason.
- Then open the PR.

When the review cannot run, stop and tell me before you open the PR:

- Exit code 3 is a preflight failure, for example an expired `claude` login.
  The output names the failed check.
- Exit code 1 is a failed review, for example a timeout.
- An outcome of `diff_too_large` means that no review ran. Tell me, and open
  the PR when I agree.
- Outcomes `no_diff` and `no_personas` mean that there is nothing to review.
  Open the PR.

## Update the CLI

Update the CLI once each month, or when `bin/a8c-review engines` or a
preflight check fails:

```bash
cd /home/matias/dev/a8c/ai-review-cli && git pull --ff-only && composer install && npm ci
rsync -a --delete --exclude vendor --exclude node_modules \
    /home/matias/dev/a8c/ai-review-cli/ wpcom-sandbox:ai-review-cli/
ssh wpcom-sandbox 'cd ~/ai-review-cli && composer install && npm ci && bin/a8c-review engines'
```

`bin/a8c-review engines` must show `claude ✓ ready`.
