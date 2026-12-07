---
name: photo-set-editing
description: Turn a set of photos (RAW or not) from one shoot or event into a consistent, shareable set that tells its story, without ever touching the originals. Use when someone asks to edit, grade, cull, colour-match, denoise, crop or export a batch of photos, match photos from different cameras, or prepare photos for sharing; also when they ask "can you do photo editing" on a folder.
license: Apache-2.0
compatibility: Needs file access and a shell. Needs an editor the agent can drive (for example Adobe Photoshop with Camera Raw through scripting) or a RAW/image library (for example rawpy, libvips, darktable-cli). Worked example tested only on Windows 11 with Photoshop 2027 and Camera Raw 19, driven from WSL.
metadata:
  repository: "https://github.com/cyharyanto/recipe-creative-works"
  version: "0.1.0" # x-release-please-version
---

# Photo set editing: a test-first recipe

**Serves:** one person's set of photos from a shoot or event, from a handful to a few hundred.
**Yields:** a curated, consistent, shareable set in a new folder, plus a report of what was checked.
**Rule of the kitchen:** taste a small portion, you and the person, before cooking the batch.

## Kitchen rules (hold on every run)

This skill may be installed on its own, so its rules travel with it. When it is used from its repository, the full discipline in `AGENTS.md` at the repository root also applies.

1. **Originals stay untouched.** Work in a folder of copies, with the originals outside anything you write to (in an app with a project folder, the project is the copies folder). Fingerprint the originals before work, verify the fingerprints at the end and report the result.
2. **The photos stay a true record.** Edit the captured pixels: light, colour, crop, noise. Generated or repainted content (for example AI image generation, generative fill, sky replacement) needs the person's explicit request and is labelled in the result. Edit with a photo editor or image library (for example Photoshop with Camera Raw, darktable, rawpy, Pillow); image generators, including an assistant's built-in one, serve only that explicit request.
3. **Look, then ask, before you edit.** Offer a quick read-only look at a sample and a recommendation, then run the intake and confirm a brief. When asked "what would you do", describe the plan and wait.
4. **Taste before you cook.** Read the manual for the tools you rely on (open the page behind any search summary); test the whole chain on 2 to 4 representative copies; show samples and wait for approval before any batch. Trial and error means: predict, change one thing, compare with the previous result, and find out why when surprised.
5. **Measure to get close, judge by eye to finish,** at the size people will view the result.
6. **Each version goes to a new folder, and deleting needs consent.** Rejects are set aside, labelled.
7. **Shared deliverables carry only the metadata the person chooses to share**; verify the image data is unchanged. Publishing or sharing anything is the person's decision.
8. **Report what is true:** what was checked and how, what was left unchecked, and the scope actually tested.

## What this recipe guarantees (the outcomes)

| # | Outcome that must hold | How it is shown (examples of mechanisms) |
|---|---|---|
| O1 | The originals are untouched, provably | Fingerprints of every source file before and after (for example a SHA-256 manifest); work only on copies |
| O2 | The set reads as one: colour, key and contrast are consistent across frames and across devices | Measured on physically consistent references (white walls, white garments, the same object seen by two cameras), then matched by eye scene by scene |
| O3 | Every delivered frame tells its part of the story | The main subject is sharp at the size people will view it; the frame is level; the crop puts the expression or gesture forward; near-duplicates are removed |
| O4 | The look is the one the person asked for, faithful to how the scene really was | Intake answers below; samples approved before the batch |
| O5 | The result is shareable and private | A standard aspect ratio and size for the destination; identifying metadata removed with the image data verified unchanged |
| O6 | The person stays in control | Checkpoints: plan, samples, side-by-side review, export to a new folder, no deletion without consent |

**Order of work.** Take the steps in order; each ends at a checkpoint with the person. Name the step you are on when you ask for approval. A confirmed brief leads to Steps 2 and 3; samples come in Step 7, after the inventory, the manual, the fingerprints and a test-kitchen run.

## Step 1. Look, then ask (intake)

Open with this question alone, and wait for the answer: **"Shall I take a quick look at a few photos first and give you my recommendation?"** Ask where the photos are if you do not know.

**The quick look** is read-only. View 6 to 12 frames spread across the set (each device, the darkest and the brightest, people and place), using embedded previews or small renders in a working folder, turned upright by each file's orientation. Report in a few lines what you see (light and key, devices, noise, focus, standout moments, problems) and a recommended look, as a first impression from that sample.

Then ask the intake in one message, using the starter below (more in [references/prompt-starters.md](references/prompt-starters.md)), with your recommendation filled in where the person has no preference. Let the person answer in their own words.

> **Prompt starter: tell me about these photos**
> - **Style:** how should they feel? (for example: warm and quietly dramatic; bright and airy; true-to-life; film-like; black and white)
> - **The scene as you saw it:** what was the light really like, and what would a photo get wrong? (for example: "the church is bright white, not a dark cathedral"; "it was golden hour"; "the room was lit by candles")
> - **What matters most:** people, expressions, moments, the place, details?
> - **Constraints:** what must not change (originals, skin tones, brand colours), deadline, file size, where it will be posted or printed, at what size?
> - **Preferences:** aspect ratio, crop tightness, how many photos you want back, portrait vs candid, anything you dislike?
> - **Anything else** that only you know about this shoot.

Restate the answers as a short brief (style, key, priorities, constraints, deliverable) and confirm it.

## Step 2. Show what a full run looks like

Before choosing the work, show the person one worked example so they can see the stages and the checkpoints. Summarise it in a few lines and link it:

- [Event photos from RAW to a shareable set, with Photoshop and Camera Raw](references/example-event-raw-to-shareable.md): two cameras, mixed ISO, AI denoise, one fixed white balance per camera, cross-camera matching, story crops, metadata stripping, three versions compared.

## Step 3. Ask what work they want

> **Prompt starter: what shall we do?**
> - **Full set:** cull, grade, crop and export everything ("make a shareable album from this folder")
> - **Grade only:** keep my selection, give it one consistent look
> - **Match sources:** make photos from different cameras or phones look like one set
> - **Rescue:** fix a few problem frames (noise, white balance, tilt, exposure)
> - **Story pass:** re-crop and re-select so each frame tells the story
> - **Deliverables:** sizes and formats for web, social, print or slideshow
> - **Something else:** describe it

Pick the steps below that the chosen work needs. Skip none of the safety and tasting steps.

## Step 4. Ingredients and equipment (inventory)

1. List the sources: count, formats, capture devices, dates, orientation, exposure settings. Read them from the files' metadata; do not guess from file names.
2. Discover the equipment available: which editors and libraries are installed and scriptable, the GPU, disk space. Prefer the person's own professional tools when they can be driven reliably; fall back to libraries otherwise.
3. **Read the manual** for each tool and feature you plan to use (current version's documentation and release notes). Note limits that affect this set, for example formats a feature does not support. A search summary is a lead; open the page.

Helpers used in the worked example (fingerprints, previews and contact sheets, setting probes, colour matching, face crops, metadata stripping) are listed in [scripts/README.md](scripts/README.md). They are examples: test them on copies before relying on them.

## Step 5. Mise en place (safety baseline)

1. Fingerprint every source file and keep the manifest outside the source folder.
2. Copy the sources to a clearly labelled working folder (for example `_work (copies - safe to delete)`); every tool points only at the copies.
3. Create the output location as a new folder next to the sources. Later versions get new folders, never overwrite earlier ones.

## Step 6. Test kitchen (always, before any batch)

Choose 2 to 4 test items that represent the hard cases: one per device, the noisiest, a rotated one, one with the person's key subject.

1. Run the whole chain on the test items: open, adjust, crop, export. Inspect each output (open it, look at it at the viewing size and at 100%).
2. Use trial and error as a method: predict, change one thing, compare with the previous result, find out why when surprised. Examples from practice:
   - An editor reports something unexpected (such as "no colour profile"): check what mode it actually hands over before writing further steps.
   - A setting copied from one file to another may carry per-image data: test the copy on a second file before relying on it.
   - A control behaves differently per device: render a small grid of values and fit the response.
3. Record what you learned in the run's notes; if it is general, propose adding it to this recipe's references.

## Step 7. Taste with the person (samples)

Render 4 to 6 representative samples with the proposed look, through the full chain from copies of the originals (embedded previews serve only the quick look). Show them; adjust to the person's words. Do not run the batch until they approve.

## Step 8. Cook the batch

1. **Cull** (if asked): view every item; group bursts and near-duplicates by time and similarity; keep the frame with the sharpest faces and best expression; set rejects aside in a labelled subfolder. Show the person the selection before grading.
2. **Base look:** apply the approved look, with any per-item correction that needs the person's own action clearly requested (for example a one-click step in the editor's interface).
3. **Consistency by measurement:** remove systematic drift.
   - Fix one white balance per device for one lighting situation, from the median of what the set implies.
   - Anchor brightness and colour on references that are physically consistent (white walls, white garments).
   - Match devices on the same object photographed by both, and measure each device's response.
   - Keep contrast changes on luminance only when colour must not shift.

## Step 9. Season by eye (scene strips and story pass)

1. Render previews and lay out each moment's frames side by side. Match faces and whites by eye; adjust per frame (exposure, local contrast, shadows). The person reviews the strips too.
2. Story pass, judged at the size people will view:
   - Is the main subject sharp? If not, and another frame covers the moment, drop it.
   - Is it level? Correct tilt and converging verticals; check that people keep natural proportions.
   - Does the crop put the expression or gesture forward? Keep groups complete (heads and feet).

## Step 10. Plate (export)

1. Export to a new folder: a sharing size and, if useful, full resolution; a standard colour space; numbered in story order with the source name kept for traceability.
2. Keep only the metadata the person chooses to share; verify the image data is unchanged.

## Step 11. Clean up and report

1. Verify the originals against the manifest and report the result.
2. Report: what was delivered where, what was dropped and why, what was checked and how, what was not checked, and the tested scope.
3. List the working folders that are safe to delete; delete only with consent.
4. Close with a short self-assessment (see the repository discipline).
