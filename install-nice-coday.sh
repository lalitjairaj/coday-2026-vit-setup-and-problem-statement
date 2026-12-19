#!/usr/bin/env bash
# Install or update the nice-coday plugin for Claude Code (macOS and Linux).
# Usage, from the participant-kit folder:  bash install-nice-coday.sh
set -uo pipefail
kit="$(cd "$(dirname "$0")" && pwd)"
manual() {
  echo "Install it from inside Claude Code instead. Start Claude Code and type these two lines:"
  echo "  /plugin marketplace add $kit"
  echo "  /plugin install nice-coday@nice-coday"
  exit 1
}
[ -f "$kit/.claude-plugin/marketplace.json" ] && [ -f "$kit/nice-coday/.claude-plugin/plugin.json" ] || { echo "Run this script from the participant kit folder." >&2; exit 1; }
command -v claude >/dev/null || { echo "Claude Code (claude) was not found. Install it first (set-up guide, section 2)." >&2; exit 1; }
claude plugin --help >/dev/null 2>&1 || { echo "This Claude Code version has no 'claude plugin' command."; manual; }

# Remove the standalone skill that older kits installed, so it does not appear twice.
old="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/coday-ask-organizers"
[ -f "$old/SKILL.md" ] && rm -rf "$old" && echo "Removed the old standalone coday-ask-organizers skill."

claude plugin marketplace add "$kit" || manual
claude plugin marketplace update nice-coday >/dev/null 2>&1 || true
if claude plugin list 2>/dev/null | grep -q 'nice-coday@nice-coday'; then
  claude plugin update nice-coday@nice-coday || manual
else
  claude plugin install nice-coday@nice-coday --scope user || manual
fi
claude plugin list 2>/dev/null | grep -q 'nice-coday' || manual
echo "nice-coday is installed. Start a new Claude Code session and type /nice-coday: to see its skills."
