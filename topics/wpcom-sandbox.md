# wpcom codebase (sandbox only)

The wpcom codebase is only on my wpcom sandbox. There is no local clone, and
you cannot make one. When a skill or a document says "the wpcom checkout",
it means the code on the sandbox.

- Connect with `ssh wpcom-sandbox`. The host entry is in `~/.ssh/config`.
- The checkout root is `/home/wpcom/public_html`, a git repo on `trunk`.
  The SSH user is `wpdev`, and `$HOME` is `/home/wpcom`. The path
  `/home/wpdev/public_html` links to the same folder.
- The connection needs `proxya8c`. Check port 8080 first, as in
  `/home/matias/agent-instructions/topics/github-enterprise.md`.
- The key is on a YubiKey. If `ssh` stops with no output, ask me to touch the
  YubiKey or to open the connection in a terminal. `ControlPersist yes` keeps
  the connection open after that, with no time limit.
- `~/.ssh/ssh-master-guard` lets only one process open the connection, so
  parallel agents ask for one touch. After a failed touch, `ssh` fails at
  once for 5 minutes with "ssh-master-guard: ... failed". Do not retry in a
  loop. Ask me to touch the YubiKey, then run
  `rm ~/.ssh/master-guard/*.failed`. The sandbox has the same guard for
  `git@github.a8c.com`.
- Run reads, `grep`, `git log`, and tests on the sandbox through `ssh`.
  Do not copy the codebase to this computer.
- The repo skills (`wpcom-mcp-ability`, `ability-descriptions`,
  `writing-tests`, `run-tests`) are in
  `/home/wpcom/public_html/.agents/skills/`. Read them there with `ssh`.

## Repo instruction files

Your agent does not load the instruction files of the repo, because the code
is not on this computer. The repo has many of them, for example
`wp-content/mu-plugins/wpcom-mcp/AGENTS.md` and
`bin/tests/isolated/suites/wpcom-mcp-core/AGENTS.md`.

Before you review or edit code, read these files in full with `ssh`:

1. The root `AGENTS.md`.
2. Each `AGENTS.md` and `CLAUDE.md` in a parent folder of a changed file.

This script prints the files for the diff of a branch. Set `<dir>` to the
checkout or the worktree on the sandbox, and `<base>` to the base branch.

```bash
/home/matias/agent-instructions/skills/pr-review-rounds/scripts/repo-instructions.sh \
    <dir> <base> wpcom-sandbox
```

Without the script, this command lists the same files:

```bash
ssh wpcom-sandbox 'cd <dir> && git diff --name-only origin/<base>...HEAD |
  while read -r f; do d=$(dirname "$f");
    while [ "$d" != "." ]; do
      for n in AGENTS.md CLAUDE.md; do [ -f "$d/$n" ] && echo "$d/$n"; done
      d=$(dirname "$d")
    done
  done | sort -u'
```

Read the files again when a new commit adds a changed file in a new folder.
- When the sandbox is not available, use CI as the test runner, and tell me
  which build and which commit it ran.
