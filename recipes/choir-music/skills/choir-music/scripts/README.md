# Scripts for the worked example

Helpers for the recipe. They are example mechanisms: use them, adapt them, or replace them with your own tools. **Try each on the examples (`assets/example-transcription.txt`, `assets/example-satb.mid` with `assets/example-plan.json`) before relying on it.**

| Script | Outcome it serves | Notes |
|---|---|---|
| `fingerprint.py` | O1 source files untouched, provably | `create` before work, `verify` at the end; manifest kept outside the sources folder |
| `proof_tiles.py` | O2 every note as the score shows it | Magnified, overlapping tiles of a score image for reading octave dots and beams |
| `numbered_to_ly.py` | O2 every bar adds up, O4 words fit | Transcription (typed as seen) to LilyPond; refuses to write until every bar, syllable and chord adds up; prints a bar-by-bar table |
| `engrave.py` | O6 a readable sheet, O7 versions kept | LilyPond to PDF, previews and a MIDI file of tune and chords, in a new folder; any LilyPond warning is a failure |
| `transcription_to_midi.py` | O3 the forms agree | Typed transcriptions (every voice of a choir score, or a lead sheet's tune) to one MIDI file and a plan; refuses voices whose key, meter or bars disagree |
| `midi_to_numbered.py` | O2 every note, O3 the forms agree, O5 chords | MIDI and plan to the choir score (`render`), the lead sheet (`lead`) and listening files (`listen`); `inspect`, `draft` and `table` read the MIDI first. Writes nothing until every number reads back as its MIDI note |

## Requirements

- Python 3.10+ with `Pillow`, `mido` and `reportlab` (`pip install -r requirements.txt`, in a virtual environment). The choir score uses DejaVu Sans when it is installed, for ♭ and ♯.
- [LilyPond](https://lilypond.org/download.html) 2.24 or newer for `engrave.py`; `pdftoppm` (poppler-utils) for page previews. Tested: LilyPond 2.24.3, reportlab 5.0 and poppler-utils on Ubuntu 24.04. Windows and macOS are untested.

## A typical sequence

Run it from a working folder outside this repository, so the person's scores and sheets never land here.

```bash
python fingerprint.py create "<scores folder>" scores.sha256
python proof_tiles.py "<scores folder>/song.png" tiles-song             # read every tile
# type the transcription as seen: song.txt (see references/transcription-format.md)
python numbered_to_ly.py song.txt song-v1.ly                            # fix every FAIL by re-reading the score
python engrave.py song-v1.ly "song v1"                                  # look at the preview
# corrections: copy song.txt, fix, convert to song-v2.ly, engrave to "song v2"
# choir score and listening files: type every voice, then
python transcription_to_midi.py song-midi S=song-S.txt A=song-A.txt T=song-T.txt B=song-B.txt
python midi_to_numbered.py render song-midi/song.mid song-midi/song-plan.json "song score v1"
python midi_to_numbered.py listen song-midi/song.mid song-midi/song-plan.json "song listen v1"
python fingerprint.py verify "<scores folder>" scores.sha256
```

From a MIDI file:

```bash
python midi_to_numbered.py inspect song.mid
python midi_to_numbered.py draft song.mid song-plan.json                # set pickup, voices, tune, words, chords
python midi_to_numbered.py table song.mid song-plan.json                # read every bar
python midi_to_numbered.py render song.mid song-plan.json "song score v1"
python midi_to_numbered.py lead song.mid song-plan.json "song lead v1"
python midi_to_numbered.py listen song.mid song-plan.json "song listen v1"
```
