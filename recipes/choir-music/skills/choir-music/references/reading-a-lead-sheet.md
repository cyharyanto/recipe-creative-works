# Reading a lead sheet into numbers

A lead sheet in staff notation becomes numbers by naming each note's scale degree in the key. Type the result in the [transcription format](transcription-format.md); `numbered_to_ly.py` then checks every bar, and `transcription_to_midi.py` turns it into the MIDI file and plan that make the other forms.

## Key and the unmarked 1

1. Read the key signature and confirm it with the last melody note and the last chord: a song in a major key nearly always ends on `1` over the key chord. A song that ends on `6` over a minor chord is in the relative minor; write it with the major key's `1 =` (A minor as `1 = C`), as numbered scores do.
2. The unmarked `1` is the key note between the G below middle C and the F sharp above it (for B flat: the B flat below middle C). A note an octave above that range gets `'`, an octave below gets `,`. Most melodies sit between `5,` and `3'`.

## Notes

| Staff | Numbers |
|---|---|
| A note on the scale | its degree, `1` to `7` |
| A sharp or natural that raises a scale note | `#1`, `#2`, `#4`, `#5` |
| A flat or natural that lowers a scale note | `b3`, `b7` (and `b6`, `b2` when the music needs them) |
| Quarter note in 3/4 or 4/4 | one beat: `5` |
| Half note | `5 .` (dotted half: `5 . .`) |
| Eighths | `5_ 6_`; sixteenths `5__` |
| Dotted quarter and eighth | `5 ._ 6_` |
| Tie | hold whole beats with `.`, also across a bar line (`5 \| . 3 4`); a tie inside a beamed group is `5_~ 5_` |
| Rest | `0` (half beat `0_`) |

An accidental lasts to the bar line on the staff, so a second `F♯` in the same bar is easy to miss: write `#4` at every note. A natural that cancels the key signature is still a raised or lowered degree.

## Chords and words

- Copy each chord symbol at the beat it stands over: `F*3 | Bb*2 C*1 |`. A chord placed between beats goes to the nearer beat; say so in the report.
- Type each stanza as its own `lyrics N:` block. A melisma (one syllable over several notes, a slur on the staff) is typed as a slur, `(5_ 4_)`, and takes one syllable.

## Check before going on

`numbered_to_ly.py` checks the arithmetic; it cannot see a wrong degree. Read the engraved lead sheet it makes against the source, bar by bar, before making the choir score or listening files from it. A lead sheet carries one voice: a choir score made from it has the tune with chords and words, and alto, tenor and bass lines only when the person asks for an arrangement, labelled as such.
