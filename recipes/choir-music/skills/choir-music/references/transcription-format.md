# Transcription format

`scripts/numbered_to_ly.py` reads a plain-text transcription and writes a LilyPond lead sheet. You type the score **exactly as it looks**: each number with its dots and underlines, each continuation dot, each bar line. The script does the arithmetic and refuses to write anything until every bar adds up and every syllable has a note.

Typing what you see, rather than translating as you go, keeps two jobs apart: reading (your eyes) and converting (the script). Most errors in a manual conversion are octave and rhythm slips that the script cannot make.

## A complete file

```
title: Morning Light            % header fields; "%" starts a comment
key: D                          % the score's "1 = ..." (D, Bb, Bes, Es, F#, Fis ...)
time: 4/4
tempo: 76                       % optional
melody:
5_ 6_ | 1' 7_ 6_ 5 3 | 4 ._ 3_ 2 0_ 5_ |
chords:
- | D | G*2 A*2 |
lyrics 1:
Morn -- ing | light up -- on the hill, | wa -- ters run -- ning |
```

`assets/example-transcription.txt` is a full eight-bar example.

## Header fields

| Field | Meaning |
|---|---|
| `key` | The score's `1 = ...`. Dutch-style names (Bes, Es, As, Fis) work too. |
| `one` | Optional. The pitch of an unmarked `1`, in LilyPond spelling (for example `bes`, `c'`, `g'`). Default: the key note between the G below middle C and the F sharp above it. Set it when the melody sits an octave too low or high. |
| `time` | Time signature, for example `4/4`, `3/4`, `6/8`. An unmarked number lasts one beat of the bottom number. |
| `title`, `subtitle`, `poet`, `composer`, `arranger`, `tempo` | Printed on the sheet. |

## Melody tokens

| You see | You type | Meaning |
|---|---|---|
| `5` | `5` | One beat |
| `5` with one line (over or under) | `5_` | Half a beat |
| `5` with two lines | `5__` | Quarter of a beat |
| A dot after a number, `5 .` | `5 .` | Hold one more beat |
| A dot inside a beamed group | `._` or `.__` | Hold for that group's value |
| Dot above, `5̇` | `5'` | One octave up (`5''` for two) |
| Dot below, `5̣` | `5,` | One octave down (`5,,` for two) |
| Slashed number, raised | `#4` | Raised a semitone |
| Slashed number, lowered | `b7` | Lowered a semitone |
| `0` | `0`, `0_` ... | Rest |
| Tie between equal numbers, `1‿1` | `1'_~ 1'` | The second note is held, not sung again |
| Slur between different numbers | `(5__ 4__)` | One syllable over both notes |
| A `3` over three numbers (a triplet) | `3{ 5_ 6_ 7_ }` | Three notes in the time of two; type each number with its own lines |
| Pause sign (fermata) over a number or rest | `5^`, `0^` | Held longer than written; `^` goes after the lines, before `~` or `)`: `5_^~` |
| Bar lines | `|`, `||`, `|:`, `:|`, `:|:`, `|.` | Bar line, double, repeats, final |
| Volta brackets ① ② | `[1`, `[2`, `]` | First and second ending; `]` closes |
| A section name | `@"Reff"` | Printed above the bar |
| Text above a note | `^"Men (women: Huu…)"` | Printed above the next note |

Rules the script applies:

- Each bar must fill the time signature. Only the first bar (a pickup) and the last may be shorter. A repeat sign may sit inside a bar, as scores often put it before a pickup; the bar still has to add up. A `|:` right after an opening pickup (`5 |: 1 2 3 4 |`) ends the pickup bar.
- A dot that opens a phrase (at the very start, or right after a repeat sign) is a rest, as in the score's `· 1 2` pickup.
- A held note carries over a bar line as a tie.
- A triplet opens with `3{` and closes with `}` in the same bar, and holds three equal notes' worth (`3{ 5_ 6_ 7_ }`, or `3{ 5 6_ }`). A dot inside it holds a note of that triplet; to hold a note across the triplet's edge, type the number again and tie it (`~`).
- The listening MIDI file plays a triplet in time and a paused note at its written length.
- A `#` or `b` raises or lowers only the number it is typed on; type it again on each slashed number the score shows. On the staff, LilyPond prints accidentals by staff rules and adds a reminder natural after an altered bar.
- In meters with an even number of beats (4/4, 6/8, 12/8), a note that starts off the beat and runs over the middle of the bar is tied there, so beat 3 stays visible. The sound is unchanged. Notes inside a triplet stay whole.

## Chords

One bar of chords per melody bar, separated by `|`. Chords in a bar share its length equally; `*beats` sets a length (`Am*1 Am/G*1 D*2`). `-` is "no chord" (use it for a pickup).

Known qualities: major (none), `m`, `7`, `m7`, `maj7`, `dim`, `dim7`, `m7b5`, `aug`, `sus4`, `sus2`, `7sus4`, `6`, `m6`, `9`, `add9`, `m9`; slash chords such as `Bb/D`.

## Lyrics

One block per stanza: `lyrics 1:`, `lyrics 2:` ... In LilyPond lyric syntax: syllables separated by spaces, `--` between syllables of one word, `"'tuk"` in quotes when a syllable starts with an apostrophe, `_` for a note this stanza does not sing (for example the other stanza's ending). Put `|` where the score's bar lines fall: the script then checks every bar, so one missing syllable is caught in its own bar instead of shifting every word after it.

A stanza may stop early (a second stanza that ends at the repeat). Words for the rest of the song go on the stanza that sings them, usually stanza 1, with `_` over the notes it skips.

## Notes

A `notes:` block adds short lines for the player at the bottom of the page. Put it last: every line after `notes:` is kept as typed, including `%` and lines that look like headers.

## What the script prints

A table with one row per bar: beats, sung notes, syllables per stanza, chords. Read it against the score: it shows every bar's arithmetic at a glance. Any `FAIL` line names the bar and what does not add up; the fix is a re-read of that bar in the score, never a change just to make the numbers agree.
