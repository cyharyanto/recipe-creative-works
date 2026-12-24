# Reading a MIDI file

A MIDI file stores notes as events: which key, when it starts, when it stops, on which track and channel. It holds no bar lines as printed, no voice names, no lyrics as a rule, and no octave dots: everything a numbered score shows has to be decided from those events. This page lists what the events hide and how to catch each.

## What a MIDI file can tell you

| You need | Where it is | How far to trust it |
|---|---|---|
| Key | `key_signature` event | A lead; check it against the melody's last note and the bass's cadences |
| Meter | `time_signature` event | Usually right; the bar lines still depend on the pickup |
| Bar lines | Nowhere directly | Set by the meter and `pickup_beats` |
| Voices | Tracks and channels | Separate tracks per voice are easy; a piano reduction puts several voices on one track |
| Words | Rarely, as `lyrics` events | Usually absent |

## What goes wrong, and how to catch it

### The pickup moves every bar line

A file exported from notation software (LilyPond always does this) starts at the first note, so a one-beat pickup puts every bar line one beat early. The melody then has its long notes on beat 3, and the bass changes on weak beats.

**Control:** set `pickup_beats` in the plan, then read the bar table: long melody notes and bass changes should fall on beat 1. A familiar tune settles it at once (Thaxted: "I vow" is the pickup).

### One track, several voices

Hymn MIDI files are often a piano reduction: soprano, alto and tenor as chords in one track, bass in another. The voices cross, merge into unison, and drop out where the arranger thinned the texture.

**Control:** take `top`, `second` and `bottom` from the chord track. Where only two notes sound, `second` and `bottom` sing the same note (unison); where only the melody sounds, the others rest. Read the warning that counts notes no voice sings: with four or more notes at once, a voice is missing.

### The bass doubled in octaves

Organ and piano reductions double the bass at the octave below. A choir sings one of the two notes.

**Control:** pick `top` in the bass track; the warning then reports the doubled notes as "an octave from a sung note". Where the upper note is still below the singers' range (lower than about E2), offer to raise the passage (`octave` in the plan), and print that on the sheet.

### Inner voices fall silent

Reductions often leave the inner voices out on a weak beat while the melody moves, which reads on the page as a rest the choir would not sing.

**Control:** offer `hold_through_rests`; it holds the previous note only within the bar and only while the chord does not change, and the sheet says so.

### Accompaniment tracks

An extra track of repeated chords (strings, organ) is harmony, not a voice. It is useful for naming chords and misleading as a part.

**Control:** leave it out of the voices; `draft` still uses every track to suggest chords.

### Rhythms that numbers cannot underline

Triplets, swing and played (not quantised) recordings give lengths that are not halves or quarters of a beat.

**Control:** the script refuses such a bar and names it. Use a quantised file, or ask the person how the score writes that bar; a triplet can then be typed in the [transcription format](transcription-format.md).
