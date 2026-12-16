# Worked example: four choir scores to piano lead sheets

This summarises a real run: four church songs, scored for choir (SATB: soprano, alto, tenor, bass) in numbered notation, photographed or downloaded as images, turned into one-page piano lead sheets. The songs and scores stay with their owners; only the method and what was learned are here. The synthetic tune in `assets/example-transcription.txt` shows the same steps on material anyone can use.

## The material

- Four scores, from phone photos and web images, 768 to 1187 pixels wide: small enough that octave dots are two or three pixels.
- Keys B flat and C, 4/4, one or two stanzas, refrains, first and second endings.
- Two scores printed chord symbols; two did not.
- The melody moved between voices: women in unison, men alone with the women humming, a refrain tune in alto and bass with a descant above.

## The run

1. **Quick look and intake.** The person wanted chords that are "easy to play yet correctly represent the choir", then a piano lead sheet as a PDF.
2. **Chords first, as a chart in the chat**, derived from the four voices per half bar, with the colour chords named (C7 from the alto's E natural, A flat from the alto and bass). The person approved the approach.
3. **Lead sheets.** Each score was read, transcribed and engraved with LilyPond (2.24.3, Ubuntu 24.04), one page each, in a new folder per song.
4. **Corrections from the person, in rehearsal.** These found what the reading missed:

| Reported | Cause | Fix that became a control |
|---|---|---|
| A three-note phrase should start on the low tonic, not the high one | An undotted `1` beside a dotted `1̇` was read as high at screen size | Read every bar from magnified tiles, looking above and below each number |
| The same mistake in a second song, then a third phrase in it | The figure `3 1̇ 1̇` (undotted 3) was read with a dot | After any fix, check every place the same figure recurs (four bars in that song) |
| A rhythm in one bar was wrong (found during the sweep) | Beam lines read from a low-resolution image | Type beams as seen; the converter adds up every bar |
| Only the first F in a bar is sharp; the next F is plain | The F was already plain (an accidental ends at the bar line), but nothing reminded the reader | Reminder naturals printed automatically in the bar after an accidental |

5. **The method was then made repeatable:** the transcription format and converter, proofreading tiles, and an engraving step that refuses warnings. The converter's output was compared with the hand-corrected sheets of three songs as MIDI note events (onset, pitch, length): 116, 93 and 130 melody notes, zero differences.

## What a good result looks like

- One page per song: melody, chords above, every stanza's words under the notes.
- Every octave and accidental matches the score, checked from magnified tiles.
- Every bar adds up; every syllable has its note.
- The chords agree with the choir, including its chromatic colour, and are playable at sight.
- Notes for the player name the colour chords and anything easy to misread.
- Each correction is a new version next to the previous one.
