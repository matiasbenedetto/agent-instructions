# Reviewers for a new PR

After you open a PR in a repo of the `WordPress` org or the `Automattic` org,
request reviewers. This applies on `github.com` and on `github.a8c.com`.

## Steps

1. Open the PR.
2. Request a review from the team `Automattic/big-river`:

   ```bash
   gh pr edit <number> --repo <owner>/<repo> --add-reviewer Automattic/big-river
   ```

   On `github.a8c.com`, obey
   `/home/matias/agent-instructions/topics/github-enterprise.md` for `gh`.
3. Make sure that the request is on the PR:

   ```bash
   gh pr view <number> --repo <owner>/<repo> --json reviewRequests
   ```

4. If step 2 fails, or step 3 does not show the team, request a review from
   each team member. Use the logins for the host of the repo. Put all the
   logins in one command:

   ```bash
   gh pr edit <number> --repo <owner>/<repo> \
       --add-reviewer <login1>,<login2>,<login3>,<login4>,<login5>
   ```

5. Do step 3 again. Tell me which reviewers are on the PR.

The team request fails in a repo of the `WordPress` org, because
`Automattic/big-river` belongs to a different org. In that org, go to step 4
directly.

## Team members

Get the current list from the shepherd MCP tool `team`. Use its `logins` for
the host of the repo. Do not add `me` (`matias`), because GitHub does not
let the author review the PR.

If the `team` tool is not available, use this list (from 2026-11-24):

| Name | `github.com` | `github.a8c.com` |
|---|---|---|
| Matt Batchelder | `borkweb` | `mtbatchelder` |
| Miguel Lezama | `lezama` | `migueluy` |
| Wesley Fantinel | `wesleyfantinel` | `wesleyfantinel` |
| Julien Verneaut | `jverneaut` | `jverneaut` |
| João Heringer | `jcheringer` | `jcheringer` |

## Rules

- If GitHub refuses a login, GitHub adds no reviewer from that command. Run
  the command again without the refused login. Tell me which login failed
  and why.
- Do not ask me before you request the reviewers. This rule is my approval.
- Request reviewers only on a PR that you open. Do not change the reviewers
  of a PR that another person opened.
