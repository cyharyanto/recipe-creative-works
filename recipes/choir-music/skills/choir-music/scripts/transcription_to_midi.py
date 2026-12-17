#!/usr/bin/env python3
"""Turn typed transcriptions (one per voice, or one tune from a lead sheet) into a MIDI file and a plan.

usage: transcription_to_midi.py OUT_DIR NAME=FILE.txt [NAME=FILE.txt ...]
  for example:  transcription_to_midi.py "song from score" S=song-S.txt A=song-A.txt T=song-T.txt B=song-B.txt
                transcription_to_midi.py "song from lead sheet" Melody=song.txt

Each file is in the transcription format (references/transcription-format.md) and must pass the
same checks as numbered_to_ly.py: every bar adds up, every syllable has its note, every chord bar
is full. All files must share the key, the time signature and the length of every bar.
Writes OUT_DIR/<title>.mid (one track per voice, played straight through as written, repeats not
expanded) and OUT_DIR/<title>-plan.json for midi_to_numbered.py: the voices with their own
unmarked 1, the pickup, the tempo, the chords and words of the first file that has them, and the
first voice as the tune. Refuses an OUT_DIR that already holds files; only reads the
transcriptions.
"""
import json, os, re, sys
from fractions import Fraction as F
import mido
import numbered_to_ly as conv

TPB = 480


def read(path):
    """Parse one transcription with the converter, refusing it on any check that fails."""
    with open(path, encoding='utf-8') as f:
        text = f.read()
    ly, table, errors = conv.build(text)
    if errors:
        raise conv.TranscriptionError(f'{path}: ' + '; '.join(errors))
    header, blocks = conv.parse_header_and_blocks(text)
    key = conv.Key(header['key'], header.get('one'))
    num, den = (int(x) for x in header.get('time', '4/4').split('/'))
    melody = conv.Melody(conv.tokenize_music(blocks['melody']), key, F(num, den), F(1, den))
    return header, blocks, key, (num, den), melody


def notes(melody):
    """(start, length, MIDI pitch) in quarter notes, ties joined, as written straight through; and per
    bar, one flag per new note: True when it takes a syllable, False inside a slur after its first."""
    out, heads, t, tie_from, in_slur = [], [], F(0), None, False
    for bar in melody.bars:
        heads.append([])
        for kind, e in bar['items']:
            if kind != 'event':
                continue
            length = sum(e['pieces'], F(0)) * 4
            if not e['rest']:
                pitch = conv.parse_pitch(e['pitch'])[2]
                if tie_from is not None and out and out[-1][2] == pitch and out[-1][0] + out[-1][1] == t:
                    out[-1][1] += length
                else:
                    out.append([t, length, pitch])
                    heads[-1].append(tie_from is None and not (in_slur and not e['slur_open']))
                in_slur = (in_slur or e['slur_open']) and not e['slur_close']
                tie_from = pitch if e.get('tie_out') else None
            else:
                tie_from = None
            t += length
    return out, heads, t


def lyrics_per_note(text, heads):
    """Stanza words with `_` added for each note that continues a syllable under a slur, so that
    every new note of the MIDI file has its own token."""
    bars = text.split('|')
    out = []
    for bar_text, flags in zip(bars, heads + [[]] * len(bars)):
        toks, i = [], 0

        def skip():
            nonlocal i
            while i < len(flags) and not flags[i]:
                toks.append('_'); i += 1
        skip()
        for tok in re.findall(r'"[^"]*"|\S+', bar_text):
            toks.append(tok)
            if tok != '--':
                i += 1
                skip()
        out.append(' '.join(toks))
    return ' | '.join(out).strip()


def chord_positions(lines, melody, unit):
    """The chords block as {"bar:beat": name}, sharing a bar equally where no length is given."""
    bars = [b.split() for b in ' '.join(lines).split('|')]
    if bars and not bars[-1]:
        bars.pop()
    pickup = melody.bars[0]['length'] < melody.measure
    out, prev = {}, None
    for i, (cbar, mbar) in enumerate(zip(bars, melody.bars)):
        parsed = [[n, F(b) * unit if b else None] for n, _, b in (tok.partition('*') for tok in cbar)]
        free = [p for p in parsed if p[1] is None]
        fixed = sum((p[1] for p in parsed if p[1] is not None), F(0))
        for p in free:
            p[1] = (mbar['length'] - fixed) / len(free)
        start = melody.measure - mbar['length'] if i == 0 and pickup else F(0)
        label = i if pickup else i + 1
        for name, dur in parsed:
            if name != '-' and name != prev:
                beat = start / unit + 1
                out[f'{label}:{beat.numerator if beat.denominator == 1 else float(beat):g}'] = name
            prev = name if name != '-' else None
            start += dur
    return out


def key_name(key):
    return key.letter.upper() + {1: '#', -1: 'b', 0: ''}[key.alter]


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) < 2 or not all('=' in x for x in a[1:]):
        sys.exit(__doc__)
    out, voices = a[0], [x.split('=', 1) for x in a[1:]]
    if os.path.isdir(out) and os.listdir(out):
        sys.exit(f'refusing: {out} already holds files; use a new folder for each version')
    try:
        parts = [(name, *read(path)) for name, path in voices]
    except (conv.TranscriptionError, OSError) as e:
        sys.exit(f'FAIL: {e}')
    _, header, _, key0, time0, mel0 = parts[0]
    shape0 = [b['length'] for b in mel0.bars]
    for name, header_v, _, key, time, mel in parts[1:]:
        if (key.letter, key.alter) != (key0.letter, key0.alter) or time != time0:
            sys.exit(f'FAIL: {name} is in another key or time signature than {parts[0][0]}')
        if [b['length'] for b in mel.bars] != shape0:
            sys.exit(f'FAIL: {name} has other bar lengths than {parts[0][0]}; read both again at the bars that differ')
    num, den = time0
    unit = F(1, den)
    bpm = round(int(header['tempo']) * 4 / den) if header.get('tempo', '').isdigit() else 90   # tempo counts beats of the bottom number
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage('key_signature', key=key_name(key0), time=0))
    meta.append(mido.MetaMessage('time_signature', numerator=num, denominator=den, time=0))
    meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))
    mid.tracks.append(meta)
    plan_voices = []
    for i, (name, _, _, key, _, mel) in enumerate(parts):
        ev, heads, _ = notes(mel)
        if i == 0:
            tune_heads = heads
        track = mido.MidiTrack()
        track.append(mido.MetaMessage('track_name', name=name, time=0))
        msgs = []
        for s, d, p in ev:
            msgs.append((round(s * TPB), 1, mido.Message('note_on', channel=i, note=p, velocity=80)))
            msgs.append((round((s + d) * TPB), 0, mido.Message('note_off', channel=i, note=p, velocity=0)))
        now = 0
        for tick, _, msg in sorted(msgs, key=lambda x: (x[0], x[1])):
            track.append(msg.copy(time=tick - now)); now = tick
        mid.tracks.append(track)
        plan_voices.append({'name': name, 'track': i + 1, 'pick': 'all', 'one': key.one})
    pickup = mel0.bars[0]['length'] < mel0.measure
    plan = {'title': header.get('title', 'Untitled'), 'key': key_name(key0), 'time': f'{num}/{den}',
            'pickup_beats': float(mel0.bars[0]['length'] / unit) if pickup else 0, 'bpm': bpm,
            'voices': plan_voices, 'tune': parts[0][0]}
    for field in ('composer', 'poet', 'arranger'):
        if header.get(field):
            plan[field] = header[field]
    if plan['pickup_beats'] == int(plan['pickup_beats']):
        plan['pickup_beats'] = int(plan['pickup_beats'])
    with_chords = next((p for p in parts if 'chords' in p[2]), None)
    if with_chords:
        plan['chords'] = chord_positions(with_chords[2]['chords'], with_chords[5], unit)
    lyrics = {b.split()[1]: lyrics_per_note(' '.join(parts[0][2][b]), tune_heads)
              for b in parts[0][2] if b.startswith('lyrics')}
    if lyrics:
        plan['lyrics'] = lyrics
    notes_ = [n.strip() for n in parts[0][2].get('notes', []) if n.strip()]
    if notes_:
        plan['lead_notes'] = notes_
    os.makedirs(out, exist_ok=True)
    name = re.sub(r'[^\w.-]+', '-', plan['title']).strip('-') or 'song'
    mid.save(os.path.join(out, name + '.mid'))
    with open(os.path.join(out, name + '-plan.json'), 'x', encoding='utf-8') as f:
        json.dump(plan, f, indent=1, ensure_ascii=False)
    print(f'OK: {os.path.join(out, name + ".mid")} ({len(parts)} voices) and {name}-plan.json; '
          'repeats are written out once, as the transcription shows them')


if __name__ == '__main__':
    main()
