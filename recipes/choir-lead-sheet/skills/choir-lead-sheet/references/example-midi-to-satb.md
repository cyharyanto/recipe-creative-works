# Worked example: a hymn MIDI to a choir score, a lead sheet and listening files

This summarises a real run: the hymn tune *Thaxted* by Gustav Holst (from *Jupiter*; sung as "I Vow to Thee, My Country"), from a MIDI file a person supplied, made by LilyPond from a piano arrangement. The file stays with them; only the method and what was learned are here. `assets/example-satb.mid` with `assets/example-plan.json` shows the same steps on material anyone can use.

## The material

- Three tracks: an upper staff (soprano, alto and tenor as chords, up to three notes at once), a lower staff (the bass doubled in octaves, down to C1), and an accompaniment of repeated chords.
- Key B flat, 3/4, a one-beat pickup, 24 bars, no words.

## The run

1. **Asked for:** numbered notation, SATB, one page, with chords and a chord key, as a PDF.
2. **Bars.** The file starts at the pickup ("I vow"), so the first reading put every bar line a beat early. With one pickup beat the melody's long notes fell on beat 1.
3. **Voices.** Soprano: the top note of the upper staff. Alto and tenor: its second and lowest notes, in unison where only two sounded. Bass: the upper note of each octave pair.
4. **Choices printed on the sheet.** The inner voices and the bass fell silent on beat 2 of many bars while the melody moved; they now hold the previous note where the chord stays the same. Where the chord changed, the rest stayed (two bars).
5. **Chords** per beat from all three tracks, the accompaniment included; `F7/C` was chosen over `Cm6` for the same three notes because it leads to B flat.
6. **Correction after delivery.** The person chose to raise the low bass passages an octave (bars 8–11 and 17–21; the lowest note had been C2). The plan changed, and a new version was rendered beside the old one. Bar 16 and the first beat of bar 17 stayed low, so the bass leaps a sixth inside bar 17 instead of a seventh across the bar line.
7. **Proof.** Every voice read back as its MIDI notes (89, 50, 50 and 55 notes). Independently, each voice's transcription went through `numbered_to_ly.py` and LilyPond 2.24.3 to MIDI: all four identical to the source voices.
8. **Lead sheet.** `lead` engraved the soprano with the chords on one page. A chord on every beat crowded the staff, which is why the plan can give the lead sheet its own simpler `lead_chords`.
9. **Listening files.** `listen` wrote the whole choir with a piano playing the chords, and one practice file per voice with that voice loud and centred. They play the notes as the score prints them, the raised bass included.
10. **Round trip.** The four voice transcriptions went back through `transcription_to_midi.py` into a new MIDI file and plan; its bar table, chords included, was identical to the first.

## What a good result looks like

- One page each: the choir score with four voices aligned beat by beat, chords above, a chord key and a reading guide below; the lead sheet with tune, chords and words.
- Listening files that sound as the score reads.
- Every octave dot and underline matches the MIDI, proven by reading back.
- Every editorial change is listed on the sheet, in words a singer understands.
- Each correction is a new version next to the previous one.
