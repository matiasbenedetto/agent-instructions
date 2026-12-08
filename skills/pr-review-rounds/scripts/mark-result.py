#!/usr/bin/env -S python3 -I
"""Write the result of your own finding into the comment of the finding.

Usage:
  mark-result.py <PR URL> <n> --fixed <sha> [--note <text>] [--in <id>] [--dry-run]
  mark-result.py <PR URL> <n> --not-valid <reason> [--in <id>] [--dry-run]

<n> is the number of the finding. The script finds the finding in your own
inline comments and in the bodies of your own reviews. A comment of another
account is never changed. If the script finds no match or more than one
match, it stops. Give --in with the comment ID or the review ID to choose one.

The script keeps the text of the finding. It adds an update line after
the end of the finding, with an empty line before it:
  **Update:** ✅ Fixed in abc1234.           (--fixed)
  **Update:** ✅ Fixed in abc1234. <note>    (--fixed --note <note>)
  **Update:** ❌ Not valid. <reason>          (--not-valid)
The "Update:" label tells the reader that the line came after the review.

A second run replaces the update line, so you can run it again, for
example with a new SHA after a rebase. The script also removes the marks
of the old format: "✅ abc1234 · " or "❌ not valid · " on the first line,
and a result line at the end that starts with ✅ or ❌.

With --fixed, the script stops when <sha> is not in the branch of the PR.
For an inline finding, the script resolves the thread for both results. A
review-body finding has no thread.

The script reads the comment again just before the edit, and checks the
saved text after the edit.
"""
import json
import os
import re
import subprocess
import sys

# The old format put a mark on the first line of the finding. The script
# removes it, so that the first line has only the text of the finding.
MARK = r"(?:[✅❌] [^·\n]*· )?"
RESULT_LINE = re.compile(r"^\s*(?:\*\*Update:\*\* )?[✅❌] ")


def parse_url(url):
    m = re.match(r"https?://([^/]+)/([^/]+)/([^/]+)/pull/(\d+)", url)
    if not m:
        sys.exit(__doc__)
    return m.group(1), m.group(2), m.group(3), int(m.group(4))


def gh(host, args, stdin=None):
    env = dict(os.environ, GH_HOST=host)
    if host == "github.a8c.com":
        # Only this process gets the proxy. See topics/github-enterprise.md.
        env["HTTPS_PROXY"] = "socks5h://127.0.0.1:8080"
    r = subprocess.run(["gh", *args], env=env, input=stdin,
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(args[:3])} failed: {r.stderr.strip()}\n{r.stdout}")
    return r.stdout


def api_list(host, path):
    out = gh(host, ["api", "--paginate", "--slurp", path])
    return [item for page in json.loads(out) for item in page]


def head_re(n):
    # An inline finding starts with "🤖 1. **". A review-body finding
    # starts its line with "1. **". Old comments have the number on a
    # later line, after a first line such as "🤖 <text>:".
    return re.compile(rf"^(?P<lead>(?:🤖 )?{n}\. ){MARK}(?P<rest>\*\*)", re.M)


def edit(body, n, result, indent):
    """Return the new body, or None when the finding is not in it."""
    lines = body.split("\n")
    rx = head_re(n)
    start = next((i for i, ln in enumerate(lines) if rx.match(ln)), None)
    if start is None:
        return None
    lines[start] = rx.sub(lambda m: f"{m['lead']}{m['rest']}", lines[start])
    # The finding ends before the next item of the list, or at the end.
    end = len(lines)
    if indent:
        for i in range(start + 1, len(lines)):
            if re.match(r"\d+\. ", lines[i]):
                end = i
                break
    item = lines[start + 1:end]
    while item and not item[-1].strip():
        item.pop()
    # Remove the update line of an earlier run, and its empty line.
    if item and RESULT_LINE.match(item[-1]):
        item.pop()
        while item and not item[-1].strip():
            item.pop()
    pad = " " * len(f"{n}. ") if indent else ""
    item += ["", pad + result]
    tail = lines[end:]
    return "\n".join(lines[:start + 1] + item + ([""] + tail if tail else []))


def main():
    argv = sys.argv[1:]
    dry = "--dry-run" in argv
    argv = [a for a in argv if a != "--dry-run"]
    opts = {}
    for key in ("--fixed", "--not-valid", "--note", "--in"):
        if key in argv:
            i = argv.index(key)
            if i + 1 >= len(argv):
                sys.exit(__doc__)
            opts[key] = argv[i + 1].strip()
            del argv[i:i + 2]
    if len(argv) != 2 or not argv[1].isdigit():
        sys.exit(__doc__)
    if ("--fixed" in opts) == ("--not-valid" in opts):
        sys.exit("Give one of --fixed <sha> and --not-valid <reason>.")
    if "--not-valid" in opts and "--note" in opts:
        sys.exit("--note is only for --fixed. Put the reason in --not-valid.")
    if not opts.get("--not-valid", "x") or not opts.get("--note", "x"):
        sys.exit("The reason and the note cannot be empty.")
    for key in ("--not-valid", "--note"):
        if "\n" in opts.get(key, ""):
            sys.exit(f"{key} must be one line.")
    host, owner, name, number = parse_url(argv[0])
    n = int(argv[1])
    repo = f"repos/{owner}/{name}"
    me = gh(host, ["api", "user", "--jq", ".login"]).strip()

    if "--fixed" in opts:
        sha = opts["--fixed"].lower()
        if not re.fullmatch(r"[0-9a-f]{7,40}", sha):
            sys.exit("--fixed needs a commit SHA.")
        full = json.loads(gh(host, ["api", f"{repo}/commits/{sha}"]))["sha"]
        head = json.loads(gh(host, ["api", f"{repo}/pulls/{number}"]))["head"]["sha"]
        cmp = json.loads(gh(host, ["api", f"{repo}/compare/{full}...{head}"]))
        if cmp["status"] not in ("ahead", "identical"):
            sys.exit(f"{full[:7]} is not in the branch of the PR. Push the fix "
                     "first, and give the SHA that the branch has.")
        result = f"**Update:** ✅ Fixed in {full[:7]}."
        if opts.get("--note"):
            result += f" {opts['--note']}"
    else:
        result = f"**Update:** ❌ Not valid. {opts['--not-valid']}"

    want = opts.get("--in")
    found = []
    for c in api_list(host, f"{repo}/pulls/{number}/comments"):
        if c["user"]["login"] != me or c.get("in_reply_to_id"):
            continue
        if want and str(c["id"]) != want:
            continue
        if head_re(n).search(c["body"] or ""):
            found.append(("comment", c["id"]))
    for r in api_list(host, f"{repo}/pulls/{number}/reviews"):
        if r["user"]["login"] != me:
            continue
        if want and str(r["id"]) != want:
            continue
        if head_re(n).search(r.get("body") or ""):
            found.append(("review", r["id"]))
    if not found:
        sys.exit(f"Finding {n} is not in an inline comment or a review body "
                 f"of {me}. Reply to the finding as before.")
    if len(found) > 1:
        ids = ", ".join(f"{k} {i}" for k, i in found)
        sys.exit(f"Finding {n} is in more than one place: {ids}. "
                 "Give --in <id> to choose one.")
    kind, cid = found[0]
    if kind == "comment":
        path = f"{repo}/pulls/comments/{cid}"
        method = "PATCH"
    else:
        path = f"{repo}/pulls/{number}/reviews/{cid}"
        method = "PUT"

    # Read again just before the edit, so that the edit keeps a change
    # that another session made after the list above.
    current = json.loads(gh(host, ["api", path]))
    if current["user"]["login"] != me:
        sys.exit(f"The {kind} {cid} is not from {me}. Reply to it as before.")
    new = edit(current["body"], n, result, indent=(kind == "review"))
    if new is None:
        sys.exit(f"Finding {n} is no longer in the {kind} {cid}.")
    if dry:
        print(f"{method} {path}\n{new}")
        return
    if new != current["body"]:
        gh(host, ["api", "-X", method, path, "--input", "-"],
           stdin=json.dumps({"body": new}))
        saved = json.loads(gh(host, ["api", path]))["body"]
        if saved != new:
            sys.exit(f"The {kind} {cid} does not have the expected text after "
                     "the edit. Another session can have changed it. Read it, "
                     "and run the script again.")
    print(f"Marked finding {n} in {kind} {cid}: {result}")

    if kind == "comment":
        q = ("query($owner:String!,$name:String!,$number:Int!,$after:String){"
             "repository(owner:$owner,name:$name){pullRequest(number:$number){"
             "reviewThreads(first:100,after:$after){pageInfo{hasNextPage endCursor}"
             "nodes{id isResolved comments(first:1){nodes{databaseId}}}}}}}")
        after = None
        while True:
            args = ["api", "graphql", "-f", f"query={q}", "-F", f"owner={owner}",
                    "-F", f"name={name}", "-F", f"number={number}"]
            if after:
                args += ["-F", f"after={after}"]
            rt = json.loads(gh(host, args))["data"]["repository"][
                "pullRequest"]["reviewThreads"]
            for t in rt["nodes"]:
                first = t["comments"]["nodes"]
                if first and first[0]["databaseId"] == cid:
                    if not t["isResolved"]:
                        gh(host, ["api", "graphql", "-f",
                                  "query=mutation($id:ID!){resolveReviewThread("
                                  "input:{threadId:$id}){thread{isResolved}}}",
                                  "-F", f"id={t['id']}"])
                        print(f"Resolved thread {t['id']}.")
                    return
            if not rt["pageInfo"]["hasNextPage"]:
                break
            after = rt["pageInfo"]["endCursor"]
        print("The thread was not found. Resolve it by hand.")


if __name__ == "__main__":
    main()
