---
name: whiteboard
description: Explain how something works the way you would at a whiteboard, as one hand-drawn HTML board with lanes, numbered steps, and sticky notes. Use for /whiteboard or "whiteboard this".
disable-model-invocation: true
---

# Whiteboard

Draw the explanation you would give a colleague standing at a whiteboard: one board, read top to bottom, that answers one question. The board shows the flow. Sticky notes beside it hold what you would say out loud while pointing at it: where to edit, known risks, stale docs.

Build the page with the `html-page` skill (`../html-page/SKILL.md` from this file). The `<style>` block in [`templates/board.html`](templates/board.html) adds the hand-drawn look on top of the html-page template.

## Get the facts first

Draw only what you read or ran this session. If the conversation has not traced the system yet, trace it before you draw: the triggers, the main component, each step, what happens on failure, and where the configuration lives. Each box names a real thing: a workflow, a job, a file, a resource. Put anything you inferred or could not check on a sticky note and say so there.

## Plan the board before you draw

Write the plan as a short list first:

1. **The question.** One question, which becomes the title, such as "How does Acme import its kite catalog?"
2. **Lanes.** Zero to three variants that take different paths through the same flow, such as two triggers or two environments. Each lane gets one color for the whole board. With no variants, draw a single column.
3. **The core.** The one thing every lane goes through. Draw it as a double-outlined box in the middle.
4. **Numbered steps.** Write three to six short verb phrases, such as "① load the CSV", "② check the rows", and "③ file the CSV". Where the lanes differ, fork into side-by-side lane boxes. Where they share a step, draw one full-width box and say "same for both".
5. **Failure.** One red line per lane, written in the box where the failure behavior differs.
6. **Outcome.** What the run leaves behind: metrics, messages, artifacts.
7. **Sticky notes.** One to four. Good subjects are where to edit, a risk or collision, a limit or hold, and docs that disagree with the code.

If the plan needs more than three lanes or six steps, the board answers more than one question. Split it into two boards or ask which question matters.

## Draw it

1. Copy `templates/board.html` to a new content file outside any repository. Replace the parts marked EXAMPLE and keep the `<style>` block and the `<defs>`.
2. Lay out on the 720-wide `viewBox`:
   - Lane centers: x=360 for one lane, x=180 and 540 for two, x=120, 360 and 600 for three.
   - A lane box is 280 wide for two lanes and 200 wide for three. A shared box spans x=40 to 680.
   - Box heights are 56 for two lines of text, 68 to 76 for three. Leave about 40 between rows for the arrow and the step label.
   - Center each step label between the lane arrows, never on top of one.
3. Mark up with the template's classes:
   - `title`, `lane`, `big`, and `step` use the marker font. `h` is a box title and `s` is a box subtitle.
   - `id` is monospace, for workflow IDs, resource names, and paths. `note` is an italic aside. `bad` is the red failure line.
   - Add `l1`, `l2`, or `l3` to a lane's header, boxes, lines, and IDs. Point arrows with `marker-end="url(#a1)"` for lane 1, `#a2` and `#a3` for the other lanes, and `#a0` for neutral ink.
4. Put every `<rect>` and `<path>` in the `<g class="rough">` group, and every `<text>` after it. The filter makes text hard to read.
5. Set the `viewBox` height to the bottom of the last row plus about 12.
6. Keep box text short. A subtitle line holds about 40 characters at 280 wide. Use plain words in subtitles and real names in titles.

## Check and deliver

1. Build the page per `html-page`, which picks the target.
2. Check the render with `html-page`'s `scripts/screenshot.sh`, at desktop width in dark mode and at `--width 390 --mode light`. Fix any text that overlaps a line or another label, and any text that runs past its box.
3. Deliver the page per `html-page`.

In the reply, don't describe the board. Say only what it leaves out: what the board's facts come from (code read, commands run) and what you did not check.
