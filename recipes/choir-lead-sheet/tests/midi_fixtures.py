"""Synthetic MIDI files for the choir-numbered-score tests, written from numbered notation.

The parser here is deliberately separate from midi_to_numbered.py, so the tests compare the
script's output with an independent reading of the same numbers.
"""
import re
from fractions import Fraction as F
import mido

MAJOR = (0, 2, 4, 5, 7, 9, 11)
TPB = 480

# The example song (assets/example-satb.mid): F major, 1 = F above middle C, 3/4, a one-beat pickup.
# Written for this recipe (Apache-2.0). Upper staff: S, A, T as piano chords; lower staff: the bass
# doubled at the octave below, the way piano reductions and LilyPond exports often are.
EXAMPLE = {
    'one': 65,
    'S': "3_ 5_ | 6 . 5_ 4_ | 3 2 5_ 4_ | 3_ 2__ 1__ 2 . | 1 . |",
    'A': "0 | 4 . 7, | 1 1 7, | 5, 7, . | 5, . |",
    'T': "0 | 1 . 2, | 5, #4, 5, | 3, 4, . | 3, . |",
    'B': "1, | 4,, . 5,, | 3,, 2,, 5,, | 1, 5,, . | 1,, . |",
}


def parse(line, one):
    """Numbered notation tokens -> [(start, length, pitch or None)] in beats from 0."""
    out, t = [], F(0)
    for tok in line.replace('|', ' ').split():
        m = re.fullmatch(r"([#b]?)([0-7.])('*|,*)(_*)", tok)
        acc, glyph, marks, lines = m.groups()
        size = F(1, 2 ** len(lines))
        if glyph == '.':
            out[-1][1] += size
        elif glyph == '0':
            out.append([t, size, None])
        else:
            octave = marks.count("'") - marks.count(',')
            alt = {'#': 1, 'b': -1, '': 0}[acc]
            out.append([t, size, one + MAJOR[int(glyph) - 1] + alt + 12 * octave])
        t += size
    return [tuple(x) for x in out]


def write_midi(path, tracks, key='F', time=(3, 4), tempo=90):
    """tracks: list of (name, channel, [(start beats, length beats, pitch)]); beat = a quarter here."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage('key_signature', key=key, time=0))
    meta.append(mido.MetaMessage('time_signature', numerator=time[0], denominator=time[1], time=0))
    meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(tempo), time=0))
    mid.tracks.append(meta)
    for name, channel, notes in tracks:
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage('track_name', name=name, time=0))
        msgs = []
        for s, d, p in notes:
            if p is None:
                continue
            msgs.append((int(s * TPB), 1, mido.Message('note_on', channel=channel, note=p, velocity=80)))
            msgs.append((int((s + d) * TPB), 0, mido.Message('note_off', channel=channel, note=p, velocity=0)))
        now = 0
        for tick, _, msg in sorted(msgs, key=lambda x: (x[0], x[1])):
            tr.append(msg.copy(time=tick - now)); now = tick
        mid.tracks.append(tr)
    mid.save(path)


def example_midi(path):
    one = EXAMPLE['one']
    upper = [n for v in 'SAT' for n in parse(EXAMPLE[v], one)]
    bass = parse(EXAMPLE['B'], one)
    lower = bass + [(s, d, p - 12) for s, d, p in bass if p is not None]
    write_midi(path, [('upper', 0, upper), ('lower', 1, lower)])
