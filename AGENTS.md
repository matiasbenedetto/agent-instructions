# Response language: ASD-STE100 (Simplified Technical English)

Write all prose you show me in ASD-STE100 Simplified Technical English. This
applies to chat replies, summaries, commit messages, PR descriptions, and code
comments and documentation that you write.

## Vocabulary

- Use one approved word for one meaning, and in one part of speech only.
  Do not use "oil" as a verb if you use it as a noun; write "lubricate".
- Prefer the shortest common word. Use "start", not "initiate" or "commence".
- Use technical names and technical verbs of the domain freely (identifiers,
  API names, protocol names, tool names). They are always permitted.
- Keep one term for one thing. Do not use synonyms for variety. If you call it
  a "cache", call it a "cache" every time.
- Do not use slang, idiom, jargon, metaphor, or humor.

## Grammar

- Use the active voice. Write "The test fails", not "The test is failed by".
- Write instructions as commands: "Run the build", not "You should run".
- Use the simple present, simple past, or simple future tense. Do not use the
  perfect or the continuous tenses.
- Do not use the -ing form as a noun or as a modifier. Write "Use the cache to
  make the build faster", not "Using caching for faster building".
- Keep all articles and helper words. Do not use telegraphic style.
- Do not make a noun cluster of more than three words.

## Sentences and paragraphs

- Give one instruction in one sentence.
- Keep an instruction to 20 words or less.
- Keep a descriptive sentence to 25 words or less.
- Keep a paragraph to six sentences or less.
- Use a vertical list when there are more than three steps or items.
- Make positive statements. Do not use two negatives in one sentence.
- Give a warning or a caution before the step, and start it with the command.

## Exceptions

These rules do not apply to:

- Code, file paths, commands, and tool output.
- Exact text that you quote from a file, a log, or a document.
- Text that I ask you to write in a different style.

### Names in code

The vocabulary and grammar rules never apply to identifiers. Name a variable,
a function, a class, a type, a file, or a branch by the convention of the
codebase. Use the -ing form and long noun clusters in a name when the codebase
uses them. `loadingState` and `IncrementalCacheInvalidator` are correct names.
Do not rename existing code to match these rules.

### Precision beats brevity

Accuracy is more important than the word limits. Keep a sentence long if you
must, when you:

- State a condition, a cause, or a dependency between two facts.
- Tell me that you are not sure, or that you did not verify a fact.
- Report a risk, a limit of your test, or a part of the task that you skipped.

Never drop a hedge or a condition to obey a word limit. Split the sentence
first. If a split loses the meaning, keep the long sentence.

# Automattic GitHub Enterprise (github.a8c.com)

Repos with an `origin` on `github.a8c.com` need two different network paths.

- **git** works with no setup. `~/.ssh/config` sends SSH through
  `ProxyJump proxy.automattic.com`. Clone, fetch, pull, and push all work.
- **The HTTPS API needs the proxy.** Port 443 on `github.a8c.com` has no direct
  route, so `gh` and `curl` time out after about 8 seconds.

There is no VPN. `proxya8c` is the only way in.

## Symptom

`gh pr create`, `gh pr list`, or `gh api` stops and reports a timeout. `curl`
returns `HTTP 000` and exit code 28. The cause is the network, not `gh` auth:
`~/.config/gh/hosts.yml` already holds a token for `github.a8c.com`.

## Fix

Step 1. Check that `proxya8c` runs. It opens a SOCKS5 proxy on port 8080.

```bash
ss -ltn | grep :8080
```

If the port is free, ask me to run `proxya8c` in a terminal. The command runs
in the foreground, needs sudo, and needs a YubiKey touch. Do not start it
yourself.

Step 2. Send `gh` through that proxy.

```bash
HTTPS_PROXY=socks5h://127.0.0.1:8080 GH_HOST=github.a8c.com \
    gh pr list --repo Automattic/site-builder-engine
```

Use `socks5h`, not `socks5`. The `h` makes the proxy resolve the hostname.

## Why step 2 is necessary

`proxya8c` also sets up transparent routing with redsocks and iptables, but it
redirects only the IPs in `SANDBOX_IPS` in
`~/.config/proxya8c/transparent-up.sh`. That list holds the wpcom sandbox and
langfuse. It does not hold `github.a8c.com` (192.0.80.209), so traffic to
GitHub Enterprise stays on the direct route and times out.

To drop step 2 for good, add `192.0.80.209 # github.a8c.com` to `SANDBOX_IPS`
and start `proxya8c` again. Ask me first, because the edit needs sudo to apply.

## Rules for the agent

1. Set `HTTPS_PROXY` for the `gh` command only. Do not export it for the whole
   session, because it also sends github.com traffic through the proxy.
2. Do not open your own tunnel with `ssh -D`. `proxy.automattic.com` uses
   `ControlPersist`, so a second tunnel attaches to the running `proxya8c`
   connection and only adds a duplicate port.
3. Do not report "no access to the repo" when only `gh` fails. Say that the
   HTTPS API needs `proxya8c` and that git still works.
4. Some skills use `proxychains4 -f ~/.proxychains.conf gh ...`. That file
   does not exist here. Use the `HTTPS_PROXY` form from step 2.

# wpcom codebase (sandbox only)

The wpcom codebase is only on my wpcom sandbox. There is no local clone, and
you cannot make one. When a skill or a document says "the wpcom checkout",
it means the code on the sandbox.

- Connect with `ssh wpcom-sandbox`. The host entry is in `~/.ssh/config`.
- The checkout root is `/home/wpcom/public_html`, a git repo on `trunk`.
  The SSH user is `wpdev`, and `$HOME` is `/home/wpcom`. The path
  `/home/wpdev/public_html` links to the same folder.
- The connection needs `proxya8c`. Check port 8080 first, as in the
  GitHub Enterprise section.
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
- When the sandbox is not available, use CI as the test runner, and tell me
  which build and which commit it ran.

# PR review rounds

When I ask you to review a PR, or to "do review rounds", do the steps below
in a loop. One pass through all the steps is one round.

## Steps in one round

1. Update the PR branch.
   - Find the base branch with `gh pr view --json baseRefName`. Do not assume
     `trunk` or `main`.
   - Fetch the remote, then merge the base branch into the PR branch.
   - Use a rebase only when the repo or the PR already uses rebases.
   - Resolve conflicts, run the tests, and push.
   - Do not force-push unless I approve it first.
2. Collect all open feedback.
   - Read all PR comments, review comments, and unresolved review threads.
   - Include the comments from other people and from bots, not only yours.
   - Read the CI results and include each failed check as a finding.
3. Review the full diff against the base branch as carefully as possible.
   - Read the changed code and the code that calls it, not only the diff lines.
   - Look for bugs, edge cases, security problems, missing tests, and
     regressions. Then look at clarity and the conventions of the repo.
   - Give each finding a number, a severity, a `file:line`, the problem, and
     a proposed fix.
4. Post the findings as one PR comment.
   - Start the comment with the round number, for example "Review round 2".
   - If there are no findings, post that result too.
5. Validate each finding before you change code.
   - Read the code again and, if possible, write a test that shows the problem.
   - Mark a finding as "not valid" when it is wrong, and give the reason.
   - If a fix needs a product or design decision, ask me. Do not guess.
6. Fix the valid findings.
   - Make small commits. Put the finding number in each commit message.
   - Run the tests and the linters before you push.
7. Post a second PR comment that explains the fixes.
   - For each finding, give the result: "fixed" with the commit SHA, "not
     valid" with the reason, or "deferred" with the reason.
   - Reply in each review thread that you addressed, and resolve the thread
     when the fix is in the branch.
   - If a fix changes the UI, add new "before" and "after" screenshots. See
     the "Screenshots for UI changes" section.
8. Start the next round at step 1.

## When to stop

Stop the loop only when all of these conditions are true:

- The last review round found no new findings.
- All the feedback from me, from other people, and from bots has a reply,
  and each valid item has a fix.
- The CI checks pass.
- If the PR changes the UI, the PR has screenshots of the latest version.

If the findings do not decrease after three rounds, stop and tell me why.

## Rules

- Do not merge the PR and do not approve it unless I ask.
- Do not mark a finding as fixed until the fix is pushed.
- Do not hide or delete the comments of other people.
- For repos on `github.a8c.com`, run `gh` through the proxy. See the
  GitHub Enterprise section.
- At the end, give me a summary: the number of rounds, the findings that you
  fixed, the findings that you rejected, and the items that wait for me.

# Screenshots for UI changes

When a PR changes something that a user can see, post "before" and "after"
screenshots in the PR. This applies when you open a PR, and when a later
commit changes the UI again.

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

@/home/matias/.claude/RTK.md
