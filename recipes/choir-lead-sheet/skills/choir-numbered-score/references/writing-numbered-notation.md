# Writing numbered notation

The choir-lead-sheet skill reads numbered notation; this skill writes it. The marks are the same (see that skill's `reading-numbered-notation.md` when it is installed): `1` to `7` climb the major scale from the `1 =` note, dots above and below move an octave, underlines halve the length, `0` is a rest.

## Choices the person makes

| Choice | Options | Default here |
|---|---|---|
| Holding a beat | A dot (`5 . .`, Indonesian not angka) or a dash (`5 - -`, Chinese jianpu) | Dot |
| The unmarked octave | The octave that holds most of the melody | The key note between G below middle C and F sharp above it |
| Tenor and bass | At sounding pitch with dots below, or in their own octave (`one` per voice) | Sounding pitch, one octave for all voices |
| Raised and lowered notes | `♯4`, `♭7` beside the number (some books slash the number) | Raised 1, 2, 4, 5; lowered 3, 7 |

Say the chosen reading in the sheet's notes; the script prints a reading guide from the plan.

## How the script writes rhythm

- **Each beat is a group.** Notes shorter than a beat share an underline across their beat, never across a beat boundary, so the singer can see each beat.
- **Lengths are split into halves and quarters of the beat**, aligned to the beat: a dotted eighth and a sixteenth is `5_ .__ 3__`, a dotted quarter then an eighth is `5 ._ 3_`.
- **A held note across a bar line** continues with a dot (or dash) at the start of the next bar, as numbered scores write it.
- **Rests** are `0`, one per piece of the beat.

These are the same tokens as the choir-lead-sheet transcription format, so every voice the script writes can be read back by that skill's converter.

## Proving the numbers

`render` and `table` read every voice back from its own numbers and compare with the MIDI notes: onset, length and pitch must all match, or nothing is written. That proves the octave dots, accidentals and underlines.

For a second, independent check (it was used on the worked example), give each `<title>-<voice>.txt` from the output folder to the choir-lead-sheet converter, add `\midi { }` to a copy of the LilyPond file, engrave it, and compare its notes with the voice in the MIDI (for example with `mido`). Zero differences means two different programs read the numbers the same way.
