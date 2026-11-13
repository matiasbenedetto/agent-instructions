# agent-instructions

`AGENTS.md` is the single global instruction file for all my code agents.

## Layout

Each agent reads the file through a symlink chain:

```
~/.claude/CLAUDE.md            ─┐
~/.codex/AGENTS.md             ─┤
~/.gemini/GEMINI.md            ─┤
~/.qwen/QWEN.md                ─┼─> ~/AGENTS.md ─> ~/agent-instructions/AGENTS.md
~/.config/opencode/AGENTS.md   ─┤
~/.config/goose/.goosehints    ─┤
~/.kilocode/rules/claude-global.md ─┘
```

Cursor has no global instruction file. Paste the rules in Cursor Settings > Rules.

## Edit

Edit `AGENTS.md` in this repository, then commit. Every agent sees the change.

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
