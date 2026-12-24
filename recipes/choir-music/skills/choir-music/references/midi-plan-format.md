# The plan

`scripts/midi_to_numbered.py` reads a JSON plan that says how to turn the MIDI into a choir score, a lead sheet and listening files. `draft` writes a starter from a MIDI file; `transcription_to_midi.py` writes a complete one from typed transcriptions. You edit it with the person's answers. `assets/example-plan.json` is a complete example.

```json
{
 "title": "Evening Hymn",
 "key": "F",
 "time": "3/4",
 "pickup_beats": 1,
 "voices": [
  {"name": "S", "track": 1, "pick": "top"},
  {"name": "A", "track": 1, "pick": "second"},
  {"name": "T", "track": 1, "pick": "bottom"},
  {"name": "B", "track": 2, "pick": "top"}
 ],
 "chords": {"0:3": "F", "1:1": "Bb", "1:3": "C"},
 "notes": ["G7 (bar 2) matches the tenor's raised 4."]
}
```

## Positions

A position is `"bar:beat"`. With a pickup, the pickup bar is bar 0 and the first full bar is bar 1, as printed scores number them; without one, the first bar is bar 1. (`numbered_to_ly.py`'s bar table counts a pickup as bar 1, so its bar numbers are one higher.)

## Fields

| Field | Meaning |
|---|---|
| `key` | The `1 =` note: `Bb`, `F#`, `C` ... |
| `time` | `3/4`, `4/4`, `6/8` ... An unmarked number lasts one beat of the bottom number (in 6/8, an eighth). |
| `pickup_beats` | Beats before the first full bar. The MIDI's first moment is the start of the pickup. |
| `one` | Optional: the MIDI note of the unmarked `1` (58 = B flat below middle C). Default: the key note between the G below middle C and the F sharp above it, as `numbered_to_ly.py` uses. |
| `voices` | In print order. `track` (and optionally `channel`) say where the notes are; `pick` is `all` (the track is one line), `top`, `second` or `bottom` (one line from a track that plays several at once). A voice may set its own `one`, for books that write tenor or bass in another octave. |
| `chords` | Position → chord name. A chord lasts until the next. Qualities: major (none), `m`, `7`, `m7`, `maj7`, `dim`, `dim7`, `m7b5`, `aug`, `sus4`, `sus2`, `7sus4`, `6`, `m6`, `add9`; slash bass like `Bb/D`. A chord starts on a beat. A `-` in a typed transcription's chords continues the chord before it: the plan has no "no chord" yet. A name starting with `?` is an unresolved candidate from `draft`; `table` and `render` refuse it. |
| `hold_through_rests` | Voices (for example `["A", "T", "B"]`) whose rests inside a bar are filled by holding the previous note, only while the chord does not change. Printed in the notes. |
| `octave` | Moves a passage: `{"voice": "B", "from": "8:3", "to": "11:3", "shift": 12}` raises every note of B that starts from bar 8 beat 3 to bar 11 beat 3. Printed in the notes. |
| `hold_mark` | `dot` (not angka, default) or `dash` (jianpu) for a beat that holds the note. |
| `paper` | `A4` (default) or `Letter`. |
| `bars_per_line`, `font_size` | Layout: 12.5 points by default. Without `bars_per_line`, `render` puts up to 4 bars on a line, fewer where the words need room. Beats widen where words, notes or chords need it, and a lone last bar joins the line before. `render` fails when the song does not fit on one page; change these. |
| `title`, `subtitle`, `composer`, `poet`, `arranger`, `tempo` | Printed in the header of the choir score; `tempo` is text such as `Majestically, ♩ = 100`. |
| `bpm` | Beats per minute for the lead sheet and the listening files, in quarter notes. Default: the MIDI tempo (listening files: 90 when the MIDI has none). |
| `tune` | The voice that carries the melody (default: the first). The lead sheet shows it, and the words sit under it. |
| `lyrics` | Stanza number → words in the transcription format's lyric syntax: `--` between syllables of a word, `_` for a note this stanza does not sing, `\|` at bar lines so each bar is checked. Printed under the tune on both sheets. |
| `lead_chords` | Chords for the lead sheet when they should be simpler than the choir score's (for example one per bar instead of one per beat). Default: `chords`. |
| `lead_subtitle`, `lead_notes` | The lead sheet's subtitle (default `Lead Sheet (Piano)`) and its notes. Editorial changes to the tune are added to the notes. |
| `notes` | Lines printed at the bottom, after the reading guide and the editorial changes. |
| `font` | Optional path to a TrueType font with ♭ and ♯ (DejaVu Sans is found on most Linux systems; without one, `b` and `#` are printed). |
