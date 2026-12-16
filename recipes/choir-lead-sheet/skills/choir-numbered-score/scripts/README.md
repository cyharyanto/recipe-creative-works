# Scripts for the worked example

Helpers for the recipe. They are example mechanisms: use them, adapt them, or replace them with your own tools. **Try each on the example (`assets/example-satb.mid` with `assets/example-plan.json`) before relying on it.**

| Script | Outcome it serves | Notes |
|---|---|---|
| `fingerprint.py` | O1 source files untouched, provably | `create` before work, `verify` at the end; manifest kept outside the source folder |
| `midi_to_numbered.py` | O2 every number is the MIDI note, O3 the right voices, O4 chords, O5 one page | `inspect`, `draft` (a starter plan), `table` (every bar as numbers, with checks), `render` (PDF, preview, bar table and one transcription per voice in a new folder); refuses to write until every voice reads back as its MIDI notes |

## Requirements

- Python 3.10+ with `mido` and `reportlab` (`pip install -r requirements.txt`, in a virtual environment).
- `pdftoppm` (poppler-utils) for page previews; a TrueType font with ♭ and ♯ (DejaVu Sans is found automatically on most Linux systems).
- Tested: Ubuntu 24.04, Python 3.13, mido 1.3.3, reportlab 5.0. Windows and macOS are untested.

## A typical sequence

Run it from a working folder outside this repository, so the person's files and sheets never land here.

```bash
python fingerprint.py create "<MIDI folder>" sources.sha256
python midi_to_numbered.py inspect "<MIDI folder>/song.mid"
python midi_to_numbered.py draft "<MIDI folder>/song.mid" song-plan.json   # set pickup, voices, chords
python midi_to_numbered.py table "<MIDI folder>/song.mid" song-plan.json   # show the person a sample
python midi_to_numbered.py render "<MIDI folder>/song.mid" song-plan.json "song v1"
# changes: copy the plan, edit, render to "song v2"
python fingerprint.py verify "<MIDI folder>" sources.sha256
```
