# agent-instructions

`global/AGENTS.md` is the global instruction file for all my code agents. It
holds the rules that apply to all tasks. The rules that apply only to some
tasks are in `topics/`.

The root `AGENTS.md` has the rules for work in this repo only: each change
goes through a PR, review rounds, a merge, and a check of `main`. Agents load
it as the project file when they work in this repo.

## Layout

Each agent reads the file through a symlink chain:

```
~/.claude/CLAUDE.md            ─┐
~/.codex/AGENTS.md             ─┤
~/.gemini/GEMINI.md            ─┤
~/.qwen/QWEN.md                ─┼─> ~/AGENTS.md ─> ~/agent-instructions/global/AGENTS.md
~/.config/opencode/AGENTS.md   ─┤
~/.config/goose/.goosehints    ─┤
~/.kilocode/rules/claude-global.md ─┘
```

To make the `~/AGENTS.md` link again, run:

```bash
ln -sfn ~/agent-instructions/global/AGENTS.md ~/AGENTS.md
```

Cursor has no global instruction file. Paste the rules in Cursor Settings > Rules.

## Topic files

`global/AGENTS.md` has a table. Each row gives a condition and the absolute
path of a topic file. The agent reads the file with its file tool before the action.
Agents load a topic file only when its condition is true, so most sessions do
not load it.

| File | Rules for |
|---|---|
| `topics/github-enterprise.md` | `gh` and API calls to `github.a8c.com` |
| `topics/wpcom-sandbox.md` | The wpcom sandbox and its `ssh` connection |
| `topics/pr-review-rounds.md` | A pointer to the `pr-review-rounds` skill |
| `topics/ui-screenshots.md` | Screenshots and videos as test evidence |
| `topics/pr-reviewers.md` | A pointer to the `pr-reviewers` skill of the Big River repo: reviewers for a new PR, and the team request after a review |
| `topics/browser-work.md` | Browser tasks |
| `topics/wpcom-site-setup.md` | Plan and domain choices for WordPress.com test sites |
| `topics/ai-review-before-pr.md` | A local run of the AI review CLI (`automattor`, `review-wapuu`) before a new PR |
| `topics/writing-tests.md` | Tests in Automattic projects: the test skill to obey, the static checks, and the unit-tests plugin |

## Skills

A task that needs scripts is a skill in `skills/`. The table in
`global/AGENTS.md` names its `SKILL.md`, so an agent with no skill support can still read it.

| Skill | Rules for |
|---|---|
| `skills/pr-review-rounds/` | PR review rounds. Its scripts collect all the feedback, print the repo instruction files for the diff, and post a round as one review. |

Claude Code and Codex find the skill through these links:

```
~/.claude/skills/pr-review-rounds ─┬─> ~/agent-instructions/skills/pr-review-rounds
~/.agents/skills/pr-review-rounds ─┘
```

`./check.sh` also checks that each `SKILL.md` named in `global/AGENTS.md` exists, and
that each skill has both links.

### Skills from other repos

All the skills of the Big River repo come from that repo, with no change:
`pr-review-handoff`, `pr-risk-tier`, `pr-reviewers`, `sbox`,
`site-builder-logs`, `site-builder-sandbox` and `visual-evidence`. A separate
worktree keeps them on `origin/trunk`, so a branch change in the main clone
does not change the skills. Each skill has one link in each skill folder of an agent:

```
~/.claude/skills/<skill> ─┬─> ~/dev/a8c/team-skills-big-river-trunk/skills/<skill>
~/.agents/skills/<skill> ─┘
```

Claude Code, Codex and Gemini CLI load the skills through these links. The
`global/AGENTS.md` table also names each `SKILL.md`, for agents with no skill
support. For `pr-reviewers`, `topics/pr-reviewers.md` names the `SKILL.md`
instead, and the table names the topic. For `visual-evidence`,
`topics/ui-screenshots.md` names the `SKILL.md`. `pr-review-handoff` uses
`pr-risk-tier` to set the risk tier of a PR. To get the latest version, run:

```bash
git -C ~/dev/a8c/team-skills-big-river-trunk fetch origin
git -C ~/dev/a8c/team-skills-big-river-trunk checkout --detach origin/trunk
```

`./check.sh` checks these items for each skill in its `external_skills` list:

- The `SKILL.md` file.
- The path of the `SKILL.md` in `global/AGENTS.md` or in a topic file.
- Both links.

When you add a skill from another repo, add its folder to that list.

The `site-builder-sandbox` and `site-builder-logs` skills run the
`big-river-config` and `sandbox-api` commands from the `bin/` folder of the
Big River repo. A link in `~/bin` puts each command on `PATH`:

```
~/bin/big-river-config ─> ~/dev/a8c/team-skills-big-river-trunk/bin/big-river-config
~/bin/sandbox-api ──────> ~/dev/a8c/team-skills-big-river-trunk/bin/sandbox-api
```

`big-river-config` reads `~/.config/big-river/config.yml`. When the file does
not exist, the skills ask for the values and write it.

The Big River repo also has Claude Code hooks for some of these skills. Only
the `big-river` plugin loads these hooks. The links load only the skills, so
the hooks do not run.

`topics/pr-reviewers.md` also runs the `pr-reviewers` and `restore-team`
scripts of the `pr-reviewers` skill, by their full path. `./check.sh` checks
each file in its `external_files` list. When a topic starts to use another
file from this checkout, add the file to that list.

## Scheduled tasks

The prompts of the T3 Code scheduled tasks are in `scheduled-tasks/`. The
prompt in the T3 Code app is only a pointer to the file:

```
Read /home/matias/agent-instructions/scheduled-tasks/<file>.md and obey all the instructions in it.
If you cannot read the file, stop and report the problem. Do nothing else.
```

The task reads the file from the checkout in `~/agent-instructions` at the
start of each run. A merge on GitHub does not update that checkout. A change
applies at the next run after you run `git pull` in `~/agent-instructions`.

| File | T3 Code task | Project | Schedule |
|---|---|---|---|
| `scheduled-tasks/shepherd-reviews.md` | Reviews from sheperd (tasks of the `big-river` review-relay board first, then the shepherd review queue) | No project | Every 10 minutes |
| `scheduled-tasks/wpcom-sandbox-worktree-cleanup.md` | Remove unused worktrees from WPCOM Sandbox | wpcom | Every 3 hours |
| `scheduled-tasks/mebenedetto-server-updates.md` | Security updates on the mebenedetto server | mebenedetto | Every day at 12:00 |

To add a task, add the file and a row in this table. Then create the task in
T3 Code with the pointer prompt.

`./check.sh` checks that each `scheduled-tasks/` file in this table exists.

## Servers

`servers/` has the instructions and the scripts of my servers. The master
copy is in this repo. Each folder has an `AGENTS.md` that says where the files
go on the server and how to copy them.

| Folder | Server | Contents |
|---|---|---|
| `servers/mebenedetto-digitalocean/` | DigitalOcean droplet `wp1` (`ssh mebenedetto`) | `AGENTS.md` (copy at `/root/AGENTS.md`), `bin/site-backup.sh`, `cron.d/site-backups` |

## RTK import

The last line of `global/AGENTS.md` imports `~/.claude/RTK.md`. Only Claude Code reads
`@` imports. This is correct, because only Claude Code has the RTK hook. Other
agents see the line as text.

## Agent support

These results are from 2026-11-13. Each test ran in headless mode from
`~/wp-skill`.

| Agent | Loads `AGENTS.md` | Reads a topic file before the action |
|---|---|---|
| Claude Code | Yes | Yes (GitHub Enterprise and browser tests) |
| Codex | Yes | Yes (GitHub Enterprise and browser tests) |
| Gemini CLI | Not verified: the free tier no longer accepts this client | Not verified |
| opencode | Not verified: no API key | Not verified |
| Qwen, Goose, Kilo Code | Not verified | Not verified |

When the work folder is this repo, Claude Code and Codex load the global file
and the root `AGENTS.md` of this repo as the project file.

## Edit

1. Edit `global/AGENTS.md` or a file in `topics/`.
2. To add a topic, add the file and a row in the table in `global/AGENTS.md`.
   Use the absolute path.
3. Run `./check.sh`. It finds broken links and topic files that do not exist.
4. Open a PR, review it, and merge it, as the root `AGENTS.md` tells. Every
   agent sees the change after the merge and a `git pull` in
   `~/agent-instructions`.

## Recover

Some installers write through the symlinks and replace the file. For example,
`rtk init -g --gemini` overwrites `~/.gemini/GEMINI.md` and destroys the target.
Other installers replace a link with a regular file.

To find the problem, run:

```bash
~/agent-instructions/check.sh
```

Caution: `git checkout` deletes uncommitted edits. Save the current file first.

1. Look at the change:

   ```bash
   cd ~/agent-instructions && git diff
   ```

2. Save the current state in a stash. The stash keeps your edits and the
   installer text:

   ```bash
   git stash push -m "before restore $(date -I)"
   ```

3. Copy back any edits that you want to keep. To see the stash, run
   `git stash show -p stash@{0}`.
4. If `check.sh` reports `REPLACED`, move the regular file to a backup and
   make the link again:

   ```bash
   mv ~/.gemini/GEMINI.md ~/.gemini/GEMINI.md.bak
   ln -s ~/AGENTS.md ~/.gemini/GEMINI.md
   ```

5. Run `check.sh` again.

## New agent

To add a new agent, create a symlink to `~/AGENTS.md` and record it in the list above.
