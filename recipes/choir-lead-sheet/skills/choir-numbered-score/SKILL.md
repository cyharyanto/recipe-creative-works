---
name: choir-numbered-score
description: Turn a MIDI file of a hymn or choir piece into a one-page SATB score in numbered notation (Indonesian not angka, Chinese jianpu), with chord symbols and a chord key, every note proven against the MIDI. Use when someone asks for numbered notation, not angka or jianpu from a MIDI file, an SATB part sheet in numbers, or chords added to such a sheet. The reverse of the choir-lead-sheet skill.
license: Apache-2.0
compatibility: Needs file access, a shell, and Python 3.10+ with mido and reportlab (poppler-utils for previews). Tested only on Ubuntu 24.04 with Python 3.13 and reportlab 5.0.
metadata:
  repository: "https://github.com/cyharyanto/recipe-creative-works"
  version: "0.0.0" # x-release-please-version
---

# MIDI to SATB numbered notation: a test-first recipe

**Serves:** one person (choir director, singer, church musician) with one or a few MIDI files.
**Yields:** a one-page SATB score in numbered notation per song (PDF), with chords and a chord key, in a new folder, plus a report of what was checked.
**Rule of the kitchen:** every number on the page must read back as the MIDI note it came from; every change to the music is the person's choice and is printed on the sheet.

## Kitchen rules (hold on every run)

This skill may be installed on its own, so its rules travel with it. When it is used from its repository, the full discipline in `AGENTS.md` at the repository root also applies.

1. **Source files stay untouched.** Work on copies, in a working folder apart from the sources. Fingerprint the MIDI files before work, verify the fingerprints at the end and report the result.
2. **The music stays the composer's.** Write what the MIDI plays. Splitting a piano part into voices, holding a note through a rest, or moving a passage by an octave are editorial changes: they need the person's agreement and are printed in the sheet's notes.
3. **Look, then ask, before you write.** Offer a quick read-only look and a recommendation; then run the intake and confirm a brief. When asked "what would you do", describe the plan and wait.
4. **Taste before you cook.** Run the whole chain on the example first; show a sample (the bar table or the first line) and wait for approval before the whole song or set.
5. **Each version goes to a new folder, and deleting needs consent.**
6. **The person's files stay with them.** Arrangements and recordings are often copyrighted: never publish or commit them; share the sheet only where the person decides.
7. **Report what is true:** what was checked and how, what was left unchecked, and the scope actually tested.

## What this recipe guarantees (the outcomes)

| # | Outcome that must hold | How it is shown (examples of mechanisms) |
|---|---|---|
| O1 | The source files are untouched, provably | A SHA-256 manifest before and after; tools only read the MIDI |
| O2 | Every number is the MIDI note: pitch, octave, accidental, onset and length | The script reads its own numbers back and compares them with the MIDI; optionally a second, independent check through LilyPond |
| O3 | Each voice is the line the singers sing | Voices chosen in a plan the person approves; notes no voice sings are reported |
| O4 | The chords represent the choir, and the chord key spells them in numbers | Candidates derived from all notes per beat; every chord checked against the voices; chord tones listed in the key |
| O5 | The sheet is readable where it is used | One page; the person's hold mark (dot or dash) and paper size; low passages moved only on request |
| O6 | The person stays in control | Checkpoints: brief, plan, sample, delivery; each correction a new version |

**Order of work.** Take the steps in order; each ends at a checkpoint with the person. Name the step you are on when you ask for approval.

## Step 1. Look, then ask (intake)

Open with this question alone, and wait: **"Shall I take a quick look at the MIDI first and tell you what I see?"**

**The quick look** is read-only: `python scripts/midi_to_numbered.py inspect <song>.mid` lists the tracks, their ranges and how many notes sound at once, and the key and time the file declares. Report it in a few lines: which track looks like the melody, whether the parts are separate or a piano reduction, whether the bass is doubled in octaves, and whether an accompaniment track adds harmony. Read [references/reading-a-midi-file.md](references/reading-a-midi-file.md) first.

Then ask the intake in one message (all starters in [references/prompt-starters.md](references/prompt-starters.md)):

> - **Singers:** which voices (SATB, SAB, unison and bass ...), and how well do they read numbers?
> - **Notation habits:** hold a beat with a dot (not angka) or a dash (jianpu)? Tenor and bass at sounding pitch?
> - **Chords:** chord symbols over the voices? A chord key? Full colour or simple?
> - **Edits:** may inner voices hold through short rests? May low bass passages move up an octave?
> - **Format:** paper size, one page, title and credits to print.

Restate the answers as a short brief and confirm it.

## Step 2. Show what a full run looks like

Summarise the worked example in a few lines and link it: [a hymn MIDI to an SATB numbered score](references/example-midi-to-satb.md). It shows the checkpoints and the choices that came up.

## Step 3. Ask what work they want

Numbered score from MIDI; chords added to it; one voice only (for example a tenor practice sheet); a transcription for a lead sheet (the choir-lead-sheet skill reads it); correct a sheet after rehearsal; something else. Pick the steps that the work needs. Skip none of the safety and checking steps.

## Step 4. Inventory and equipment

1. List the files: tracks, notes, key and time declared, length.
2. Check the equipment: Python with `mido` and `reportlab` (`pip install -r scripts/requirements.txt`), and `pdftoppm` for previews.
3. Run the chain once on the example: `python scripts/midi_to_numbered.py render assets/example-satb.mid assets/example-plan.json <work>/example-v1`. Open the preview. A failure here is an equipment problem; fix it before touching the person's files.

The scripts are listed in [scripts/README.md](scripts/README.md).

## Step 5. Mise en place (safety baseline)

1. `python scripts/fingerprint.py create <MIDI folder> <work>/sources.sha256`, with the manifest outside the MIDI folder.
2. Create a working folder (for example `numbered score work (copies - safe to delete)`) and an output folder next to it. Every later version gets a new folder.

## Step 6. Plan the voices and the bars

1. `python scripts/midi_to_numbered.py draft <song>.mid <work>/<song>-plan.json` writes a starter plan: key, time, a guess at the voices, and chord candidates per beat.
2. Set **`pickup_beats`**: many files (all LilyPond exports) start at the pickup, so the bar lines fall wrong until this is right. The melody's long notes and the bass's changes fall on beat 1.
3. Choose each voice: a track, and `top`, `second` or `bottom` when a track plays several voices at once. Read the warnings: notes no voice sings are either octave doubling (expected) or a voice you missed.
4. Set the **unmarked 1** (`one`) only if the person's books use another octave. The plan's fields are in [references/plan-format.md](references/plan-format.md); the notation choices in [references/writing-numbered-notation.md](references/writing-numbered-notation.md).

## Step 7. Chords

Resolve every candidate that starts with `?`, following [references/chords-and-chord-key.md](references/chords-and-chord-key.md): name what the voices sing on the beat, keep colour chords, and prefer the simpler name where the voices allow it. `table` warns where a chord tone is missing from the voices or the voices sing a note outside the chord on its first beat; settle each one or say why it stays.

## Step 8. Taste with the person (sample)

`python scripts/midi_to_numbered.py table <song>.mid <work>/<song>-plan.json` prints every bar as numbers, voice by voice, with the chords. Show the first lines (or render to a new folder and show the first line of the page) and ask the person to check the voices, the octave of each part and the chords. Ask about each editorial change before making it. Wait for the reply before the rest.

## Step 9. Render and check

1. `python scripts/midi_to_numbered.py render <song>.mid <work>/<song>-plan.json "<output>/<song> v1"`. It refuses to write until every rhythm can be underlined, every number reads back as its MIDI note, and the page holds the whole song; fix the plan, never the numbers.
2. Look at the preview at the size it will be read: octave dots, underlines, chord positions, bar lines, the notes at the bottom.
3. Optional independent check: the folder holds each voice as a transcription for the choir-lead-sheet skill; its converter and LilyPond's MIDI output must give the same notes again (see [references/writing-numbered-notation.md](references/writing-numbered-notation.md)).

## Step 10. Deliver, correct, report

1. Deliver the PDF. Name every editorial change (they are also printed on the sheet), the colour chords, and any spot where the voice split was a judgement call.
2. **When the person asks for a change** (an octave, a different chord, another voice split): change the plan, render to a new folder (`v2`), and list every bar that changed.
3. `python scripts/fingerprint.py verify <MIDI folder> <work>/sources.sha256` and report the result.
4. Report what was delivered where, what was checked and how, what was not checked, and the tested scope. List the working folders that are safe to delete; delete only with consent.
5. Close with a short self-assessment (see the repository discipline).
