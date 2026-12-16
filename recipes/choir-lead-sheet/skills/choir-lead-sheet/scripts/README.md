# Scripts for the worked example

Helpers for the recipe. They are example mechanisms: use them, adapt them, or replace them with your own tools. **Try each on the example (`assets/example-transcription.txt`) before relying on it.**

| Script | Outcome it serves | Notes |
|---|---|---|
| `fingerprint.py` | O1 score files untouched, provably | `create` before work, `verify` at the end; manifest kept outside the score's folder |
| `proof_tiles.py` | O2 every note as the score shows it | Magnified, overlapping tiles of a score image for reading octave dots and beams |
| `numbered_to_ly.py` | O2 every bar adds up, O3 words fit | Transcription (typed as seen) to LilyPond; refuses to write until every bar, syllable and chord adds up; prints a bar-by-bar table |
| `engrave.py` | O5 a readable sheet, O6 versions kept | LilyPond to PDF and previews in a new folder; any LilyPond warning is a failure |

## Requirements

- Python 3.10+ with `Pillow` (`pip install -r requirements.txt`, in a virtual environment).
- [LilyPond](https://lilypond.org/download.html) 2.24 or newer for `engrave.py`; `pdftoppm` (poppler-utils) for page previews. Tested: LilyPond 2.24.3 and poppler-utils on Ubuntu 24.04. Windows and macOS are untested.

## A typical sequence

Run it from a working folder outside this repository, so the person's scores and sheets never land here.

```bash
python fingerprint.py create "<scores folder>" scores.sha256
python proof_tiles.py "<scores folder>/song.png" tiles-song             # read every tile
# type the transcription as seen: song.txt (see references/transcription-format.md)
python numbered_to_ly.py song.txt song-v1.ly                            # fix every FAIL by re-reading the score
python engrave.py song-v1.ly "song v1"                                  # look at the preview
# corrections: copy song.txt, fix, convert to song-v2.ly, engrave to "song v2"
python fingerprint.py verify "<scores folder>" scores.sha256
```
