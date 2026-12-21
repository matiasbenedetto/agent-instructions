#!/usr/bin/env bash
# Check that each agent link points to ~/AGENTS.md, that ~/AGENTS.md points
# to global/AGENTS.md in this repo, and that the repo has no uncommitted change.
# Exit code 0 means that all checks pass.

set -u
repo="$(cd "$(dirname "$0")" && pwd)"
# The links and the table of global/AGENTS.md use the path of the live
# checkout. In a worktree, $repo is a different folder, so compare the links
# with $live, and look for the files of the table in $repo.
live="$HOME/agent-instructions"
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

check_link "$HOME/AGENTS.md" "$live/global/AGENTS.md"
for l in "${links[@]}"; do
	check_link "$l" "$HOME/AGENTS.md"
done

# Each file named in the table of global/AGENTS.md must exist.
while IFS= read -r topic; do
	topic="$repo/${topic#"$live"/}"
	if [ -f "$topic" ]; then
		echo "ok       $topic"
	else
		echo "MISSING  $topic (named in global/AGENTS.md)"
		status=1
	fi
done < <(grep -oE "$live/(topics/[A-Za-z0-9._-]+|skills/[A-Za-z0-9._-]+/SKILL|AGENTS)\.md" "$repo/global/AGENTS.md" | sort -u)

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
		check_link "$dir/$(basename "$skill")" "$live/skills/$(basename "$skill")"
	done
done

# Each skill from another repo must have its SKILL.md, a row in global/AGENTS.md
# or a mention in a topic file, and a link in each skill folder of an agent. See "Skills from other repos"
# in README.md.
external_skills=(
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-review-handoff"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-risk-tier"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/sbox"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/site-builder-logs"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/site-builder-sandbox"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/visual-evidence"
)
for skill in "${external_skills[@]}"; do
	if [ -f "$skill/SKILL.md" ]; then
		echo "ok       $skill/SKILL.md"
	else
		echo "MISSING  $skill/SKILL.md (a skill from another repo)"
		status=1
	fi
	if ! grep -qF "\`$skill/SKILL.md\`" "$repo/global/AGENTS.md" "$repo"/topics/*.md; then
		echo "MISSING  $skill/SKILL.md is not in the global/AGENTS.md table or in a topic file"
		status=1
	fi
	for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
		check_link "$dir/$(basename "$skill")" "$skill"
	done
done

# Commands from the Big River repo that its skills run. Each command must have
# a link in ~/bin, which is on PATH. See "Skills from other repos" in README.md.
for cmd in big-river-config sandbox-api; do
	check_link "$HOME/bin/$cmd" "$HOME/dev/a8c/team-skills-big-river-trunk/bin/$cmd"
done

# Files from another repo that a topic uses directly, with no link.
external_files=(
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/scripts/pr-reviewers"
	"$HOME/dev/a8c/team-skills-big-river-trunk/skills/pr-reviewers/scripts/restore-team"
	"$HOME/dev/a8c/ai-review-cli/bin/a8c-review"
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
