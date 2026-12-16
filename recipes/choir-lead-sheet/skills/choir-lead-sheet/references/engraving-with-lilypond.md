# Engraving with LilyPond

[LilyPond](https://lilypond.org) turns a text file into printed music. It is free, runs on Windows, macOS and Linux, and its output is publication quality. `scripts/numbered_to_ly.py` writes the LilyPond file for you; this page is for checking it and changing it by hand.

Read the manual for the installed version first: `lilypond --version`, then the [Notation Reference](https://lilypond.org/doc/v2.24/Documentation/notation/) for that version. Tested here: LilyPond 2.24.3 on Ubuntu 24.04.

## Choices that prevent errors

| Choice | Why |
|---|---|
| **Absolute pitches** (`bes'`, `c''`), never `\relative` | In `\relative` mode, each note's octave depends on the one before, so one wrong mark moves every later note. Absolute pitches keep an octave error local and easy to see. |
| `\accidentalStyle modern` | Prints a reminder natural in the bar after an accidental. Readers used to numbered notation otherwise carry a sharp past the bar line. |
| Bar checks (`|`) at every bar | LilyPond warns when a bar does not add up; `scripts/engrave.py` treats any warning as a failure. |
| Ties at the middle of an even-meter bar (4/4, 6/8) for off-beat notes | Keeps beat 3 visible. The converter does this. |
| `\partial` for a pickup; `Timing.measureLength` for a short last bar | The bar numbers and bar lines stay right. |
| Lyric `_` for a note a stanza skips | Keeps each stanza aligned through first and second endings. |

## One page

A lead sheet works best on one page, so the player never turns. In order of preference:

1. Let LilyPond space it, and look.
2. Reduce `#(set-global-staff-size 19)` to 18 or 17.
3. Reduce `system-system-spacing.basic-distance` in `\paper`.
4. Shorten the notes for the player at the bottom.

Check the page count after each change (`engrave.py` reports it).

## Proving a change kept the music

When you rewrite a sheet (a new layout, a new converter version, a hand edit), compare the sound, which does not depend on layout. Add `\midi { }` next to `\layout` in a copy, engrave both versions, and compare the note events (onset, pitch, length), for example with the Python package `mido`. Zero differences means the same music, whatever the layout. This was how the converter was checked against hand-made sheets for three songs.

## Repeats

The converter prints repeat signs and endings where the score has them (`\bar ".|:"`, `\bar ":|."`, `Score.repeatCommands` for the brackets). That reproduces the score's layout, including a repeat sign in the middle of a bar before a pickup. In MIDI the music plays straight through as written, without the repeat.
