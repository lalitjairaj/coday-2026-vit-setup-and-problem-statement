// UserPromptSubmit hook: if the conversation holds an image, remind Claude that free models that read images are few.
// It never blocks. It reads only the end of the transcript, to stay fast.
const fs = require('fs');
let input = '';
process.stdin.on('data', d => (input += d)).on('end', () => {
  let path = '';
  try { path = JSON.parse(input).transcript_path || ''; } catch { process.exit(0); }
  let tail = '';
  try {
    const size = fs.statSync(path).size, len = Math.min(size, 2 << 20), buf = Buffer.alloc(len), fd = fs.openSync(path, 'r');
    fs.readSync(fd, buf, 0, len, size - len); fs.closeSync(fd); tail = buf.toString('utf8');
  } catch { process.exit(0); }
  if (!/"type"\s*:\s*"image"/.test(tail)) process.exit(0);
  process.stdout.write('nice-coday note: this conversation holds an image. On the free FreeLLMAPI set-up only a few models read images, so every request may fail with "429 All vision-capable models are rate-limited". Tell the user once, briefly: run /clear to remove the image, and paste error text instead of screenshots.\n');
  process.exit(0);
});
