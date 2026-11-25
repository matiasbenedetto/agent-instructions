# Big River reviewers on a PR

The rules and the scripts are in the `pr-reviewers` skill of the Big River
repo. Read and obey:

`/home/matias/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/SKILL.md`

That checkout stays on `origin/trunk`. See "Skills from other repos" in
`/home/matias/agent-instructions/README.md`. Run the scripts of the skill from
that checkout, with their absolute path.

On `github.a8c.com`, obey
`/home/matias/agent-instructions/topics/github-enterprise.md`. Give the proxy
to the scripts with `PR_REVIEWERS_GHE_PROXY=socks5h://127.0.0.1:8080`.

## After you open a PR

Run the `pr-reviewers` script on the PR. It requests `Automattic/big-river`,
or each team member when GitHub refuses the team. Tell me which reviewers
are on the PR.

```bash
PR_REVIEWERS_GHE_PROXY=socks5h://127.0.0.1:8080 bash \
    /home/matias/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/scripts/pr-reviewers <PR URL>
```

## After you post a review or a review thread reply

A review from my account counts for `Automattic/big-river`, and GitHub then
clears the team request. This also applies to a `COMMENT` review, an
approval, and a reply in a review thread. After you post one of them on a PR
in the `Automattic` org, run the `restore-team` script:

```bash
PR_REVIEWERS_GHE_PROXY=socks5h://127.0.0.1:8080 bash \
    /home/matias/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/scripts/restore-team <PR URL>
```

Run it once after all the posts of a review round. Tell me only when the
script requests the team again or fails.

The script comes from Automattic/team-skills-big-river#15. If the file does
not exist, update the checkout as the README tells. If it still does not
exist, that PR is not merged yet. Then tell me that your review can clear the
team request.

## Rules

- Do not ask me before you run the scripts. This rule is my approval.
- Request reviewers only on a PR that you open. The `restore-team` script is
  the one exception, as the skill tells.
