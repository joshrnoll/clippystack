// Records a Playwright Chromium page through the DevTools screencast at the
// page's device scale, and paces each cue to its narration.
//
//   const browser = await chromium.launch({ args: ['--force-device-scale-factor=2'] });
//   const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 });
//   const rec = await record(page, WORK_DIR);   // reads WORK_DIR/cues.json
//   await rec.cue(async () => { await page.getByRole('button', { name: 'Save' }).click(); });
//   await rec.stop();                           // writes WORK_DIR/recording.json
//
// A cue starts its caption and actions together. It ends `gap` seconds after
// the narration, or `hold` seconds after the actions finish, whichever is later.
// `hold` defaults to cues.json's "hold" (0.6 for a silent script), else 1.0.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { writeFile } from 'node:fs/promises';
import path from 'node:path';

const now = () => Date.now() / 1000;
const sleep = (s) => new Promise((r) => setTimeout(r, Math.max(0, s) * 1000));

const caption = (page, text) =>
  page.evaluate((text) => {
    let el = document.getElementById('__walkthrough_caption');
    if (!el) {
      el = document.createElement('div');
      el.id = '__walkthrough_caption';
      el.style.cssText =
        'position:fixed;left:50%;bottom:28px;transform:translateX(-50%);max-width:80%;z-index:2147483647;' +
        'pointer-events:none;padding:8px 16px;border-radius:8px;background:rgba(0,0,0,.78);color:#fff;' +
        'font:500 20px/1.35 system-ui,sans-serif;text-align:center';
      document.documentElement.appendChild(el);
    }
    el.textContent = text;
    el.style.display = text ? 'block' : 'none';
  }, text).catch(() => {});

export async function record(page, dir, { gap = 0.3, hold, captions = true } = {}) {
  const script = JSON.parse(readFileSync(path.join(dir, 'cues.json'), 'utf8'));
  const { cues } = script;
  hold ??= script.hold ?? 1.0;
  mkdirSync(path.join(dir, 'frames'), { recursive: true });
  const cdp = await page.context().newCDPSession(page);
  const { width, height } = page.viewportSize();
  const scale = await page.evaluate(() => window.devicePixelRatio);
  const frames = [];
  const writes = [];
  cdp.on('Page.screencastFrame', ({ data, metadata, sessionId }) => {
    const f = `frames/${String(frames.length).padStart(6, '0')}.jpg`;
    frames.push({ f, t: metadata.timestamp });
    writes.push(writeFile(path.join(dir, f), Buffer.from(data, 'base64')));
    cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });
  await cdp.send('Page.startScreencast', {
    format: 'jpeg', quality: 90, maxWidth: width * scale, maxHeight: height * scale,
  });
  await sleep(0.5);
  const log = [];
  return {
    async cue(act = async () => {}) {
      const c = cues[log.length];
      if (!c) throw new Error(`more cue() calls than cues in cues.json (${cues.length})`);
      const start = now();
      const spokenEnd = start + c.seconds;
      if (captions) await caption(page, c.text);
      await act();
      const done = now();
      if (captions && done < spokenEnd) {
        await caption(page, c.text); // the actions may have navigated away from the overlay
        await sleep(spokenEnd - now());
      }
      if (captions) await caption(page, '');
      await sleep(Math.max(spokenEnd + gap, done + hold) - now());
      log.push({ start, spokenEnd, done, end: now() });
    },
    async stop() {
      if (log.length !== cues.length) throw new Error(`recorded ${log.length} of ${cues.length} cues`);
      await cdp.send('Page.stopScreencast');
      await Promise.all(writes);
      writeFileSync(path.join(dir, 'recording.json'), JSON.stringify({ size: [width * scale, height * scale], frames, cues: log }));
    },
  };
}
