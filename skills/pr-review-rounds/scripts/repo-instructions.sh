#!/usr/bin/env bash
# Print the instruction files of a repo that apply to the diff of a branch.
#
# Usage: repo-instructions.sh <checkout dir> <base branch> [ssh host] [--list]
#
# The files are the root AGENTS.md and CLAUDE.md, and each AGENTS.md and
# CLAUDE.md in a parent folder of a file that the diff
# origin/<base>...HEAD changes. Give an ssh host when the checkout is on
# another computer, for example wpcom-sandbox. With --list, the script prints
# only the paths.

set -euo pipefail

list=0
args=()
for a in "$@"; do
	if [ "$a" = "--list" ]; then list=1; else args+=("$a"); fi
done
if [ "${#args[@]}" -lt 2 ]; then
	sed -n '2,10p' "$0"
	exit 2
fi
dir="${args[0]}" base="${args[1]}" host="${args[2]:-}"

# This part runs in the checkout, on this computer or on the ssh host.
remote='
cd "$1" || exit 1
base="$2" list="$3"
{
	for n in AGENTS.md CLAUDE.md; do
		if [ -f "$n" ]; then echo "$n"; fi
	done
	git diff --name-only "origin/$base...HEAD" | while read -r f; do
		d=$(dirname "$f")
		while [ "$d" != "." ]; do
			for n in AGENTS.md CLAUDE.md; do
				if [ -f "$d/$n" ]; then echo "$d/$n"; fi
			done
			d=$(dirname "$d")
		done
	done
} | sort -u | while read -r p; do
	# Skip a CLAUDE.md that only points to the AGENTS.md in the same folder:
	# a link to it, or a file with only the line "@AGENTS.md".
	sib="$(dirname "$p")/AGENTS.md"
	if [ "$(basename "$p")" = CLAUDE.md ] && [ -f "$sib" ]; then
		if [ "$(readlink -f "$p")" = "$(readlink -f "$sib")" ] ||
			[ "$(tr -d "[:space:]" < "$p")" = "@AGENTS.md" ]; then
			continue
		fi
	fi
	if [ "$list" = 1 ]; then
		echo "$p"
	else
		printf "\n===== %s (%s lines) =====\n" "$p" "$(wc -l < "$p")"
		cat "$p"
	fi
done
'

if [ -n "$host" ]; then
	ssh "$host" bash -s -- "$(printf %q "$dir")" "$(printf %q "$base")" "$list" <<<"$remote"
else
	bash -c "$remote" _ "$dir" "$base" "$list"
fi
