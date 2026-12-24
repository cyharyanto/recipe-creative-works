---
name: choir-music
description: Turn any one form of a choir song into the others, every note checked against the source. The three forms are a choir score in numbered notation (Indonesian not angka, Chinese jianpu; SATB or unison), a one-page piano lead sheet (melody, chords and words), and MIDI to listen and practise with. Use when someone gives a choir score, a lead sheet or a MIDI file and asks for chords, a lead sheet or chord chart, numbered notation, an SATB part sheet, a recording to practise from, or a check or correction of such a sheet.
license: Apache-2.0
compatibility: Needs file access, a shell, Python 3.10+ with Pillow, mido and reportlab, and LilyPond 2.24 or newer for lead sheets (poppler-utils for previews). Tested only on Ubuntu 24.04 with Python 3.13, LilyPond 2.24.3 and reportlab 5.0.
metadata:
  repository: "https://github.com/cyharyanto/recipe-creative-works"
  version: "0.0.0" # x-release-please-version
---

# A choir song in three forms: a test-first recipe

**Serves:** one person (choir director, singer, pianist, keyboardist, guitarist) with one or a few songs in any of three forms.
**Yields:** from what they give, the forms they ask for, each in a new folder, plus a report of what was checked:

| Form | For | File |
|---|---|---|
| **Choir score** in numbered notation, SATB or unison, with chords and a chord key | the singers | PDF, one page |
| **Lead sheet**: melody, chords and words on a staff | the pianist or guitarist | PDF and its LilyPond source, one page |
| **Listening files**: every voice and the chords, plus one practice file per voice (that voice loud) | everyone, to hear how it should sound | MIDI |

**Rule of the kitchen:** read every note at a size where its marks are plain, let the scripts add up every bar, and make every output from the same checked numbers.

## Kitchen rules (hold on every run)

This skill may be installed on its own, so its rules travel with it. When it is used from its repository, the full discipline in `AGENTS.md` at the repository root also applies.

1. **Source files stay untouched.** Work on copies, in a working folder apart from the sources. Fingerprint the source files before work, verify the fingerprints at the end and report the result.
2. **The music stays the composer's.** Transcribe what the source shows. Chords are derived from the choir's own notes. A changed note, an added harmony or voice, an arrangement, a voice split from a piano part, a held rest or an octave move needs the person's explicit request and is labelled on the sheet.
3. **Look, then ask, before you transcribe.** Offer a quick read-only look and a recommendation, then ask what to make from what they gave, run the intake and confirm a brief. When asked "what would you do", describe the plan and wait.
4. **Taste before you cook.** Read the manual for the tools you rely on; run the whole chain on the example first; show a sample section and wait for approval before the whole song or set.
5. **Each version goes to a new folder, and deleting needs consent.**
6. **The person's files stay with them.** Scores, arrangements and recordings are usually copyrighted and the choir's names are private: never publish or commit them; share the outputs only where the person decides.
7. **Report what is true:** what was checked and how, what was left unchecked, and the scope actually tested.

## What this recipe guarantees (the outcomes)

| # | Outcome that must hold | How it is shown (examples of mechanisms) |
|---|---|---|
| O1 | The source files are untouched, provably | A SHA-256 manifest before and after; tools read only copies |
| O2 | Every note is the note the source gives: pitch, octave, accidental, rhythm | A score or lead sheet read from magnified tiles and typed as seen, every bar added up; a MIDI file's notes read back from the numbers on the page; the engraved sheet proofread |
| O3 | The three forms agree with each other | All outputs come from one set of numbers (typed transcriptions, or a MIDI file and its plan); the listening files are played from the numbers on the page |
| O4 | Every syllable sits under its note, for every stanza | Syllables counted against sung notes, bar by bar, on the lead sheet and the choir score |
| O5 | The chords represent the choir and are playable at sight | Chords derived from all voices; checked against the voices; colour chords named; spelled in numbers in the chord key |
| O6 | Each output is readable or audible where it is used | One page at the person's paper size; reminder accidentals; the person's notation habits; a practice file per voice |
| O7 | The person stays in control | Checkpoints: what to make, brief, sample, delivery; each change a new version |

**Order of work.** Take the steps in order; each ends at a checkpoint with the person. Name the step you are on when you ask for approval.

## Step 1. Look, then ask what to make

Open with this question alone, and wait: **"Shall I take a quick look at what you sent first and tell you what I see?"**

**The quick look** is read-only. For a score or lead sheet: the key and "1 =" note (or key signature), the meter, the voices and which carries the tune, printed chords, repeats and endings, stanzas, anything hard to read. For a MIDI file: `python scripts/midi_to_numbered.py inspect <song>.mid`, then [references/reading-a-midi-file.md](references/reading-a-midi-file.md): which track carries the tune, separate voices or a piano part, a bass doubled in octaves.

Then ask what to make, naming what they gave and offering only what it can give:

| You gave | I can make |
|---|---|
| A choir score in numbered notation | a lead sheet; a clean choir score with chords and a chord key; listening and practice files |
| A lead sheet (staff notation) | a numbered score of the tune with chords and words; listening files of the tune and chords. Alto, tenor and bass parts only as a new arrangement, on request |
| A MIDI file | a choir score; a lead sheet; listening and practice files played as written on the score |

> "You gave me **a choir score in numbered notation** (SATB, B flat, two stanzas). From it I can make a **piano lead sheet**, a **clean choir score** with chords and a chord key, and **listening files**: the whole choir, and one practice file per voice. Which would you like?"

## Step 2. Intake and brief

Ask the intake for the chosen outputs in one message (all starters in [references/prompt-starters.md](references/prompt-starters.md)):

> - **Who uses it:** singers (which voices, how well they read numbers), player (how well they read chords)?
> - **What to show:** melody, chords and words? All stanzas? Section names?
> - **Chords:** printed ones, or derived from the choir? Full colour or the simplest that still fits?
> - **Key and notation habits:** as written or transposed? A held beat as a dot (not angka) or a dash (jianpu)?
> - **Edits** (MIDI from a piano part): may inner voices hold through short rests? May a very low bass move up an octave?
> - **Format:** paper size, print or screen, one page? Words, if the source has none?
> - **The tune:** where the melody moves between voices, which line do your singers know as the tune?

Restate the answers as a short brief and confirm it. Summarise the worked example that matches the source in a few lines: [four choir scores to lead sheets](references/example-satb-to-lead-sheet.md), or [a hymn MIDI to a choir score, a lead sheet and listening files](references/example-midi-to-satb.md).

## Step 3. Inventory and manual

1. List the sources: files, pixel size or tracks, pages, songs, keys.
2. Check the equipment: `lilypond --version`, Python with Pillow, mido and reportlab (`pip install -r scripts/requirements.txt`), `pdftoppm`.
3. **Read the manual** for what you rely on: the [LilyPond Notation Reference](https://lilypond.org/doc/v2.24/Documentation/notation/) for any feature beyond the converter's output, the [transcription format](references/transcription-format.md) and the [plan format](references/midi-plan-format.md).
4. Run the chain once on the examples: `python scripts/numbered_to_ly.py assets/example-transcription.txt <work>/example.ly` and `python scripts/engrave.py <work>/example.ly <work>/example-v1`; `python scripts/midi_to_numbered.py render assets/example-satb.mid assets/example-plan.json <work>/example-score-v1` (and `lead`, `listen` the same way). Open the previews. A failure here is an equipment problem; fix it before touching the person's files.

The scripts are listed in [scripts/README.md](scripts/README.md).

## Step 4. Mise en place (safety baseline)

1. `python scripts/fingerprint.py create <sources folder> <work>/sources.sha256`, with the manifest outside the sources folder.
2. Create a working folder (for example `choir song work (copies - safe to delete)`) and an output folder next to it. Every later version gets a new folder.

## Step 5. Bring the source to numbers

Every output is made from numbers checked once. Take the branch for the source.

**A choir score in numbered notation**
1. `python scripts/proof_tiles.py <score image> <work>/tiles-<song>` cuts the score into magnified, overlapping tiles (3× by default; `--scale 4` or more when a number is under about 15 pixels tall). Read every tile, looking above and below each number for octave dots and under it for beams; read [references/reading-numbered-notation.md](references/reading-numbered-notation.md) first.
2. Type **as the score shows it** in the [transcription format](references/transcription-format.md): the tune with chords and words for a lead sheet; for a choir score or listening files, every voice in its own file.
3. `python scripts/numbered_to_ly.py <song>.txt <work>/<song>-v1.ly` checks each file: every bar adds up, every syllable has its note, every chord bar is full. **Fix each FAIL by re-reading the score at that bar**, never by adjusting numbers until they add up.
4. For the choir score or listening files: `python scripts/transcription_to_midi.py <work>/<song>-midi S=<song>-S.txt A=... T=... B=...` checks that all voices share key, meter and bar lengths, and writes a MIDI file and a plan (tune, chords, words, each voice's octave). Continue from the MIDI branch, step 2.

**A lead sheet in staff notation**
1. Read it at proofreading size as above, and type the tune, chords and words as numbers following [references/reading-a-lead-sheet.md](references/reading-a-lead-sheet.md).
2. Check it with `numbered_to_ly.py`, then `transcription_to_midi.py <work>/<song>-midi Melody=<song>.txt` and continue from the MIDI branch, step 2.

**A MIDI file**
1. `python scripts/midi_to_numbered.py draft <song>.mid <work>/<song>-plan.json` writes a starter plan: key, time, a guess at the voices, chord candidates per beat. Set `pickup_beats` (files made by notation software start at the pickup, so the bar lines fall wrong until it is set), each voice's track and `top`, `second` or `bottom` note, the `tune`, the words, and the person's edits ([references/midi-plan-format.md](references/midi-plan-format.md)).
2. `python scripts/midi_to_numbered.py table <song>.mid <plan>` prints every bar as numbers, voice by voice. Long tune notes and bass changes fall on beat 1 when the pickup is right. Each warning names notes no voice sings (octave doubling, or a missed voice) or a chord that disagrees with the voices.

## Step 6. Chords

Use the printed chords if the person chose them. Otherwise derive them from all voices, per half bar, following [references/chords-from-the-choir.md](references/chords-from-the-choir.md): name the colour chords that a chromatic note in the choir demands, and simplify only where the choir allows it. Resolve every candidate in a plan that starts with `?`; give the lead sheet its own simpler `lead_chords` when the choir score keeps a chord per beat.

## Step 7. Taste with the person (sample)

Make the first section of each chosen output and ask the person to check it against their source: octaves, words, voices, chords, and each edit. For the listening files, play the first phrase. Wait for the reply before the rest.

## Step 8. Make the outputs and proofread

Each command refuses a folder that already holds files and writes nothing until its checks pass: every number reads back as its note, every syllable has its note, the page holds the song.

| Output | From the typed tune (a score or lead sheet you read) | From a MIDI file and its plan |
|---|---|---|
| Lead sheet | `scripts/engrave.py <song>-v1.ly "<output>/<song> lead v1"` | `scripts/midi_to_numbered.py lead <song>.mid <plan> "<output>/<song> lead v1"` |
| Choir score | — | `scripts/midi_to_numbered.py render <song>.mid <plan> "<output>/<song> score v1"` |
| Listening files | the `.midi` LilyPond writes beside the lead sheet (tune and chords) | `scripts/midi_to_numbered.py listen <song>.mid <plan> "<output>/<song> listen v1"` |

Make the lead sheet from the typed tune whenever you typed one: it keeps the slurs, which a MIDI file does not carry. The choir score and the practice files come from the MIDI file and plan that `transcription_to_midi.py` wrote.

1. Any LilyPond warning fails the lead sheet; fix the cause.
2. **Proofread each page against the source, bar by bar:** pitch and octave of every note, accidentals and reminder naturals, rhythm, ties, words, chords, repeats and endings. The bar tables are the checklist. [references/writing-numbered-notation.md](references/writing-numbered-notation.md) explains the choir score's choices and an independent check through LilyPond.
3. Fit the lead sheet to one page following [references/engraving-with-lilypond.md](references/engraving-with-lilypond.md); the choir score fails rather than spill onto a second page (`bars_per_line`, `font_size`).
4. Listen to the full file once: wrong notes stand out by ear that the eye passes over.

## Step 9. Deliver, correct, report

1. Deliver the outputs. Name the colour chords, every edit, and any spot that is easy to misread or where the voice split was a judgement call. Repeats are played once, as written.
2. **When the person reports a wrong note:** fix it in the numbers (transcription or plan), then search the whole song (and the set) for the same figure and the same kind of mark, because a misreading repeats wherever its figure repeats. Make every affected output again in new folders (`v2`), and list every bar changed.
3. `python scripts/fingerprint.py verify <sources folder> <work>/sources.sha256` and report the result.
4. Report what was delivered where, what was checked and how, what was not checked, and the tested scope. List the working folders that are safe to delete; delete only with consent.
5. Close with a short self-assessment (see the repository discipline).
