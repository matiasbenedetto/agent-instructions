#!/usr/bin/env -S python3 -I
"""Post the findings of one review round as one review.

Usage: post-review.py <PR URL> <findings.json> [--dry-run]

findings.json:
  {"round": 2, "findings": [
     {"n": 1, "severity": "High", "path": "a.php", "line": 48, "body": "..."},
     {"n": 2, "severity": "Low", "path": "a.php", "start_line": 10, "line": 14, "body": "..."},
     {"n": 3, "severity": "Medium", "body": "..."}]}

A finding with "path" and "line" becomes an inline comment when all its lines
are in a hunk of the diff. Otherwise it goes in the review body with its
file:line. With no findings, the script posts the PR comment
"Round N: no new findings." The review uses the event COMMENT.
"""
import json
import os
import re
import subprocess
import sys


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


def diff_lines(files):
    """Map each file to the new-file line numbers in its hunks."""
    out = {}
    for f in files:
        lines = set()
        new = None
        for ln in (f.get("patch") or "").split("\n"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", ln)
            if m:
                new = int(m.group(1))
                continue
            if new is None or ln.startswith("-") or ln.startswith("\\"):
                continue
            lines.add(new)
            new += 1
        out[f["filename"]] = lines
    return out


def text(f):
    return f"{f['n']}. **{f['severity']}**: {f['body'].strip()}"


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    host, owner, name, number = parse_url(args[0])
    with open(args[1]) as fh:
        data = json.load(fh)
    rnd = data["round"]
    findings = sorted(data.get("findings", []), key=lambda f: f["n"])
    repo = f"repos/{owner}/{name}"

    if not findings:
        body = f"Round {rnd}: no new findings."
        if dry:
            print(f"PR comment:\n{body}")
            return
        gh(host, ["api", f"{repo}/issues/{number}/comments", "-f", f"body={body}"])
        print(f"Posted: {body}")
        return

    head = json.loads(gh(host, ["api", f"{repo}/pulls/{number}"]))["head"]["sha"]
    files = json.loads(gh(host, ["api", "--paginate", "--slurp",
                                 f"{repo}/pulls/{number}/files"]))
    valid = diff_lines([f for page in files for f in page])

    inline, in_body = [], []
    for f in findings:
        path, line = f.get("path"), f.get("line")
        start = f.get("start_line", line)
        ok = path and line and all(
            n in valid.get(path, set()) for n in range(start, line + 1))
        if ok:
            c = {"path": path, "line": line, "side": "RIGHT", "body": text(f)}
            if start != line:
                c.update(start_line=start, start_side="RIGHT")
            inline.append(c)
        else:
            if path:
                where = f"`{path}:{line}`" if line else f"`{path}`"
                f = dict(f, body=f"{where}: {f['body'].strip()}")
            in_body.append(text(f))

    count = len(findings)
    head_line = (f"Round {rnd}: {count} finding{'s' if count != 1 else ''}"
                 f"{f', {len(inline)} inline' if inline else ''}.")
    review = {
        "commit_id": head,
        "event": "COMMENT",
        "body": "\n\n".join([head_line, *in_body]),
        "comments": inline,
    }
    if dry:
        print(json.dumps(review, indent=2))
        return
    out = json.loads(gh(host, ["api", f"{repo}/pulls/{number}/reviews",
                               "--input", "-"], stdin=json.dumps(review)))
    print(f"Posted review {out['id']}: {head_line} {out.get('html_url', '')}")


if __name__ == "__main__":
    main()
