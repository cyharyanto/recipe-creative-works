# Chords that represent the choir

A lead sheet's chords let a pianist (or guitarist) support the choir. They must agree with what the four voices sing, and be simple enough to play at sight.

## When the score prints chord symbols

Use them, and check each one against the voices on its beat. Move it to the beat where the voices change. Keep the printed spelling (for example `Bb/D` when the bass sings D).

## When it does not: derive them from the voices

1. **Work per half bar** (per beat where the harmony moves faster). List the pitches all four voices sing on the strong beat, with the bass note first.
2. **Name the triad** those pitches fill. Notes on weak beats and between chord tones are passing notes; ignore them.
3. **Use the bass for inversions** only where it moves by step and the inversion helps (`Bb/D` between `F` and `Eb`). Elsewhere a root-position chord is easier to play.
4. **Follow chromatic notes.** A raised or lowered number in any voice changes the chord:
   - raised 4 (in B flat: E natural) → the chord on 2 becomes a dominant seventh (C7) leading to 5 (F);
   - raised 5 (F sharp) → D7 leading to 6 (Gm);
   - raised 1 or 2 → a dominant leading to 2 or 3 minor;
   - lowered 7 (A flat) → a borrowed chord on flat 7 (A flat major).
   These chords carry the arrangement's colour. A plain diatonic chord in their place clashes with the singers.
5. **Unison and solo passages** give no harmony to derive. Choose chords that contain the held melody notes, prefer the simpler or the one the person asked for, and name the alternative in the sheet's notes. Example: a melody holding 4 after a bar on 5 fits IV (soft, a plagal return to 1) or V7 (4 is its seventh; a stronger pull back to 1). Both are right; the choice is the person's.
6. **Suspensions at cadences** (the voices hold a note over the chord change, then resolve): give the chord the voices resolve to, and let the choir sing the suspension.

## From a MIDI file, and the chord key

- `midi_to_numbered.py draft` names the chord all tracks sound on each beat (an accompaniment track included) and writes `?A|B` where two names fit or none does. Resolve each one with the steps above. When two names fit the same notes, prefer the one that says where the music goes: `A C E♭` over C in B flat is `Cm6` or `F7/C`; `F7/C` leads to B flat.
- `table`, `render` and `lead` warn when no voice sings a chord tone during the chord ("no voice sings D") or the voices sing a note outside the chord on its first beat. Each warning is a question: a missing fifth is normal, a missing third or a wrong bass is not. Settle or explain each one.
- The numbered score can keep a chord per beat; give the lead sheet its own `lead_chords`, per half bar and simplified for the player.
- The numbered score's **chord key** spells each chord in the score's own numbers, so singers and players see which notes belong to it: `F7/C` in B flat is `5 7 2 4, bass 2`.

## Make it playable

Offer the person these choices; their answers set the chart.

- **Simplify:** drop sevenths that no voice sings (`Cm7 F7` → `Cm F`), and passing chords shorter than a beat.
- **Keep the colour chords** listed in step 4, even in a simple chart. Name them in the sheet's notes ("C7 matches the alto's E natural").
- **Guitar:** keys with flats are awkward; suggest a capo with open shapes. With a capo on fret 3, each chord is played three semitones lower: B flat → G, E flat → C, F → D, Gm → Em, Cm → Am, Dm → Bm, C7 → A7, D7 → B7, A flat → F.
- **Transposing** the whole sheet for the singers or the player is a change to the music: do it only on request, and label the new key.
