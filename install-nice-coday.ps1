# Install or update the nice-coday plugin for Claude Code (Windows PowerShell).
# Usage, from the participant-kit folder:  powershell -ExecutionPolicy Bypass -File .\install-nice-coday.ps1
$kit = $PSScriptRoot
function Show-Manual {
  Write-Host "Install it from inside Claude Code instead. Start Claude Code and type these two lines:"
  Write-Host "  /plugin marketplace add $kit"
  Write-Host "  /plugin install nice-coday@nice-coday"
  exit 1
}
if (-not ((Test-Path (Join-Path $kit '.claude-plugin\marketplace.json')) -and (Test-Path (Join-Path $kit 'nice-coday\.claude-plugin\plugin.json')))) { Write-Error "Run this script from the participant kit folder."; exit 1 }
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { Write-Error "Claude Code (claude) was not found. Install it first (set-up guide, section 2)."; exit 1 }
claude plugin --help *> $null
if ($LASTEXITCODE -ne 0) { Write-Host "This Claude Code version has no 'claude plugin' command."; Show-Manual }

# Remove the standalone skill that older kits installed, so it does not appear twice.
$configDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE '.claude' }
$old = Join-Path $configDir 'skills\coday-ask-organizers'
if (Test-Path (Join-Path $old 'SKILL.md')) { Remove-Item -Recurse -Force $old; Write-Host "Removed the old standalone coday-ask-organizers skill." }

claude plugin marketplace add "$kit"
if ($LASTEXITCODE -ne 0) { Show-Manual }
claude plugin marketplace update nice-coday *> $null
$installed = (claude plugin list 2>$null | Select-String 'nice-coday@nice-coday')
if ($installed) { claude plugin update nice-coday@nice-coday } else { claude plugin install nice-coday@nice-coday --scope user }
if ($LASTEXITCODE -ne 0) { Show-Manual }
if (-not (claude plugin list 2>$null | Select-String 'nice-coday')) { Show-Manual }
Write-Host "nice-coday is installed. Start a new Claude Code session and type /nice-coday: to see its skills."
