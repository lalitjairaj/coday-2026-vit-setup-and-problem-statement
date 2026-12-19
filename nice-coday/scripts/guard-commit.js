// PreToolUse hook: blocks a `git commit` that would add a .env file or a string that looks like an API key.
// Only commits that Claude runs are checked; the coday-secrets-guard skill covers the rest.
const { execFileSync } = require('child_process');
const fs = require('fs');
let input = '';
process.stdin.on('data', d => (input += d)).on('end', () => {
  let cmd = '', cwd = process.cwd();
  try { const j = JSON.parse(input); cmd = (j.tool_input && j.tool_input.command) || ''; cwd = j.cwd || cwd; } catch { process.exit(0); }
  if (!/\bgit\b[^|;&]*\bcommit\b/.test(cmd)) process.exit(0);
  const git = args => { try { return execFileSync('git', args, { cwd, encoding: 'utf8', maxBuffer: 64 << 20 }); } catch { return ''; } };
  // `git commit -a`, or `git add` in the same command, also commits changes that are not staged yet, so check those too.
  const all = /\s-[a-zA-Z]*a\b|--all\b/.test(cmd) || /\bgit\b[^|;&]*\badd\b/.test(cmd);
  const untracked = all ? git(['ls-files', '--others', '--exclude-standard']).split('\n').filter(Boolean) : [];
  const names = (git(['diff', '--cached', '--name-only']) + (all ? git(['diff', '--name-only']) : '')).split('\n').filter(Boolean).concat(untracked);
  const envFiles = names.filter(n => /(^|\/)\.env(\.|$)/.test(n) && !/\.env\.example$/.test(n));
  let diff = git(['diff', '--cached', '-U0']) + (all ? git(['diff', '-U0']) : '');
  for (const f of untracked) { try { const p = require('path').join(cwd, f); if (fs.statSync(p).size < (1 << 20)) diff += '\n' + fs.readFileSync(p, 'utf8').split('\n').map(l => '+' + l).join('\n'); } catch {} }
  const added = diff.split('\n').filter(l => l.startsWith('+') && !l.startsWith('+++'));
  const patterns = [
    ['NVIDIA key', /nvapi-[A-Za-z0-9_-]{20,}/], ['OpenAI-style key', /\bsk-(proj-|or-v1-)?[A-Za-z0-9_-]{20,}/],
    ['Google key', /AIza[0-9A-Za-z_-]{30,}/], ['Google key', /\bAQ\.[A-Za-z0-9_-]{30,}/], ['Groq key', /gsk_[A-Za-z0-9]{20,}/],
    ['GitHub token', /\bgh[pousr]_[A-Za-z0-9]{30,}/], ['private key', /-----BEGIN [A-Z ]*PRIVATE KEY-----/],
  ];
  const hits = [];
  for (const [label, re] of patterns) if (added.some(l => re.test(l))) hits.push(label);
  if (!envFiles.length && !hits.length) process.exit(0);
  const why = [envFiles.length ? `a .env file (${envFiles.join(', ')})` : '', hits.length ? `something that looks like a ${[...new Set(hits)].join(', ')}` : ''].filter(Boolean).join(' and ');
  process.stderr.write(`nice-coday blocked this commit: it adds ${why}. Unstage it (git restore --staged <file>), keep secrets only in .env, and make sure .env is in .gitignore. If a real key was ever committed, revoke it at the provider. Run /nice-coday:coday-secrets-guard for help.\n`);
  process.exit(2);
});
