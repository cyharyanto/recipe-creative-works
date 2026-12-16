---
name: choir-lead-sheet
description: Turn a choir score in numbered notation (Indonesian not angka, Chinese jianpu; SATB or unison) into a one-page piano lead sheet, melody, chords and words, with every note proofread against the score. Use when someone asks for chords to a choir song, a lead sheet or chord chart from a choir score, a numbered-notation score turned into staff notation, or a check or correction of such a sheet.
license: Apache-2.0
compatibility: Needs file access, a shell, Python 3.10+ with Pillow, and LilyPond 2.24 or newer (poppler-utils for previews). Tested only on Ubuntu 24.04 with LilyPond 2.24.3.
metadata:
  repository: "https://github.com/cyharyanto/recipe-creative-works"
  version: "0.0.0" # x-release-please-version
---

# Choir score to lead sheet: a test-first recipe

**Serves:** one person (pianist, keyboardist, guitarist, choir director) with one or a few choir scores.
**Yields:** a one-page lead sheet per song (PDF and its LilyPond source) in a new folder, plus a report of what was checked.
**Rule of the kitchen:** read every note at a size where its marks are plain, and let the converter add up every bar before anyone plays it.

## Kitchen rules (hold on every run)

This skill may be installed on its own, so its rules travel with it. When it is used from its repository, the full discipline in `AGENTS.md` at the repository root also applies.

1. **Score files stay untouched.** Work on copies, in a working folder apart from the scores. Fingerprint the score files before work, verify the fingerprints at the end and report the result.
2. **The music stays the composer's.** Transcribe what the score shows. Chords are derived from the choir's own notes; a changed note, an added harmony or an arrangement needs the person's explicit request and is labelled on the sheet.
3. **Look, then ask, before you transcribe.** Offer a quick read-only look and a recommendation, then run the intake and confirm a brief. When asked "what would you do", describe the plan and wait.
4. **Taste before you cook.** Read the manual for the tools you rely on; run the whole chain on the example first; show a sample section and wait for approval before the whole song or set.
5. **Each version goes to a new folder, and deleting needs consent.**
6. **The person's scores stay with them.** Scores are usually copyrighted and the choir's names are private: never publish or commit them; share the sheet only where the person decides.
7. **Report what is true:** what was checked and how, what was left unchecked, and the scope actually tested.

## What this recipe guarantees (the outcomes)

| # | Outcome that must hold | How it is shown (examples of mechanisms) |
|---|---|---|
| O1 | The score files are untouched, provably | A SHA-256 manifest before and after; tools read only copies |
| O2 | Every note is the note the score shows: pitch, octave, accidental, rhythm | Every bar read from magnified tiles; the converter adds up every bar; the engraved sheet proofread against the tiles |
| O3 | Every syllable sits under its note, for every stanza | The converter's syllable count per bar; the proofread |
| O4 | The chords represent the choir and are playable at sight | Chords derived per half bar from all voices; colour chords named in the notes |
| O5 | The sheet is readable where it is used | One page, at the person's paper or screen size; reminder accidentals; section names |
| O6 | The person stays in control | Checkpoints: brief, sample section, delivery; each correction a new version |

**Order of work.** Take the steps in order; each ends at a checkpoint with the person. Name the step you are on when you ask for approval.

## Step 1. Look, then ask (intake)

Open with this question alone, and wait: **"Shall I take a quick look at the score first and tell you what I see?"**

**The quick look** is read-only: the key and "1 =" note, the meter, the voices and which one carries the tune in each section, printed chords, repeats and endings, stanzas, and anything hard to read (image size, faint dots, cut-off edges). Report it in a few lines with a recommendation.

Then ask the intake in one message (all starters in [references/prompt-starters.md](references/prompt-starters.md)):

> - **Player:** who plays from this sheet, and how well do they read chords?
> - **What to show:** melody, chords and words? All stanzas? Section names?
> - **Chords:** printed ones, or derived from the choir? Full colour or the simplest that still fits?
> - **Key:** as written, or transposed? Guitar with a capo?
> - **Format:** paper size, print or screen, one page?
> - **The tune:** where the melody moves between voices, which line do your singers know as the tune?

Restate the answers as a short brief and confirm it.

## Step 2. Show what a full run looks like

Summarise the worked example in a few lines and link it: [four choir scores to piano lead sheets](references/example-satb-to-lead-sheet.md). It shows the checkpoints, and the misreadings that the controls below now catch.

## Step 3. Ask what work they want

Lead sheet; chord chart only; check an existing sheet; correct a sheet after rehearsal; transpose; something else. For the reverse, a MIDI file to an SATB score in numbered notation, use the choir-numbered-score skill. Pick the steps that the work needs. Skip none of the safety and proofreading steps.

## Step 4. Inventory and manual

1. List the scores: files, pixel size, pages, songs, keys.
2. Check the equipment: `lilypond --version`, Python with Pillow, `pdftoppm`.
3. **Read the manual** for what you rely on: the [LilyPond Notation Reference](https://lilypond.org/doc/v2.24/Documentation/notation/) for any feature beyond the converter's output, and this recipe's [transcription format](references/transcription-format.md).
4. Run the chain once on the example: `python scripts/numbered_to_ly.py assets/example-transcription.txt <work>/example.ly`, then `python scripts/engrave.py <work>/example.ly <work>/example-v1`. Open the preview. A failure here is an equipment problem; fix it before touching the person's scores.

The scripts are listed in [scripts/README.md](scripts/README.md).

## Step 5. Mise en place (safety baseline)

1. `python scripts/fingerprint.py create <scores folder> <work>/scores.sha256`, with the manifest outside the scores folder.
2. Create a working folder (for example `lead-sheets work (copies - safe to delete)`) and an output folder next to it. Every later version gets a new folder.

## Step 6. Read the score at proofreading size

1. `python scripts/proof_tiles.py <score image> <work>/tiles-<song>` cuts the score into magnified, overlapping tiles (3× by default; use `--scale 4` or more when a number is under about 15 pixels tall).
2. Read every tile. For every number, look above and below it for an octave dot, and under it for beams. Read [references/reading-numbered-notation.md](references/reading-numbered-notation.md) first: it lists the misreadings that happen in practice and how to catch each.
3. Decide which voice carries the tune in each section, from the score's own labels and the brief.

## Step 7. Transcribe and convert

1. Type the melody, chords and words **as the score shows them** in the [transcription format](references/transcription-format.md): octave dots, underlines, continuation dots, slashed numbers.
2. `python scripts/numbered_to_ly.py <song>.txt <work>/<song>-v1.ly`. It refuses to write until every bar adds up, every stanza's syllables match the sung notes, and every chord bar is full.
3. **Fix each FAIL by re-reading the score at that bar**, never by adjusting the numbers until they add up: a wrong total almost always means a misread beam or dot.

## Step 8. Chords

Use the printed chords if the person chose them. Otherwise derive them from all voices, per half bar, following [references/chords-from-the-choir.md](references/chords-from-the-choir.md): name the colour chords that a chromatic note in the choir demands, and simplify only where the choir allows it.

## Step 9. Taste with the person (sample)

Engrave the first section (`scripts/engrave.py`), show the preview, and ask the person to check it against their score, especially octaves and words. Wait for the reply before the rest.

## Step 10. Engrave and proofread

1. `python scripts/engrave.py <work>/<song>-v1.ly "<output>/<song> v1"`. Any LilyPond warning fails the run; fix the cause.
2. **Proofread the engraved sheet against the tiles, bar by bar:** pitch and octave of every note, accidentals and the reminder naturals after them, rhythm, ties, words, chords, repeats and endings. Use the converter's bar table as the checklist.
3. Fit to one page following [references/engraving-with-lilypond.md](references/engraving-with-lilypond.md).

## Step 11. Deliver, correct, report

1. Deliver the PDF and the `.ly` source. Name the colour chords and any spot that is easy to misread.
2. **When the person reports a wrong note:** fix it, then search the whole song (and the set) for the same figure and the same kind of mark, because a misreading repeats wherever its figure repeats. Write the corrected version to a new folder (`v2`), and list every bar changed.
3. `python scripts/fingerprint.py verify <scores folder> <work>/scores.sha256` and report the result.
4. Report what was delivered where, what was checked and how, what was not checked, and the tested scope. List the working folders that are safe to delete; delete only with consent.
5. Close with a short self-assessment (see the repository discipline).
