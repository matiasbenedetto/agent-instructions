#!/usr/bin/env -S python3 -I
"""Post the findings of one review round as one review.

Usage: post-review.py <PR URL> <findings.json> [--head <sha>] [--dry-run]

findings.json:
  {"round": 2, "model": "Opus 5.5",
   "note": "optional, only for a round with no findings",
   "findings": [
     {"n": 1, "severity": "High", "path": "a.php", "line": 48, "body": "..."},
     {"n": 2, "severity": "Low", "path": "a.php", "start_line": 10, "line": 14,
      "inline": false, "body": "..."},
     {"n": 3, "severity": "Medium", "body": "..."}]}

A finding with "path" and "line" becomes an inline comment when all its lines
are in a hunk of the diff. Otherwise it goes in the review body with its
file:line. "inline": false also puts a finding in the review body. With no findings, the script posts the PR comment
"Round N: no new findings." The review uses the event COMMENT.

With --head, the script stops before it posts when the head commit of the PR
is not <sha>. Give the full 40-character head SHA that the review read.
With findings, the script checks the head before it reads the diff and again
right before the post. With no findings, the comment has no commit SHA, so the
script checks the head before and after the post. If the head changed after
the post, the script exits with an error.

Each comment that the script posts starts with the line
"🤖 <model> review:", where <model> is the "model" key.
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


def check(findings):
    """Stop with a clear message when a finding has bad fields."""
    for f in findings:
        n = f.get("n")
        if not isinstance(n, int) or not f.get("severity") or not f.get("body"):
            sys.exit(f"Each finding needs an integer n, a severity and a body: {f}")
        for key in ("line", "start_line"):
            v = f.get(key)
            if v is not None and (type(v) is not int or v < 1):
                sys.exit(f"Finding {n}: {key} must be a positive integer.")
        if f.get("start_line") is not None:
            if f.get("line") is None:
                sys.exit(f"Finding {n}: start_line needs a line.")
            if f["start_line"] > f["line"]:
                sys.exit(f"Finding {n}: start_line is after line.")
        if f.get("line") is not None and not f.get("path"):
            sys.exit(f"Finding {n}: line needs a path.")


def text(f, indent=False):
    # In the review body, indent the lines after the first, so that a
    # <details> block stays in the list item of the finding. Do not indent
    # an inline comment, because its suggestion block must stay at the top.
    lead = f"{f['n']}. "
    first, *rest = f['body'].strip().split("\n")
    if indent:
        pad = " " * len(lead)
        rest = [pad + r if r.strip() else r for r in rest]
    return "\n".join([f"{lead}**{f['severity']}**: {first}", *rest])


def signed(prefix, body):
    """Start a comment with the model line. See comment-style.md."""
    return f"{prefix}\n\n{body}"


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    want_head = None
    if "--head" in args:
        i = args.index("--head")
        if i + 1 >= len(args):
            sys.exit(__doc__)
        want_head = args[i + 1].lower()
        del args[i:i + 2]
        if not re.fullmatch(r"[0-9a-f]{40}", want_head):
            sys.exit("--head needs the full commit SHA: 40 hex characters.")
    if len(args) != 2:
        sys.exit(__doc__)
    host, owner, name, number = parse_url(args[0])
    with open(args[1]) as fh:
        data = json.load(fh)
    rnd = data.get("round")
    if type(rnd) is not int or rnd < 1:
        sys.exit("The findings file needs \"round\": a positive integer.")
    model = data.get("model")
    if not isinstance(model, str) or not model.strip():
        sys.exit("The findings file needs \"model\": the name of your model, for example \"Opus 5.5\".")
    model = model.strip()
    if len(model.splitlines()) != 1:
        sys.exit("The model name must fit on one line.")
    prefix = f"🤖 {model} review:"
    findings = data.get("findings", [])
    check(findings)
    findings.sort(key=lambda f: f["n"])
    repo = f"repos/{owner}/{name}"

    def live_head():
        return json.loads(gh(host, ["api", f"{repo}/pulls/{number}"]))["head"]["sha"]

    def guard():
        if want_head is None:
            return
        head = live_head()
        if head != want_head:
            sys.exit(f"The head of the PR is {head}, not {want_head}. "
                     "The script posted nothing. Review the new head.")

    if not findings:
        body = f"Round {rnd}: no new findings."
        if data.get("note"):
            # Only when a person waits for an answer. See comment-style.md.
            body += f"\n\n{data['note'].strip()}"
        body = signed(prefix, body)
        guard()
        if dry:
            print(f"PR comment:\n{body}")
            return
        gh(host, ["api", f"{repo}/issues/{number}/comments", "-f", f"body={body}"])
        print(f"Posted: {body}")
        if want_head is not None and live_head() != want_head:
            sys.exit("The head of the PR changed during the post. "
                     "The comment does not apply to the new head. Review the new head.")
        return

    guard()
    head = want_head or live_head()
    files = json.loads(gh(host, ["api", "--paginate", "--slurp",
                                 f"{repo}/pulls/{number}/files"]))
    valid = diff_lines([f for page in files for f in page])

    inline, in_body = [], []
    for f in findings:
        path, line = f.get("path"), f.get("line")
        start = f.get("start_line", line)
        ok = f.get("inline", True) and path and line and all(
            n in valid.get(path, set()) for n in range(start, line + 1))
        if ok:
            c = {"path": path, "line": line, "side": "RIGHT",
                 "body": signed(prefix, text(f))}
            if start != line:
                c.update(start_line=start, start_side="RIGHT")
            inline.append(c)
        else:
            if path:
                where = f"`{path}:{line}`" if line else f"`{path}`"
                f = dict(f, body=f"{where}: {f['body'].strip()}")
            in_body.append(text(f, indent=True))

    count = len(findings)
    head_line = (f"Round {rnd}: {count} finding{'s' if count != 1 else ''}"
                 f"{f', {len(inline)} inline' if inline else ''}.")
    review = {
        "commit_id": head,
        "event": "COMMENT",
        "body": signed(prefix, "\n\n".join([head_line, *in_body])),
        "comments": inline,
    }
    guard()
    if dry:
        print(json.dumps(review, indent=2))
        return
    out = json.loads(gh(host, ["api", f"{repo}/pulls/{number}/reviews",
                               "--input", "-"], stdin=json.dumps(review)))
    print(f"Posted review {out['id']}: {head_line} {out.get('html_url', '')}")


if __name__ == "__main__":
    main()
