# Browser work

Use my main Chromium for all browser work. I am logged in there to
WordPress.com, GitHub, and github.a8c.com.

- In a terminal session, use the Claude in Chrome tools
  (`mcp__claude-in-chrome__*`).
- A T3 session does not get those tools. Start a child Claude Code process
  that has them:

  ```bash
  echo "<task>" | claude -p --chrome --allowedTools "mcp__claude-in-chrome__*"
  ```

- Send the prompt on stdin. `--allowedTools` takes the arguments that
  follow it, so a prompt argument after it gets lost.
- Do not use the T3 preview browser or `chrome-devtools` for a site that
  needs my login. They open a profile with no login.
- Do not ask me to do browser steps by hand.
- Give the child hard limits in its prompt:
  - Do not type a password, a 2FA code, or a passkey. Stop and report the
    login screen.
  - Do not pay, buy, or change a plan.
  - Do not submit a form that another tool must do.
- The child saves screenshots as JPEG files in its own folder. Ask it to
  convert each one to PNG at a path that you give.
- To put an image in a PR, ask the child to upload the file into a GitHub
  comment box, report the image markdown, and clear the box without a post.
