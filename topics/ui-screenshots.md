# Screenshots and videos as evidence

When a PR changes something that a user can see, post "before" and "after"
screenshots in the PR. This applies when you open a PR, and when a later
commit changes the UI again.

The sections from "What counts as a UI change" to "Rules" are for screenshots
in a PR. The section "Videos and terminal recordings" applies to all test
evidence, in a PR or not.

The Big River `visual-evidence` skill has the same rules for the team:
`/home/matias/dev/a8c/team-skills-big-river-trunk/skills/visual-evidence/SKILL.md`.
If this file and the skill do not agree, obey this file. The skill also has
the `terminal-video` script, which records a command and converts it to an
MP4 in one step. The skill writes `<plugin root>` in the script path. These
skills load through links, not through the plugin, so use this path:
`/home/matias/dev/a8c/team-skills-big-river-trunk/skills/visual-evidence/scripts/terminal-video`.

## What counts as a UI change

- Changes to markup, components, templates, CSS, themes, or design tokens.
- Changes to text, labels, icons, images, or layout that a user sees.
- Changes to states that a user sees: empty, load, error, hover, focus,
  disabled, or open.
- Changes to logic that change what the UI shows, even if no UI file changes.

## Steps

1. Take the "before" screenshots from the base branch, not from memory.
   - Use the same page, data, user, viewport, and theme for "before" and
     "after".
2. Take the "after" screenshots from the PR branch.
3. Show each changed state. Include the mobile width when the layout is
   responsive, and the dark mode when the app supports it.
4. Crop each screenshot to the changed area. Add one full-page screenshot
   when the change affects the layout of the page.
5. Post the screenshots in a table with a "Before" column and an "After"
   column. Put a one-line caption on each row.
6. If the change is an animation or an interaction, add a short video or a
   GIF.

## Rules

- When a project skill or a project document tells how to take screenshots
  (for example, `verify-wp-env-change`), use it.
- Remove private data from screenshots: emails, tokens, and real customer data.
- Do not post screenshots that show an old version of the code. Take new
  screenshots after each commit that changes the UI.
- `gh` cannot attach an image to a comment. If you cannot upload the images,
  save them to files and give me the paths. Then I will add them to the PR.
- Do not commit screenshots to the repo unless the repo already does this.
- If you cannot run the app to take a screenshot, tell me. Do not skip this
  step without a report.

## Videos and terminal recordings

Record a video when I ask for one, or when step 6 applies.

### Tools

These tools are installed on this computer (checked on 2026-11-17):

| Tool | Version | Path |
|---|---|---|
| `ffmpeg` | 8.0.1 | `/usr/bin/ffmpeg` |
| `asciinema` | 2.4.0 | `/usr/bin/asciinema` |
| `agg` | 1.5.0 | `/home/matias/.local/bin/agg` |

`python3-venv` is installed too. Check the tools with
`command -v ffmpeg asciinema agg`. If one is missing, tell me. Do not
install system packages yourself.

### Pick the method

- **A web page with no login:** record the T3 preview tab with
  `preview_recording_start` and `preview_recording_stop`. The result is an
  MP4 file.
- **A web page that needs my login:** use the Claude in Chrome child from
  `/home/matias/agent-instructions/topics/browser-work.md`. Ask it for a GIF.
- **A terminal program or an agent session:** record the terminal with
  `asciinema`, then convert the recording to a video:

  ```bash
  TERM=xterm-256color asciinema rec --overwrite --cols 120 --rows 36 \
      --idle-time-limit 2 -c "<command>" session.cast < /dev/null
  agg --font-size 16 session.cast session.gif
  ffmpeg -y -i session.gif -movflags faststart -pix_fmt yuv420p \
      -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" session.mp4
  ```

  `asciinema rec` works in the agent shell, which has no TTY. Set `TERM`,
  or the recording has no colors. Run a long session with
  `run_in_background`.

  `asciinema rec` cannot answer a prompt in the recorded program. An
  interactive Claude Code session shows a folder trust dialog in a folder
  that the CLI does not trust yet, even when T3 sessions use that folder.
  Then the session stops. To answer such a dialog, record with the Python
  `pty` module instead, and write the asciicast v2 format.

### Show how an agent uses a tool

When I ask for a video of the "usage" of an MCP tool or an ability, record
a real Claude Code session that calls it. A debug client, such as MCP
Inspector, is not enough. Ask me first if you think that a debug client is
better.

- Start the session in a folder that Claude Code trusts already, so that no
  trust dialog stops it.
- Give it only the server under test: `--mcp-config <file>` and
  `--strict-mcp-config`.
- Allow only the tools that the task needs, with `--allowedTools`.
- Put the prompt first, before all flags. `--allowedTools` and
  `--mcp-config` take all the arguments that follow them, so a prompt
  argument after them gets lost. You can also end the list with `--`.
- Write the prompt as a user writes it. Do not give the steps.

### Rules for a video

- Tell me each part of the video that is not the real product: a helper
  tool, a client fix, a sandbox step that does the work of a production job,
  or a cut pause.
- A video shows all the output, and tokens are part of it. Use tokens that
  expire soon, or cut them out. Tell me which tokens the video shows.
- Do not change the code under test while you record. Before you record,
  write down the commit. If the branch changes during the recording, record
  again or tell me.
- Give me the path of the video file. `gh` cannot attach a video.
