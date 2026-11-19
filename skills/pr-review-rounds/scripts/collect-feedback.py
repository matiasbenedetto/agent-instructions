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
          id isResolved isOutdated path line
          comments(first: 100) {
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
        print(f"\nT{n}. {t['path']}:{t['line']}"
              f"{' (outdated)' if t['isOutdated'] else ''}, "
              f"thread id {t['id']}, first comment id {first.get('databaseId')}")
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

    print(f"## X: checks on {head[:11]} that did not pass")
    bad = []
    status = gh(host, ["api", f"{repo}/commits/{head}/status"], check=False)
    if status:
        for s in json.loads(status).get("statuses", []):
            if s["state"] != "success":
                bad.append(f"{s['context']}: {s['state']}. "
                           f"{s.get('description') or ''} {s.get('target_url') or ''}")
    runs = gh(host, ["api", f"{repo}/commits/{head}/check-runs"], check=False)
    if runs:
        for c in json.loads(runs).get("check_runs", []):
            if c.get("conclusion") not in ("success", "neutral", "skipped"):
                bad.append(f"{c['name']}: {c.get('conclusion') or c['status']}. "
                           f"{c.get('html_url') or ''}")
    print()
    print("\n".join(f"- {line.strip()}" for line in bad) if bad
          else "All checks pass.")


if __name__ == "__main__":
    main()
