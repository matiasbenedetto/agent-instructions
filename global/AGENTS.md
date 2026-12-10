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

# Decisions

When I must make a decision, ask me a question with options. I pick one
option. Obey these rules:

- Give two or more options.
- Give each option an explanation of what it does and what its result is.
- Put the recommended option first, and mark it "(Recommended)".
- Use the question dialog of your tool if it has one, for example
  `AskUserQuestion`. If not, write the question and a numbered list of options.
- Ask only about a decision that is mine. If the request, the code, or a
  clear default gives the answer, use that answer and tell me.

# Linear issues

When you name a Linear issue in text that you show me, also give its full
URL. Write the identifier and the URL together, for example
`[TEAM-123](https://linear.app/<workspace>/issue/TEAM-123)`. This rule
applies each time that you name the issue, in each reply.

Use only a URL that the Linear tool or the source text gives you. Do not
build or guess the URL. If you cannot get it, tell me that the link is
missing.

# Commit email

Use `matias.benedetto@automattic.com` as the email of each commit that you
push to a PR in an Automattic repo. This applies to a new PR, and to the
fixes that you push to a PR in a review. An Automattic repo is one of these:

- A repo on `github.a8c.com`.
- A repo of the `Automattic` org on `github.com`.
- The wpcom checkout on my wpcom sandbox.

A pre-receive hook on `github.a8c.com` blocks the merge of a PR that has a
commit from my personal email. In all other repos, use the email of the git
config.

My global git config has my personal email. Thus, set the email in each
Automattic repo before your first commit there. A rebase, a merge, and a
cherry-pick also make commits, so set it before them too:

```bash
git config user.email matias.benedetto@automattic.com
```

Before you push, check the author email and the committer email of your new
commits with `git log --format='%h %ae %ce' <start>..HEAD`. For a PR branch
on the remote, `<start>` is `<remote>/<branch>`. For a new PR, it is
`<remote>/<base branch>`. Do not change the commits of other people, or
commits that are already on the remote.

If a PR in an Automattic repo already has a commit from my personal email on
the remote, the hook blocks the merge. Tell me which commits have it. Ask me
before you rewrite them and force-push.

# Topic files

The rules for each topic are in a separate file. Read the file before the
action in its condition, and obey it like this file. Read it again in each new
session. Do not work from memory of an earlier session.

| Condition: before you... | Read |
|---|---|
| Run `gh`, `curl`, or an API call to `github.a8c.com`, or work in a repo with an `origin` on `github.a8c.com` | `/home/matias/agent-instructions/topics/github-enterprise.md` |
| Run `ssh wpcom-sandbox`, or work on wpcom code or "the wpcom checkout" | `/home/matias/agent-instructions/topics/wpcom-sandbox.md` |
| Review a PR, or "do review rounds" | `/home/matias/agent-instructions/skills/pr-review-rounds/SKILL.md` |
| Write or update the review handoff comment of a PR | `/home/matias/dev/a8c/team-skills-big-river-trunk/skills/pr-review-handoff/SKILL.md` |
| Set or explain the risk tier of a PR, or write a `.claude/risk-tiers.yml` policy | `/home/matias/dev/a8c/team-skills-big-river-trunk/skills/pr-risk-tier/SKILL.md` |
| Work in an sbox local repo, or set up sbox | `/home/matias/dev/a8c/team-skills-big-river-trunk/skills/sbox/SKILL.md` |
| Set up, run, or debug an AI Site Builder build on the wpcom sandbox | `/home/matias/dev/a8c/team-skills-big-river-trunk/skills/site-builder-sandbox/SKILL.md` |
| Find or read the logs of an AI Site Builder build | `/home/matias/dev/a8c/team-skills-big-river-trunk/skills/site-builder-logs/SKILL.md` |
| Open a PR, or push a commit to a PR, when the change can change what a user sees; or take a screenshot or record a video as test evidence | `/home/matias/agent-instructions/topics/ui-screenshots.md` |
| Open a PR in a repo of the `WordPress` org or the `Automattic` org | `/home/matias/agent-instructions/topics/pr-reviewers.md` |
| Open a PR in wpcom, or in a repo of the `Automattic` org or the `woocommerce` org | `/home/matias/agent-instructions/topics/ai-review-before-pr.md` |
| Post a review or a review thread reply on a PR in the `Automattic` org | `/home/matias/agent-instructions/topics/pr-reviewers.md` |
| Write, change, or review tests in wpcom, in a repo of the `Automattic` org, or in another Automattic project | `/home/matias/agent-instructions/topics/writing-tests.md` |
| Do any task in a web browser | `/home/matias/agent-instructions/topics/browser-work.md` |
| Create a site on WordPress.com to test or review a change | `/home/matias/agent-instructions/topics/wpcom-site-setup.md` |
| Change a file in `/home/matias/agent-instructions` | `/home/matias/agent-instructions/AGENTS.md` |

Two facts apply at all times:

- The HTTPS API of `github.a8c.com` needs `proxya8c`. git over SSH works with
  no setup.
- The wpcom codebase is only on my wpcom sandbox. There is no local clone.

If you cannot read a topic file, stop and tell me. Do not guess its rules.

The next line is an import for Claude Code only. Only Claude Code has the RTK
hook. If you are a different agent, do not read the file and do not use `rtk`.

@/home/matias/.claude/RTK.md
