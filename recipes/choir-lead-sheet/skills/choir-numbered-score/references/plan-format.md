# The plan

`scripts/midi_to_numbered.py` reads a JSON plan that says how to turn the MIDI into a score. `draft` writes a starter; you edit it with the person's answers. `assets/example-plan.json` is a complete example.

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

A position is `"bar:beat"`. With a pickup, the pickup bar is bar 0 and the first full bar is bar 1, as printed scores number them; without one, the first bar is bar 1.

## Fields

| Field | Meaning |
|---|---|
| `key` | The `1 =` note: `Bb`, `F#`, `C` ... |
| `time` | `3/4`, `4/4`, `6/8` ... An unmarked number lasts one beat of the bottom number (in 6/8, an eighth). |
| `pickup_beats` | Beats before the first full bar. The MIDI's first moment is the start of the pickup. |
| `one` | Optional: the MIDI note of the unmarked `1` (58 = B flat below middle C). Default: the key note between the G below middle C and the F sharp above it, as in the choir-lead-sheet skill. |
| `voices` | In print order. `track` (and optionally `channel`) say where the notes are; `pick` is `all` (the track is one line), `top`, `second` or `bottom` (one line from a track that plays several at once). A voice may set its own `one`, for books that write tenor or bass in another octave. |
| `chords` | Position → chord name. A chord lasts until the next. Qualities: major (none), `m`, `7`, `m7`, `maj7`, `dim`, `dim7`, `m7b5`, `aug`, `sus4`, `sus2`, `7sus4`, `6`, `m6`, `add9`; slash bass like `Bb/D`. A name starting with `?` is an unresolved candidate from `draft`; `table` and `render` refuse it. |
| `hold_through_rests` | Voices (for example `["A", "T", "B"]`) whose rests inside a bar are filled by holding the previous note, only while the chord does not change. Printed in the notes. |
| `octave` | Moves a passage: `{"voice": "B", "from": "8:3", "to": "11:3", "shift": 12}` raises every note of B that starts from bar 8 beat 3 to bar 11 beat 3. Printed in the notes. |
| `hold_mark` | `dot` (not angka, default) or `dash` (jianpu) for a beat that holds the note. |
| `paper` | `A4` (default) or `Letter`. |
| `bars_per_line`, `font_size` | Layout: 4 bars and 12.5 points by default. `render` fails when the song does not fit on one page; change these. |
| `title`, `subtitle`, `composer`, `arranger`, `tempo` | Printed in the header. |
| `notes` | Lines printed at the bottom, after the reading guide and the editorial changes. |
| `font` | Optional path to a TrueType font with ♭ and ♯ (DejaVu Sans is found on most Linux systems; without one, `b` and `#` are printed). |
