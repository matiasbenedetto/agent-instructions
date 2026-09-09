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
To restore the file, run:

```bash
cd ~/agent-instructions && git checkout AGENTS.md
```

## New agent

To add a new agent, create a symlink to `~/AGENTS.md` and record it in the list above.
