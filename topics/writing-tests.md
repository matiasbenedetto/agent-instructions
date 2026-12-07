# Tests in Automattic projects

Obey these rules when you write, change, or review tests in wpcom, in a repo
of the `Automattic` org, or in another Automattic project.

The source is the QualityOps guidance:

- The Field Guide page "A Unified Testing Strategy":
  https://fieldguide.automattic.com/testing-strategy/ . The page needs a
  login. Read it with the context-a8c `fieldguide` provider, `get-page`,
  slug `testing-strategy`.
- The P2 post "How to avoid unit test bloat":
  https://codep2.wordpress.com/2026/11/19/how-to-avoid-unit-test-bloat/

The main rule: a test stays only when it catches a break that no other kept
test catches.

## Use the skills, do not copy them

The test skills change often. Read the current version of the skill at the
start of each task. Do not copy its rules into this repo or into a PR.

| Project | Skill to read and obey |
|---|---|
| wpcom | `/home/wpcom/public_html/.agents/skills/writing-tests/SKILL.md` on the sandbox, and its `references/anti-patterns.md` |
| A repo with its own test skill in `.agents/skills/`, `.claude/skills/`, or `.cursor/rules/` | The repo skill |
| All other Automattic repos | The `writing-tests` skill of the `unit-tests` plugin. See "The unit-tests plugin" below. |

For wpcom, read the skill with `ssh`. Obey
`/home/matias/agent-instructions/topics/wpcom-sandbox.md`. The skill tells
you to use the `run-tests` skill to run the tests.

## Principles

The skills give the full rules. These principles apply in all projects:

1. Write the fewest tests that catch a realistic regression. Zero new tests
   is a valid result. Then give a one-line reason in the PR.
2. For each test, write one sentence that names a realistic code change
   that makes the test fail. No other kept test must catch that change. Do
   not keep a test that has no sentence.
3. Search the existing tests first. Extend an existing test or file before
   you add a new one.
4. Cover the happy path and one to three high-impact flows. Do not add
   edge cases that are not the bug and that no repo rule asks for.
5. Do not use mocks, stubs, or fakes by default. Ask me before you add a
   test double. In a run with no person to ask, do not add it. List the
   test as "Not written (needs a mock)".
6. Use one test with a data provider, not near-identical test methods.
7. Check the setup cost of each test and each provider row. Do not reset
   global state that is expensive to build again, for example the REST
   server, a site, or a plan, in each test. Reset only the state that the
   test needs.
8. Prove that each kept test can fail. Break the line that it protects,
   run the test, and revert the change. If the test still passes, remove
   it or make its assertion stronger.

Example for principle 7: `WidgetLayoutGuardTest` in wpcom set
`$GLOBALS['wp_rest_server'] = null` before each simulated request. Each
request then registered all REST routes again, and the class went from
1.8 s to 8.3 s in CI. The fix, wpcom PR #268181, resets only the
`widgets_retrieved` flag of the widgets and sidebars controllers.

## Before you open a PR or push tests

Do these steps when the branch adds or changes tests.

1. Do the self-check of the skill: section 5 of the wpcom skill, or of the
   `unit-tests` skill.
2. In wpcom, run the static checks on the worktree of the branch:

   ```bash
   ssh wpcom-sandbox 'cd <worktree> && php .agents/skills/writing-tests/scripts/check-tests.php --pretty'
   ```

   - The script compares with `origin/trunk`. If that ref is not
     available, add `--base=<ref>`.
   - Fix each finding, or keep it with the `phpcs:ignore` reason that the
     skill asks for.
   - If the output has `errors`, tell me. Do not skip the check.
3. In another repo, run the test checker of the repo if it has one.
   Otherwise, check each new or changed test against the table in section
   4 of the `unit-tests` skill.
4. Put the report of section 6 of the skill in the "Tests" or "Testing"
   section of the PR description. When the PR adds no tests, give the
   one-line reason.
5. In Claude Code, run the diff audit of the `unit-tests` plugin when the
   plugin is installed: `/unit-tests:audit-tests --diff`. Fix the valid
   findings. When the plugin is not installed, or you are a different
   agent, steps 1 to 3 are the equivalent. Do not install the plugin
   unless I ask.

## Review the tests of a PR

Do this in a review of a PR by another person, and in the review rounds of
`/home/matias/agent-instructions/skills/pr-review-rounds/SKILL.md`.

- Apply sections 1 to 3 of the skill to the new and changed tests. Report
  the findings.
- Do not edit a test that the PR does not change. In the review rounds,
  fix the valid findings in the tests of the PR, as step 6 of
  `pr-review-rounds` tells.
- In wpcom, run `check-tests.php` on the PR branch, as in step 2 above.
  Also read the "Don't flag" lists in
  `wp-content/lib/ai/review-guidelines/test-*.md`.
- Post a test finding only when it has a failure scenario. Examples:
  - A test that passes when the code it protects breaks.
  - A setup cost that makes CI slower, with the cost that you measured or
    estimated.
  - A test double, a skip in a `catch`, or a live HTTP request that hides
    a real failure.
  - A missing test for new behavior that can break.
- A hint-level finding of `check-tests.php` is not a review finding by
  itself. Post it only when you can write a failure scenario for it.

## The unit-tests plugin

The plugin is in
https://github.a8c.com/Automattic/claude-code-plugins/tree/trunk/plugins/unit-tests .
It is a test-quality auditor for Claude Code and Codex. It has:

- `/unit-tests:audit-tests [path | PR | --diff]`: an audit that lists the
  tests to delete, to rewrite, and to add. With a PR or `--diff`, it
  audits only the new and changed tests.
- `/unit-tests:writing-tests`: the `writing-tests` skill for all repos. It
  tells you to use the repo skill first when the repo has one.
- Skills for the wpcom PHPUnit alerts and slow suites. They are for the
  QualityOps team. Do not use them unless I ask.

To install it in Claude Code:

```bash
/plugin marketplace add git@github.a8c.com:Automattic/claude-code-plugins.git
/plugin install unit-tests@automattic-claude-code-plugins
```

When the plugin is not installed, read its `writing-tests` skill through
the API. Obey
`/home/matias/agent-instructions/topics/github-enterprise.md` first.

```bash
HTTPS_PROXY=socks5h://127.0.0.1:8080 GH_HOST=github.a8c.com \
    gh api 'repos/Automattic/claude-code-plugins/contents/plugins/unit-tests/skills/writing-tests/SKILL.md?ref=trunk' \
    --jq .content | base64 -d
```
