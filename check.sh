#!/usr/bin/env bash
# Check that each agent link points to ~/AGENTS.md, that ~/AGENTS.md points
# to this repo, and that AGENTS.md has no uncommitted change.
# Exit code 0 means that all checks pass.

set -u
repo="$(cd "$(dirname "$0")" && pwd)"
status=0

links=(
	"$HOME/.claude/CLAUDE.md"
	"$HOME/.codex/AGENTS.md"
	"$HOME/.gemini/GEMINI.md"
	"$HOME/.qwen/QWEN.md"
	"$HOME/.config/opencode/AGENTS.md"
	"$HOME/.config/goose/.goosehints"
	"$HOME/.kilocode/rules/claude-global.md"
)

check_link() {
	local path="$1" want="$2"
	if [ -L "$path" ]; then
		local got
		got="$(readlink "$path")"
		if [ "$got" = "$want" ]; then
			echo "ok       $path"
		else
			echo "WRONG    $path -> $got (expected $want)"
			status=1
		fi
	elif [ -e "$path" ]; then
		echo "REPLACED $path is a regular file, not a link"
		status=1
	else
		echo "MISSING  $path"
		status=1
	fi
}

check_link "$HOME/AGENTS.md" "$repo/AGENTS.md"
for l in "${links[@]}"; do
	check_link "$l" "$HOME/AGENTS.md"
done

# Each topic file named in AGENTS.md must exist.
while IFS= read -r topic; do
	if [ -f "$topic" ]; then
		echo "ok       $topic"
	else
		echo "MISSING  $topic (named in AGENTS.md)"
		status=1
	fi
done < <(grep -oE "$repo/(topics/[A-Za-z0-9._-]+|skills/[A-Za-z0-9._-]+/SKILL)\.md" "$repo/AGENTS.md" | sort -u)

# Each scheduled task prompt named in README.md must exist. The T3 Code
# tasks read these files at each run.
while IFS= read -r prompt; do
	if [ -f "$repo/$prompt" ]; then
		echo "ok       $repo/$prompt"
	else
		echo "MISSING  $repo/$prompt (named in README.md)"
		status=1
	fi
done < <(grep -oE "scheduled-tasks/[A-Za-z0-9._-]+\.md" "$repo/README.md" | sort -u)

# Each skill in this repo must have a link in each skill folder of an agent.
for skill in "$repo"/skills/*/; do
	# With no skill, the glob stays as the text "skills/*/".
	[ -d "$skill" ] || continue
	skill="${skill%/}"
	for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
		check_link "$dir/$(basename "$skill")" "$skill"
	done
done

# Each skill from another repo must have its SKILL.md, a row in AGENTS.md,
# and a link in each skill folder of an agent. See "Skills from other repos"
# in README.md.
external_skills=(
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-review-handoff"
)
for skill in "${external_skills[@]}"; do
	if [ -f "$skill/SKILL.md" ]; then
		echo "ok       $skill/SKILL.md"
	else
		echo "MISSING  $skill/SKILL.md (a skill from another repo)"
		status=1
	fi
	if ! grep -qF "\`$skill/SKILL.md\`" "$repo/AGENTS.md"; then
		echo "MISSING  $skill/SKILL.md is not in the AGENTS.md table"
		status=1
	fi
	for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
		check_link "$dir/$(basename "$skill")" "$skill"
	done
done

# Files from another repo that a topic uses directly, with no link.
external_files=(
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/SKILL.md"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/scripts/pr-reviewers"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/scripts/restore-team"
)
for file in "${external_files[@]}"; do
	if [ -f "$file" ]; then
		echo "ok       $file"
	else
		echo "MISSING  $file (a file from another repo)"
		status=1
	fi
done

if ! git -C "$repo" diff --quiet; then
	echo "CHANGED  the repo has uncommitted changes:"
	git -C "$repo" diff --stat
	status=1
fi

exit "$status"
