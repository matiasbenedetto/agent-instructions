Delete the unused worktrees from the wpcom sandbox. Then settle the review threads of finished PRs.

Read these topic files before you start:
- `/home/matias/agent-instructions/topics/wpcom-sandbox.md`, before you run `ssh wpcom-sandbox`.
- `/home/matias/agent-instructions/topics/github-enterprise.md`, before you run `gh`.

My GitHub login on `github.a8c.com` is `matiasbenedetto`.

## A. Get the data

1. List the worktrees: `ssh wpcom-sandbox 'cd /home/wpcom/public_html && git worktree list --porcelain'`.
   - Never delete the main worktree `/home/wpcom/public_html`.
   - The worktrees can be in `/home/wpcom/public_html_*` or in `/home/wpcom/public_html/.claude/worktrees/`. Use the list, not a fixed path.
2. For each other worktree, get these facts on the sandbox:
   - The branch.
   - The time of the last use: the newest modification time of a file in the worktree, without `.git` and `node_modules`.
   - The number of uncommitted changes: `git -C <path> status --porcelain | wc -l`.
3. Find the PR of each worktree in `Automattic/wpcom`.
   - A branch `review-<n>` or `review/<n>` is a local copy of PR `<n>`.
   - For other branches, use `gh pr list --head <branch> --state all --json number,state,author`.
   - A worktree with no PR has only the 3-day rule (section B, rule 2).
4. Get the state and the author of each PR: `gh pr view <n> --json state,mergedAt,author,headRefOid`.
   - If `gh` fails, skip section B and delete no worktree. Report the cause, and do not guess a PR state. Then do section C.
5. Call `t3_thread_list` with `allProjects: true`, `includeSubagents: false`, and `settled: false`. Read all pages (`nextCursor`). Use this list in sections B and C.
   - A review thread has a title that starts with "Review ".
   - Find the PR of each review thread. Use the linked PR of the thread. If the thread has no linked PR, use the ref in the title, for example `wpcom#265431` is `Automattic/wpcom#265431`.

## B. Delete the worktrees

Delete a worktree when one of these rules is true:

1. The PR is `MERGED` or `CLOSED`.
2. Nobody used the worktree for more than 3 days (step A.2).
3. The PR is open, the PR author is not `matiasbenedetto`, and nothing waits for me on the PR. Nothing waits for me when all of these conditions are true:
   - The list from step A.5 has one or more review threads of the PR. A worktree of a PR with no review thread has only rules 1 and 2.
   - No review thread of the PR has the status `running`, `starting`, `queued`, `preparing`, `waiting`, or `interrupted`. The "Reviews from sheperd" task pauses a review thread with the status `interrupted`, and resumes it later.
   - No reviewer child of the thread is active. To find the children, call `t3_thread_list` with `allProjects: true`, `includeSubagents: true`, and `statuses` `["preparing", "queued", "starting", "running", "waiting"]`. Read all pages. A reviewer child has a `parentThreadId` and a title that starts with "Claude reviewer " or "Codex reviewer ".
   - The last message of the review thread does not ask me for a decision or an action. Read it with `t3_thread_read`. A message that says the review is done, or that the next step belongs to the author or to another reviewer, does not wait for me.
   - If you are not sure that the last message waits for me, keep the worktree, and report it.

Rule 3 never applies to a PR that I wrote. For my own PRs, only rules 1 and 2 apply.

Do not delete a worktree in these conditions, and report each one:
- The worktree has local commits that are not on GitHub. Find them like this:
  1. Run `git -C /home/wpcom/public_html fetch origin trunk` one time per run.
  2. If `headRefOid` is not in the local repo, run `git -C <path> fetch origin <headRefOid>`.
  3. Run `git -C <path> log --oneline --no-merges HEAD --not <headRefOid> --remotes`. A local merge of `trunk` into the PR branch gives no commits here.
  4. For a branch with no PR, and for a detached worktree, run `git -C <path> log --oneline --no-merges HEAD --not --remotes`.
- A thread with the status `running`, `starting`, `queued` or `preparing` uses the worktree. This applies to all rules.
  - A thread uses the worktree when it is a review thread of the PR of the worktree, or when the thread links to that PR.

To delete a worktree:
1. Before you delete it, write down its uncommitted changes count for the report. The deletion removes these changes.
2. If the count is more than 0, save the changes as a patch on the sandbox. Give the patch path in the report.

   ```bash
   ssh wpcom-sandbox 'mkdir -p ~/worktree-backups && git -C <path> add -A && git -C <path> diff --cached --binary HEAD > ~/worktree-backups/<folder name>-<YYYY-MM-DD>.patch'
   ```

   If the command fails, keep the worktree, and report it.
3. Run `ssh wpcom-sandbox 'cd /home/wpcom/public_html && git worktree remove --force <path>'`.
4. Run `git worktree prune` after the last deletion.
5. Do not delete the local branch. Do not delete or change a branch on GitHub.
6. If a memory entry of the PR exists, write "worktree removed" and the date in it.

## C. Settle the review threads of finished PRs

Do these steps after the worktree cleanup. They change only T3 threads and the memory. Do not write to GitHub.

1. Use the review threads from step A.5 and their PR states. Get the state of a PR that has no worktree with `gh pr view --json state,mergedAt`.
   - If `gh` fails, stop this section. Report the cause, and do not guess a PR state.
2. For each PR with the state `MERGED` or `CLOSED`, do these steps:
   1. If the thread watches the PR, call `unwatch_pull_request` with the `threadId` and the PR URL.
   2. If the thread status is `running`, `starting`, `queued` or `preparing`, do not settle it. Report it.
   3. Settle the thread with `t3_thread_organize` (`action: "settle"`). This also settles its reviewer child threads.
   4. Update the memory entry of the PR, if one exists. Write the state, the date, and "thread settled".
3. Do not change a thread of an open PR. Do not rename it, settle it, unwatch it, or send a message to it.
   - The "Reviews from sheperd" task starts the new review rounds for open PRs.
   - That task finds threads by the title prefix `Review <ref>:`.
   - That task finds new PR activity by the `updatedAt` time of the thread, and each change to a thread changes that time.
4. Never send a message to a review thread, start a review round, approve a PR, or post on GitHub.

## Report

End the run with a short list:
- The worktrees that you deleted, with the rule (1, 2 or 3) the count of uncommitted changes that the deletion removed, and the patch path.
- The worktrees that you kept because of local commits, a running thread, or a last message that you were not sure about.
- The review threads that you settled, with the PR state of each.
- The threads that you did not settle because they run.
- The review threads of open PRs that wait for me. Use the last messages from section B, and read the last message of the other review threads. Give the thread link and the decision that waits for me.
