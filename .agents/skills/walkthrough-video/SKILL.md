---
name: walkthrough-video
description: Turn a request for a demo, walkthrough, onboarding video, or screen capture into a narrated screen recording at 2x scale, with captions, an SRT file, and chapters. Use on /walkthrough-video or when the user asks for one of those videos.
disable-model-invocation: true
---

# Walkthrough video

Make a screen recording that a viewer can follow on the first watch. It shows real product flows on fictional data, with a natural voice, no dead air, and nothing private on screen. Each rule below exists because a user had to ask for it.

## Requirements

Check these before step 1 with `command -v ffmpeg ffprobe uv node`. If one is missing, tell the user which one and how to install it (on macOS, `brew install ffmpeg uv node`), then stop.

- `ffmpeg` and `ffprobe`.
- `uv`, which runs `scripts/narrate.py` and installs its Python packages on first run.
- The Kokoro model files (about 350 MB) in `$KOKORO_DIR` (default `~/.cache/kokoro`). If they're missing, `narrate.py` prints the two `curl` commands and stops. Show those commands to the user rather than downloading 350 MB unasked.
- Node.js, with Playwright installed in the work directory: `npm i playwright && npx playwright install --only-shell chromium`.

Script paths below are relative to this skill's directory. Keep the work directory outside any repository.

## 1. Confirm the deliverable

Ask once, in one message, before you build anything. Skip what the request already answers.

- A video or a still screenshot? "Screen capture" usually means a video.
- Who watches it, and what do they already know?
- About how long? A short product demo runs 30 to 45 seconds.
- Where will it be published: a Drive folder, a Slack channel, a docs page, or a PR?
- Narrated, or silent with captions?

## 2. Choose content from real usage

- Find out how people actually use the product: the user's own history, tickets, logs, or docs, read-only. Show the flows that make the product worth using. A trivial example such as "remind me at 9am" gets rejected.
- Re-create those flows with fictional names, repositories, and data. Never record real customers, users, chats, or secrets.
- Check every step against the current code or a live run. Cut any step the product now does automatically. Check any number the narration states.

## 3. Write the script for speech

Write `script.json` with one cue per action or idea, each one or two short sentences. The format is in the docstring of `scripts/narrate.py`. Set `chapter` on each cue that starts a section. Apply [**deslop**](../deslop/SKILL.md) and [**technical-writing**](../technical-writing/SKILL.md) to the script.

- Write the way a colleague talks you through a screen: "you", present tense, contractions, short sentences.
- Don't expand an acronym the audience already uses. Support engineers know what a DI is.
- Say when something is an example: "In this example, we upgrade…", then "In this next example…" when the video moves on.
- Fix pronunciation in `pronounce`, not in the caption text. Check each acronym, product name, version, and file name with `uv run scripts/narrate.py script.json --phonemes "<sentence>"`. Kokoro reads a bare `DI` as "dye". `D.I.` adds a pause between the letters, which sounds over-enunciated. `D-I` reads as one smooth word.
- For a video longer than a minute, send the user the script before you record. Fixing text is cheaper than re-recording.

## 4. Voice it

`uv run scripts/narrate.py script.json WORK_DIR` voices each cue with Kokoro, voice `af_heart` at speed 1.0. Don't slow it down: users found earlier videos slow. It prints each cue's length and speaking rate, and flags rates outside 110 to 220 words per minute, which usually means a mangled word or a long pause. Clips are cached by text, so an edit re-voices only the changed cues.

- **Another voice.** Set `voice` to another Kokoro voice, such as `am_michael` or `bm_george`, when the user asks for one.
- **Local only.** Generate speech on this machine. Never send the script to a cloud speech service, and don't use an operating-system voice such as `say` or espeak, which users called robotic.
- **Silent video.** Pass `--silent`. Each cue then lasts its reading time at about 300 words per minute, and each result holds for 0.6 s instead of 1 s. A user found a silent demo right at 1.5x speed.

## 5. Isolate the environment

- Run the app on a throwaway host with its own port and a temporary data directory, seeded with fictional data.
- Put a stub first on `PATH` for each external CLI the flow calls, such as a fake `gh` that knows one fictional repository and logs its calls.
- Use a fictional user name and a fixed theme. Label a scripted demo as scripted on screen.
- Before you record, search the seeded data and the rendered page for real names, hostnames, email addresses, and tokens.

## 6. Record

Write a Playwright script in the work directory that drives the flow through `scripts/recorder.mjs`, with one `rec.cue()` per cue, in order:

```js
import { chromium } from 'playwright';
import { record } from '<skill dir>/scripts/recorder.mjs';

const browser = await chromium.launch({ args: ['--force-device-scale-factor=2'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 });
await page.goto('http://127.0.0.1:5640/');
const rec = await record(page, 'work');
await rec.cue();  // narration only
await rec.cue(() => page.getByLabel('Filter').pressSequentially('billing', { delay: 60 }));
await rec.cue(async () => {
  await page.getByRole('button', { name: 'Approve' }).click();
  await page.getByText('Rolling out').waitFor();  // end the cue on the visible result
});
await rec.stop();
await browser.close();
```

- Without `--force-device-scale-factor=2`, headless Chromium records at 1x even when `deviceScaleFactor` is 2. `assemble.py` refuses 1x frames.
- Each cue's actions start with its narration. The recorder shows the cue text as a caption overlay, so captions are burned in and stay in sync.
- For a concept explainer with no product to show, record a local HTML page and advance its scenes in each cue's action.

## 7. Assemble

`python3 scripts/assemble.py WORK_DIR OUT.mp4` writes the video and `OUT.srt` beside it, and prints the chapter timestamps. A silent wait longer than a second plays fast, and each result stays on screen for one second after it appears (0.6 s in a silent video). Save `OUT.mp4` somewhere that survives temp-directory cleanup.

## 8. Review before delivering

- Run `ffprobe` on the video. Check the resolution is 2x the viewport, and that the audio stream, chapters, and length match what you agreed.
- Build a contact sheet and look at it: `ffmpeg -i OUT.mp4 -vf "fps=1/2,scale=640:-1,tile=4x4" -frames:v 1 sheet.png`. Check that each result is on screen while its caption is up, nothing holds still for long, no real data appears, and no step is one the product now automates.
- Read `OUT.srt` against the script.
- You can't hear the audio. Report the speaking-rate check and ask the user to listen before sharing. Name the other checks you didn't run, per [**principle-name-what-you-didnt-check**](../principle-name-what-you-didnt-check/SKILL.md).

## 9. Deliver

- Link the local video and SRT by absolute path, with the chapter timestamps.
- Upload or post only to the destination the user named. Show the user the post text before you send it. Attach the SRT where the destination supports captions.
