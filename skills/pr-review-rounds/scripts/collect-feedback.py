#!/usr/bin/env -S python3 -I
"""Print all the feedback on a PR as one list.

Usage: collect-feedback.py <PR URL>

The list has these parts:
  R  review bodies that are not empty (all states, all authors)
  T  unresolved review threads, with all their comments
  C  PR comments (the conversation)
  X  checks on the head commit that did not pass

Each item has the IDs that a reply or a resolve needs. HTML comments and the
"How to reply" blocks of bots are removed. All other text is kept, also the
low-severity lists of bots.
"""
import json
import os
import re
import subprocess
import sys


def parse_url(url):
    m = re.match(r"https?://([^/]+)/([^/]+)/([^/]+)/pull/(\d+)", url)
    if not m:
        sys.exit("usage: collect-feedback.py <PR URL>")
    return m.group(1), m.group(2), m.group(3), int(m.group(4))


def gh(host, args, stdin=None, check=True):
    env = dict(os.environ, GH_HOST=host)
    if host == "github.a8c.com":
        # Only this process gets the proxy. See topics/github-enterprise.md.
        env["HTTPS_PROXY"] = "socks5h://127.0.0.1:8080"
    r = subprocess.run(["gh", *args], env=env, input=stdin,
                       capture_output=True, text=True)
    if r.returncode and check:
        sys.exit(f"gh {' '.join(args[:3])} failed: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else None


def api_list(host, path):
    out = gh(host, ["api", "--paginate", "--slurp", path])
    return [item for page in json.loads(out) for item in page]


def clean(body):
    body = body or ""
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"<details><summary><sub>How to reply.*?</details>", "",
                  body, flags=re.S)
    # The footer line of the automattor bot has only links.
    body = re.sub(r"^<sub>.*Automatic review.*</sub>$", "", body, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", body).strip()


THREADS_QUERY = """
query($owner: String!, $name: String!, $number: Int!, $after: String) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      reviewThreads(first: 50, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id isResolved isOutdated path line originalLine
          comments(first: 100) {
            totalCount
            nodes { databaseId author { login } createdAt body }
          }
        }
      }
    }
  }
}
"""


def threads(host, owner, name, number):
    after = None
    while True:
        args = ["api", "graphql", "-f", f"query={THREADS_QUERY}",
                "-F", f"owner={owner}", "-F", f"name={name}",
                "-F", f"number={number}"]
        if after:
            args += ["-F", f"after={after}"]
        data = json.loads(gh(host, args))
        rt = data["data"]["repository"]["pullRequest"]["reviewThreads"]
        yield from rt["nodes"]
        if not rt["pageInfo"]["hasNextPage"]:
            return
        after = rt["pageInfo"]["endCursor"]


def indent(text, prefix="    "):
    return "\n".join(prefix + line if line else "" for line in text.split("\n"))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    host, owner, name, number = parse_url(sys.argv[1])
    repo = f"repos/{owner}/{name}"

    me = gh(host, ["api", "user", "--jq", ".login"]).strip()
    pr = json.loads(gh(host, ["api", f"{repo}/pulls/{number}"]))
    head = pr["head"]["sha"]

    def who(login):
        return f"{login} (you)" if login == me else login

    print(f"# Feedback for {owner}/{name}#{number}")
    print(f"State: {pr['state']}{' (merged)' if pr.get('merged_at') else ''}. "
          f"Author: {pr['user']['login']}. You: {me}.")
    print(f"Head: {head}. Base: {pr['base']['ref']}.")
    # GitHub computes mergeability after a push. null means "not known yet".
    mergeable = {True: "yes", False: "NO, the PR has a conflict",
                 None: "not known yet, run the script again later"}[pr.get("mergeable")]
    if pr["state"] == "open":
        print(f"Mergeable: {mergeable} (state: {pr.get('mergeable_state', '?')}).")
    base_ref = pr["base"]["ref"]
    if base_ref != pr["base"]["repo"]["default_branch"]:
        # A stacked PR: its base branch is the head branch of another PR.
        # -f with GET makes gh encode the branch name in the query.
        found = gh(host, ["api", "-X", "GET", f"{repo}/pulls",
                          "-f", "state=all", "-f", f"head={owner}:{base_ref}",
                          "-f", "per_page=100"], check=False)
        if found is None:
            print("Base PR: the lookup failed. Find the base PR by hand.")
        else:
            prs = [b for b in json.loads(found)
                   if b["head"]["ref"] == base_ref]
            opened = [b for b in prs if b["state"] == "open"]
            merged = sorted((b for b in prs if b.get("merged_at")),
                            key=lambda b: b["merged_at"], reverse=True)
            closed = [b for b in prs if b not in opened and b not in merged]
            # Show the open PRs. Without one, show the newest merged PR.
            for b in opened or merged[:1] or closed[:1]:
                state = ("merged" if b.get("merged_at")
                         else "open" if b["state"] == "open"
                         else "closed, not merged")
                print(f"Base PR: #{b['number']} ({state}) {b['html_url']} "
                      f"{b['base']['ref']} <- {base_ref}. "
                      f"See \"Stacked PRs\" in SKILL.md.")
            if len(opened) > 1:
                print("More than one open PR uses this base branch as its "
                      "head. Ask the user if the PR is stacked.")
            if not prs:
                print(f"Base PR: none found for the branch {base_ref}.")
    print()

    print("## R: review bodies")
    n = 0
    for r in api_list(host, f"{repo}/pulls/{number}/reviews"):
        body = clean(r.get("body"))
        if not body:
            continue
        n += 1
        print(f"\nR{n}. {who(r['user']['login'])}, {r['state']}, "
              f"{r['submitted_at']}, commit {r['commit_id'][:11]}, "
              f"review id {r['id']}")
        print(indent(body))
    if n == 0:
        print("\nNo review has a body.")
    print()

    print("## T: unresolved review threads")
    n = 0
    resolved = 0
    for t in threads(host, owner, name, number):
        if t["isResolved"]:
            resolved += 1
            continue
        n += 1
        comments = t["comments"]["nodes"]
        first = comments[0] if comments else {}
        # An outdated thread has no line in the current diff.
        line = t["line"] or f"{t['originalLine']} (old line)"
        print(f"\nT{n}. {t['path']}:{line}"
              f"{' (outdated)' if t['isOutdated'] else ''}, "
              f"thread id {t['id']}, first comment id {first.get('databaseId')}")
        total = t["comments"]["totalCount"]
        if total > len(comments):
            print(f"  Only the first {len(comments)} of {total} comments are "
                  f"shown. Read the thread on GitHub.")
        for c in comments:
            login = (c.get("author") or {}).get("login", "?")
            print(f"  - {who(login)}, {c['createdAt']}, id {c['databaseId']}:")
            print(indent(clean(c["body"]), "      "))
    if n == 0:
        print("\nNo unresolved thread.")
    print(f"\n{resolved} resolved threads are not shown.")
    print()

    print("## C: PR comments")
    n = 0
    for c in api_list(host, f"{repo}/issues/{number}/comments"):
        n += 1
        print(f"\nC{n}. {who(c['user']['login'])}, {c['created_at']}, "
              f"id {c['id']}")
        print(indent(clean(c["body"])))
    if n == 0:
        print("\nNo PR comment.")
    print()

    print(f"## X: checks on {head[:11]}")
    # gh() stops the script when a call fails, so a failed call never
    # shows as "All checks pass".
    failed, running, passed = [], [], 0
    for page in json.loads(gh(host, ["api", "--paginate", "--slurp",
                                     f"{repo}/commits/{head}/status?per_page=100"])):
        for s in page.get("statuses", []):
            line = (f"{s['context']}: {s['state']}. {s.get('description') or ''} "
                    f"{s.get('target_url') or ''}").strip()
            if s["state"] == "success":
                passed += 1
            elif s["state"] == "pending":
                running.append(line)
            else:
                failed.append(line)
    for page in json.loads(gh(host, ["api", "--paginate", "--slurp",
                                     f"{repo}/commits/{head}/check-runs?per_page=100"])):
        for c in page.get("check_runs", []):
            line = (f"{c['name']}: {c.get('conclusion') or c['status']}. "
                    f"{c.get('html_url') or ''}").strip()
            if c["status"] != "completed":
                running.append(line)
            elif c.get("conclusion") in ("success", "neutral", "skipped"):
                passed += 1
            else:
                failed.append(line)
    print()
    if not (failed or running or passed):
        print("No checks.")
    for line in failed:
        print(f"- FAILED {line}")
    for line in running:
        print(f"- RUNNING {line}")
    if passed and not (failed or running):
        print(f"All {passed} checks pass.")
    elif passed:
        print(f"{passed} other checks pass.")


if __name__ == "__main__":
    main()
