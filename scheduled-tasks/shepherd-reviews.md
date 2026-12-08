Make sure that the shepherd MCP runs. It uses http://127.0.0.1:5050/mcp.

1. Check if the server answers: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:5050/mcp`. Any HTTP status means that it runs.
2. If it does not answer, start it in the background (Bash with run_in_background: true): `cd /home/matias/dev/a8c/shepherd && bun run start`. Do not run this command in the foreground, because it does not stop.
3. Check the port again, up to 30 seconds.
4. If the shepherd tools are not available in this session, report the problem and end the run. Start no thread and send no message.

Check the PRs that request a review from me or from the `Automattic/big-river` team (section A). Start a new T3 thread for each of these PRs, and start new review rounds in the threads that exist. Try to start each review in the right T3 project if I have a project set up for it, otherwise run it as 'No Project'. Also send a message to the open threads that stopped while their PR still needs an action (section S).

This task runs every 10 minutes, so most runs must start nothing and send nothing.

## A. Get the data

1. Call the shepherd `review_queue` tool with `reasons` set to ["requested", "team"]. "requested" is a PR that requests my review directly. "team" is a PR that requests the review of a review team that I am a member of (`Automattic/big-river`). Ignore all other PRs.
2. Call the shepherd `team` tool. Keep the list of team members and their logins. Keep the `pushPolicy` of each person and of each repo.
3. Do not start a review for a PR that requests the review of a different team member only. Do not start a review for my own PRs.

## L. Limit: max 5 active reviews at the same time

The limit applies to the whole run. Obey it in sections C, D, R, and S.

1. At the start of the run, call t3_thread_list with allProjects: true, includeSubagents: false, and statuses ["preparing", "queued", "starting", "running", "waiting"]. Read all pages (nextCursor).
2. Count the review threads in that list. A review thread has a title that starts with "Review " or a first message with the marker "shepherd-review:".
   - Do not count this thread ("Reviews from sheperd").
   - Do not count a thread when its only pending background task is a pull-request watch monitor ("Watching pull request ..."). If that thread gets a section S message, it uses a free slot (L.4).
   - Also count a review thread with a different status when it has an active reviewer child. To find these children, call t3_thread_list with allProjects: true, includeSubagents: true, and the same statuses. A reviewer child has a parentThreadId and a title that starts with "Claude reviewer " or "Codex reviewer ". Count each parent thread one time only.
   - Never count a reviewer child as a review thread.
3. Free slots = 5 minus that count. If the free slots are 0 or less, start no thread, resume no thread, and send no message in this run. Do only section B and step D.0, because a PR link is not a message. Then go to section E.
4. Each thread that you start (C), resume (R), send a new round to (D), or send a message to (S) uses one free slot. This is also true for a thread that is not a review thread. Stop when no free slot is left.
5. Use the free slots in this order: first section R, then section S, then section D, then section C.
6. Never stop or interrupt a running thread to make a free slot.

## R. Resume paused review threads

1. Call t3_thread_list with allProjects: true, includeSubagents: false, and statuses ["interrupted"]. Keep only review threads (see L.2) that are not settled and not snoozed.
2. Sort them by createdAt, oldest first.
3. For each one, while a free slot is left, send this message with t3_thread_send:

```
Continue the review rounds from the point where you stopped. The run stopped only to keep max 5 reviews active at the same time. Obey the same rules as in your first message, with the same push permission. Fetch the PR branch again before you continue, because the PR can have new commits.

In each review round, use two independent reviewers (Claude and Codex), and reconcile their reviews before you post on the PR. Read and obey /home/matias/agent-instructions/skills/pr-review-rounds/references/dual-review.md. It replaces step 3 of the skill and all earlier reviewer instructions in this thread.
```

4. A thread that you resume in this run gets no section D message in the same run.

## S. Help stalled threads

A thread is stalled when it stopped work, but its PR still needs an action from it. Do this section after section R, and before section D.

1. Find the candidates. Call t3_thread_list with allProjects: true, includeSubagents: false, settled: false, snoozed: false, and statuses ["waiting", "idle", "completed", "failed"]. Read all pages (nextCursor). Keep a thread only if one of these is true:
   - It has a PR in `pullRequests`.
   - It is a review thread (see L.2). Get its PR from the ref in the title (for example "Review engine#193:"), or from the "shepherd-review:" marker.
   Do not keep this thread ("Reviews from sheperd"), and do not keep a thread that you resumed in section R in this run.
2. Get the state of each PR of the thread. Call the shepherd `get_pr` tool with `url` (or with `repo` and `number`). Use its `state` and its `checks` field. `checks` is the rollup state of all the checks: SUCCESS, FAILURE, ERROR, PENDING, EXPECTED, or null. Count ERROR as FAILURE.
   - Keep only the PRs whose `state` is OPEN.
   - If shepherd does not know the PR, run `gh pr view <PR URL> --json state,statusCheckRollup` instead. Obey github-enterprise.md for github.a8c.com.
3. Shepherd does not give the names of the checks, their end times, or the head commit. Get them with gh:
   - For a PR whose `checks` is SUCCESS or FAILURE, run `gh pr checks <PR URL> --json name,bucket,completedAt`. The check that ended last gives the end time.
   - For each thread that is stalled (step 4), run `gh pr view <PR URL> --json headRefOid`. Use the first 7 characters as the head commit.
4. The thread is stalled when one of these cases is true:
   - S1, lost watch result: the status is "waiting", all `pendingBackgroundTasks` are "Watching pull request ..." monitors, `checks` is SUCCESS or FAILURE, and the end time of the checks and `updatedAt` are both more than 30 minutes ago.
   - S2, CI failure with no fix: the status is "idle" or "completed", `checks` is FAILURE, and `updatedAt` is more than 15 minutes ago. For a review thread, S2 applies only when D.3 finds no new activity for its PR. Use the `get_pr` result from step 2. If D.3 finds new activity, section D sends a new round, and that round reads the failed checks as findings.
   - S3, long wait: the status is "waiting", the thread has a pending "command" or "monitor" task that is not a "Watching pull request ..." monitor, and `updatedAt` is more than 2 hours ago.
   - S4, failed run: the status is "failed".
   A thread that is "waiting" only on a PR watch while `checks` is PENDING or EXPECTED is not stalled.
   If more than one case is true, use the first one in this list. If the thread has more than one PR, use the PR that gives the case. Send at most one message to a thread in one run.
5. Read the last 5 messages of each stalled thread with t3_thread_read. Do not send a message if one of these is true:
   - The last assistant message asks me a question or waits for my decision.
   - The thread got a "shepherd-nudge:" message less than 2 hours ago.
   - The case is S2, and the last assistant message already gives the cause of the current failure for the same head commit.
   - The thread got 3 "shepherd-nudge:" messages for the same head commit. Send no message, and report the thread as "needs you".
6. Each message uses one free slot (section L). Give the slots first to S2, then S1, then S4, then S3. List the other stalled threads in the report as "waits for a free slot".
7. Send the message for the case with t3_thread_send. For a thread in the status "waiting", use mode "steer", because mode "auto" can queue the message until the wait ends. If "steer" fails, send again with mode "auto". For the other statuses, use mode "auto". Never use mode "restart", and never stop or interrupt the thread.
8. A thread that gets a section S message in this run gets no section D message in the same run.

In the messages, <head> is the head commit from step 3. Use "-" only when gh fails. Put the first line exactly as shown, because step 5 counts these lines.

S1 message:

```
shepherd-nudge: S1 <PR ref> <head>
The CI checks of <PR URL> finished at <end time> with the result <SUCCESS | FAILURE>, but the thread did not get the result. Stop the wait. Read the checks again with `gh pr checks`, and continue the task from that point.
```

S2 message:

```
shepherd-nudge: S2 <PR ref> <head>
The CI checks of <PR URL> failed: <names of the failed checks>. Read the logs of the failed checks.
- If the failure comes from the change, fix it. Before you push, obey the "Push permission" line of your first message. If your first message has no such line, obey the `pushPolicy` of the PR from the shepherd `get_pr` tool. If you must not push, post the cause and the fix in a PR comment, one time for each head commit.
- If the failure is flaky or not related to the change, rerun the check one time and tell me why.
- If the fix needs a product decision, ask me.
```

S3 message:

```
shepherd-nudge: S3 <PR ref> <head>
The thread waits on "<description of the pending task>" since <updatedAt>. Check if that task still makes progress. If it stopped or it cannot finish, stop the wait, and continue the task from the point where it stopped.
```

S4 message:

```
shepherd-nudge: S4 <PR ref> <head>
The last run failed. Read the last error, fetch the PR branch again, and continue the task from the point where it stopped.
```

## B. Rules to avoid duplicate threads

1. Do the steps below for each PR in the list from section A.1.
   - Skip a PR if its "created" date in the shepherd review queue is more than 10 days before the current date and time. Do not start a thread for it, do not send a message for it, and do not do the duplicate checks for it.
2. Before you start a thread for a PR, check if a thread for it already exists. Do both checks, across all projects:
   - t3_thread_list with allProjects: true, includeSubagents: false, and titleContains: "Review <ref>:" (for example "Review engine#193:"). Include settled, completed, and interrupted threads.
   - t3_thread_search with the PR URL, and again with the marker "shepherd-review: <owner>/<repo>#<number>". Pass the projectId of the PR's repo project too (wpcom: mcp:ef3dc6fc-f4dc-4379-b905-129f1a350ccc; site-builder-engine: 819c85b2-1bff-46b4-8982-5ddbad19dbd2).
   If any thread matches, do not start a new one. Go to section D for that PR. Never start a second thread for the same PR, even if the first thread finished, failed, stopped, or the PR has new commits.

## C. Start a thread

Start a thread only while a free slot is left (section L). If no slot is left, list the PR in the report as "waits for a free slot".

1. Use the title "Review <ref>: <short PR title>", where <ref> is the shepherd ref (for example "engine#193").
2. Create the thread with the Claude provider.
3. Set clientRequestId to "shepherd-review-<owner>-<repo>-<number>", with no date or time in it.
4. Find the push permission for the PR:
   - "commit allowed": the PR author is me, or the author's login on the PR host is in the shepherd `team` list.
   - "comments only": all other authors.
   - An explicit `pushPolicy` from shepherd (on the PR, the person, or the repo) that forbids pushes always gives "comments only".
5. Use the message template below. Put the marker on the first line.
6. Link the PR to the new thread right after you create it. Call the T3 `link_pull_request` tool with the `threadId` of the new thread and the PR URL. The thread then shows the PR number as a link that opens the PR. If the call fails, try it one more time. If it fails again, report the thread as "PR not linked".

```
shepherd-review: <owner>/<repo>#<number>
PR: <PR URL>
Branch: <head branch> -> <base branch>
Author: <author name and login>
Push permission: <commit allowed | comments only>

Do review rounds on this PR. Use the pr-review-rounds skill. If you cannot load skills, read and obey /home/matias/agent-instructions/skills/pr-review-rounds/SKILL.md.
Also read and obey these files first:
- /home/matias/agent-instructions/topics/github-enterprise.md (for a repo on github.a8c.com)
- /home/matias/agent-instructions/topics/wpcom-sandbox.md (for Automattic/wpcom; the wpcom code is only on the sandbox)
- /home/matias/agent-instructions/topics/ui-screenshots.md (for test evidence)

Rules for this PR:
0. If the PR is not linked to this thread, link it with the T3 `link_pull_request` tool (the PR URL above). Do this before the first round.
1. If the push permission is "commit allowed":
   - Commit the fixes for the valid findings to the PR branch and push them. The author is on my team, so you do not need to ask before you push.
   - Make small commits. Put the finding number in each commit message.
   - Do not force-push and do not rewrite the history of the branch. Exception: to update the branch with the base branch, rebase and force-push as step 1 of the skill tells, when all its conditions are true.
   - Fetch the branch again before each push. If the author pushed new commits, merge them first.
2. If the push permission is "comments only":
   - Do not push to the branch. Put each fix in the PR comment as a GitHub suggestion or a patch.
3. Post the findings, the results, and the thread replies as the skill tells. Write them in the comment style of the skill.
4. If a fix can change what a user sees, add "before" and "after" screenshots, or a video. Obey ui-screenshots.md. If you cannot upload an image or a video, give me the file paths in this thread.
5. Do not merge the PR.
6. If a fix needs a product or design decision, stop and ask me in this thread.
7. Continue the rounds until the stop conditions of the skill are true. Then write the summary that the skill tells.
8. In each review round, use two independent reviewers (Claude and Codex), and reconcile their reviews before you post on the PR. Read and obey /home/matias/agent-instructions/skills/pr-review-rounds/references/dual-review.md. It replaces step 3 of the skill.
```

## D. Start a new review round in a thread that exists

0. Make sure that the thread has its PR linked. Do this step for each PR that has a thread from section B, also when no free slot is left. It uses no free slot. Get the linked PRs of the thread from its `pullRequests` field. If the thread has no such field, call `list_thread_pull_requests` with the `threadId`. If the PR URL is not in the linked PRs, call the T3 `link_pull_request` tool with the `threadId` of the thread and the PR URL. Report the threads that you linked.

Do the steps below only for a PR that already has a thread from section B, and only while a free slot is left (section L).

1. Read the thread status with t3_thread_list (already done in B.2). Do nothing if the status is running, starting, queued, preparing, waiting, or interrupted. Section R handles interrupted threads. Also do nothing if the thread has an active reviewer child (see L.2), or if it got a section S message in this run.
2. Do nothing if the thread is snoozed. A settled thread is not a reason to skip: if the PR changed after our last review (D.3), start a new round in the settled thread.
3. Send a message only if the PR has new activity after the `updatedAt` time of the thread. New activity is one of these:
   - `aiReview.headCommitAt` is later than the thread's `updatedAt` (a new commit).
   - `lastActivity.at` is later than the thread's `updatedAt`, and `lastActivity.isMe` is false (a comment or a review from another person or a bot).
   - `aiReview.reviewedAt` is later than the thread's `updatedAt`, and `aiReview.unresolved` is more than 0.
4. If none of these is true, do nothing.
5. If more PRs qualify than there are free slots, give the slots first to the PRs with a new commit, oldest `aiReview.headCommitAt` first. List the others in the report as "waits for a free slot".
6. If one is true, send this message to the thread with t3_thread_send:

```
shepherd-review-round: <owner>/<repo>#<number>
The PR has new activity since your last run: <the reason from D.3, with the time>.
Start a new review round. Use the pr-review-rounds skill, and obey the same rules as in your first message, with the same push permission. Run collect-feedback.py again, because the new activity can be in a review body or in a bot comment.

In this round, use two independent reviewers (Claude and Codex), and reconcile their reviews before you post on the PR. Read and obey /home/matias/agent-instructions/skills/pr-review-rounds/references/dual-review.md. It replaces step 3 of the skill and all earlier reviewer instructions in this thread.
```

Send at most one message to a thread in one run.

## E. Report

End the run with a short list:
- The number of active review threads at the start, and the free slots.
- The paused threads that you resumed.
- The stalled threads that got a message, with the case (S1–S4).
- The stalled threads that need you, with the reason.
- The threads you started, with the push permission of each.
- The threads where you linked the PR, and the threads with "PR not linked".
- The threads where you started a new review round, with the reason.
- The PRs and threads that wait for a free slot.
- The PRs you skipped, with the link to the thread that already exists.
- The PRs you skipped because they are older than 10 days.
