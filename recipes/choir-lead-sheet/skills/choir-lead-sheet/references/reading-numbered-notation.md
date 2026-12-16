# Reading numbered notation

Numbered notation (also called cipher notation, *not angka* in Indonesia, *jianpu* in China) writes each note as a scale number: `1` is the key note named at the top (`1 = Bes` means 1 is B flat), and `1 2 3 4 5 6 7` climb the major scale. Choirs in Indonesia, China and elsewhere sing from it. Everything that matters for pitch and rhythm sits in small marks around the numbers, so reading it is mostly a matter of seeing those marks.

## The marks

| Mark | Meaning |
|---|---|
| Dot **above** a number | One octave higher (two dots: two octaves) |
| Dot **below** a number | One octave lower |
| No dot | The middle octave, the one that contains the unmarked `1` |
| One line over (or under) a group | Each note in it lasts half a beat |
| Two lines | A quarter of a beat |
| A dot standing on the beat after a note | Hold the note one more beat |
| A dot inside a lined group | Hold the previous note for that group's value |
| A dot that opens a phrase (`· 1 2` at the start or after a repeat) | A rest |
| `0` | A rest |
| A slash through a number | Raised or lowered a semitone (see below) |
| An arc joining equal numbers | A tie: one held note |
| An arc joining different numbers | A slur: one syllable over several notes |
| ①, ② over a passage | First and second ending of a repeat |

## What goes wrong, and how to catch it

These errors came up in real transcriptions. Each one has a control.

### Octave dots disappear at screen size

A dot above `1` is two or three pixels on a phone photo or a web scan. At normal zoom, `1` and `1̇` look the same, and a dot can also merge with a line of the group above it. In one run, four bars with the same figure (`3 1̇ 1̇`, where the first `3` had **no** dot) were all read as high, and a `1 1̇ 7 1̇` figure was read as `1̇ 1̇ 7 1̇`.

**Control:** read every bar from magnified tiles (`scripts/proof_tiles.py`, at least 3×), and look *above and below* each number. Crop with room above the numbers: a tile cut at the top of the digits hides exactly the dots you are looking for. Treat a jump of more than a sixth inside a beat as a question for the tile, not a fact.

### A figure that repeats repeats its error

Songs reuse figures: the same rhythm and contour on "do-sa-ku", "ha-ti-ku", "ha-ti-ku". A misreading in one is usually in all of them.

**Control:** when you or the person find an error, search the whole transcription for the same figure and check every occurrence in the tiles before delivering the fix.

### Beams decide the rhythm

`3 5 5` can be one beat (eighth and two sixteenths) or three. Only the lines say which. Groups that look alike in a small image (`5 . 3` as a dotted rhythm against `5` plus `· 3`) differ in which numbers the second line covers.

**Control:** type each group exactly as the lines show (`5_ .__ 3__`), and let the converter add up the bar. A bar that does not add up is a misread line.

### Slashed numbers

A slash through a number raises or lowers it a semitone. Scores differ in how they draw the two, so confirm each one against the harmony: a raised `4` in the alto before a cadence on `5` makes the chord on `2` a dominant seventh (in B flat: C7, with E natural); a raised `5` in the bass makes the chord on `3` major (in B flat: D7, with F sharp). Write the accidental as `#` or `b` in the transcription.

An accidental lasts to the bar line. Readers used to numbered notation, where a slash affects only its own number, can carry the sharp into the next bar by mistake; the sheet prints a reminder natural there.

### Which voice carries the tune

The melody is not always the top line. In the scores this recipe was built on:

- a verse was sung by the women in unison, then repeated in four parts;
- the men carried a verse while the women hummed "Huu" above;
- the refrain tune sat in the alto and bass, with a counter-melody (descant) in soprano and tenor;
- tenor and bass were written at the women's octave and sung an octave lower.

**Control:** before transcribing, mark for each section which line holds the words everyone knows. When a melody-only page exists (many hymnals print one), it settles the question.

### Lyrics alignment

Count syllables against sung notes bar by bar. Tied notes take no new syllable; notes under a slur share one. A linking arc under two vowels in the words (for example "se-tia", where "tia" is one syllable) is an elision, not a slur. A syllable sung on a tied note belongs to the bar where the note starts.

**Control:** put `|` in the lyrics where the score's bar lines fall; the converter reports any bar that does not match.

### Printed chord symbols

Some scores print chord symbols. They are a strong lead, placed only roughly over the beats. Check each one against the voices at that beat, and place it on the beat where the voices change.
