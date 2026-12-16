#!/usr/bin/env python3
"""Turn a MIDI file into a one-page SATB score in numbered notation (not angka, jianpu), with chords.

usage:
  midi_to_numbered.py inspect SONG.mid                  # tracks, channels, ranges, key and time
  midi_to_numbered.py draft   SONG.mid PLAN.json        # a starter plan with chord candidates
  midi_to_numbered.py table   SONG.mid PLAN.json        # the score as text, bar by bar, with checks
  midi_to_numbered.py render  SONG.mid PLAN.json OUT_DIR

The plan (JSON, see references/plan-format.md) says which notes each voice sings, where the bars
fall, the chords, and any editorial change (each one is printed on the sheet).

Checks before anything is written (any failure: nothing is written, exit code 1):
  - every rhythm can be written with underlines (halves, quarters, eighths of a beat);
  - reading the numbers back gives exactly the MIDI notes of each voice (pitch, octave, onset,
    length), so every octave dot and underline on the page is proven against the source;
  - every chord name is understood and every chord position is a beat of the song;
  - the page holds the whole song.
Warnings (printed, not fatal): notes of a track that no voice sings, chord tones that no voice
sings, notes on a chord's first beat that are not in the chord.
render writes OUT_DIR/<name>.pdf, a preview PNG when pdftoppm is installed, the bar table, and one
transcription per voice in the choir-lead-sheet transcription format. It refuses an OUT_DIR that
already holds files and only reads SONG.mid.
"""
import json, os, re, shutil, subprocess, sys
from fractions import Fraction as F

try:
    import mido
except ImportError:                                  # pragma: no cover
    sys.exit('FAIL: the Python package "mido" is missing (pip install -r requirements.txt)')

NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
LETTER_PC = dict(zip('CDEFGAB', (0, 2, 4, 5, 7, 9, 11)))
MAJOR = (0, 2, 4, 5, 7, 9, 11)
# semitones above the key note -> (degree, alteration): raised 1, 2, 4, 5; lowered 3, 7 ... as choirs write them
DEGREE = {0: (1, 0), 1: (1, 1), 2: (2, 0), 3: (3, -1), 4: (3, 0), 5: (4, 0), 6: (4, 1), 7: (5, 0),
          8: (5, 1), 9: (6, 0), 10: (7, -1), 11: (7, 0)}
QUALITIES = {'': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), 'aug': (0, 4, 8), '7': (0, 4, 7, 10),
             'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), 'dim7': (0, 3, 6, 9), 'm7b5': (0, 3, 6, 10),
             'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '7sus4': (0, 5, 7, 10), '6': (0, 4, 7, 9),
             'm6': (0, 3, 7, 9), 'add9': (0, 2, 4, 7)}
CHUNKS = (F(1), F(1, 2), F(1, 4), F(1, 8))


class PlanError(Exception):
    pass


# ---------- reading the MIDI ----------

def read_midi(path):
    """Notes per (track, channel) in quarter notes: [(start, length, pitch)], plus the first key and time."""
    mid = mido.MidiFile(path)
    tpb = mid.ticks_per_beat
    notes, key, time = {}, None, None
    for ti, track in enumerate(mid.tracks):
        now, on = 0, {}
        for msg in track:
            now += msg.time
            if msg.type == 'key_signature' and key is None:
                key = msg.key
            elif msg.type == 'time_signature' and time is None:
                time = f'{msg.numerator}/{msg.denominator}'
            elif msg.type == 'note_on' and msg.velocity > 0:
                on.setdefault((msg.channel, msg.note), []).append(now)
            elif msg.type in ('note_off', 'note_on') and on.get((msg.channel, msg.note)):
                start = on[(msg.channel, msg.note)].pop(0)
                if now > start:
                    notes.setdefault((ti, msg.channel), []).append((F(start, tpb), F(now - start, tpb), msg.note))
    for v in notes.values():
        v.sort()
    names = [next((m.name for m in t if m.type == 'track_name'), '') for t in mid.tracks]
    return notes, key, time, names


def pitch_name(p):
    return f'{NAMES[p % 12]}{p // 12 - 1}'


def parse_root(text):
    m = re.fullmatch(r'([A-G])(#|b|♯|♭)?', text)
    if not m:
        raise PlanError(f'note name "{text}" not understood (examples: Bb, F#, C)')
    return (LETTER_PC[m.group(1)] + {'#': 1, '♯': 1, 'b': -1, '♭': -1, None: 0}[m.group(2)]) % 12


def parse_chord(name):
    """'Bb', 'Cm7', 'F7/C', 'G7/B' -> (root pc, quality, bass pc)."""
    m = re.fullmatch(r'([A-G](?:#|b|♯|♭)?)([^/]*)(?:/([A-G](?:#|b|♯|♭)?))?', name)
    if not m or m.group(2) not in QUALITIES:
        raise PlanError(f'chord "{name}" not understood (qualities: '
                        + ', '.join(q or 'major' for q in QUALITIES) + '; slash bass like Bb/D)')
    root = parse_root(m.group(1))
    return root, m.group(2), parse_root(m.group(3)) if m.group(3) else root


def chord_pcs(name):
    root, q, bass = parse_chord(name)
    return {(root + i) % 12 for i in QUALITIES[q]} | {bass}


def candidates(pcs, bass):
    """Chord names whose tones are exactly these pitch classes; slash when the bass is not the root."""
    out = []
    for root in range(12):
        for q, tones in QUALITIES.items():
            if {(root + i) % 12 for i in tones} == pcs and q not in ('add9',):
                name = NAMES[root] + q
                out.append(name if bass is None or bass == root else f'{name}/{NAMES[bass]}')
    return out


# ---------- the plan ----------

class Song:
    def __init__(self, midi_path, plan):
        self.notes, self.midi_key, self.midi_time, self.track_names = read_midi(midi_path)
        self.plan = plan
        num, den = (int(x) for x in plan.get('time', self.midi_time or '4/4').split('/'))
        self.bpb, self.beat_q = num, F(4, den)            # beats per bar, beat length in quarters
        self.pickup = F(plan.get('pickup_beats', 0))
        if not 0 <= self.pickup < self.bpb:
            raise PlanError(f'pickup_beats must be between 0 and {self.bpb - 1}')
        self.offset = (self.bpb - self.pickup) % self.bpb    # score beat of MIDI time 0
        self.key_pc = parse_root(plan['key'])
        self.one = int(plan.get('one', self.default_one()))
        if (self.one - self.key_pc) % 12:
            raise PlanError(f'"one" ({pitch_name(self.one)}) is not the key note {plan["key"]}')
        self.voices = plan['voices']
        names = [v['name'] for v in self.voices]
        if not names or len(set(names)) != len(names):
            raise PlanError('the plan must name each voice once')
        for v in plan.get('hold_through_rests', []) + [e['voice'] for e in plan.get('octave', [])]:
            if v not in names:
                raise PlanError(f'voice "{v}" is not one of the voices ({", ".join(names)})')
        if int(plan.get('bars_per_line', 4)) < 1:
            raise PlanError('bars_per_line must be 1 or more')
        self.chords = {}
        for ref, name in plan.get('chords', {}).items():
            name = name.replace('♭', 'b').replace('♯', '#')
            parse_chord(name)
            self.chords[self.beat_of(ref)] = name
        self.events = {}
        self.warnings, self.editorial = [], []
        self._build_voices()
        self.start = F(int(self.offset)) if self.pickup else F(0)     # a part-beat pickup starts with a rest
        self.end = max(s + d for ev in self.events.values() for s, d, p in ev)
        self.end = F(-(-self.end.numerator // self.end.denominator))     # round up to a beat
        for v in self.events:
            self.events[v] = fill_rests(self.events[v], self.start, self.end)
        self._editorial()
        for b in self.chords:
            if not self.start <= b < self.end:
                raise PlanError(f'chord {self.chords[b]} at {self.ref(b)} is outside the song')

    def default_one(self):
        """As in choir-lead-sheet: the key note between the G below middle C and the F sharp above."""
        midi = 60 + self.key_pc
        return midi - 12 if midi > 66 else midi

    # bar:beat references, with bar 0 the pickup bar when there is one
    def bar_label(self, beat):
        return int(beat // self.bpb) + (0 if self.pickup else 1)

    def ref(self, beat):
        return f'{self.bar_label(beat)}:{beat % self.bpb + 1}'

    def spoken(self, beat):
        return f'bar {self.bar_label(beat)} beat {beat % self.bpb + 1}'

    def beat_of(self, ref):
        m = re.fullmatch(r'(\d+):(\d+(?:\.\d+)?)', str(ref))
        if not m:
            raise PlanError(f'position "{ref}" not understood: use "bar:beat", for example "3:1"')
        bar, beat = int(m.group(1)), F(m.group(2))
        if not 1 <= beat <= self.bpb:
            raise PlanError(f'position "{ref}": beat must be 1 to {self.bpb}')
        return (bar - (0 if self.pickup else 1)) * self.bpb + beat - 1

    def to_beats(self, q):
        return q / self.beat_q + self.offset

    def _build_voices(self):
        used = {}
        for v in self.voices:
            key = (int(v['track']), int(v.get('channel', -1)))
            src = [n for (t, ch), ns in self.notes.items() if t == key[0] and key[1] in (-1, ch) for n in ns]
            if not src:
                raise PlanError(f'voice {v["name"]}: track {key[0]} has no notes'
                                + (f' on channel {key[1]}' if key[1] >= 0 else ''))
            src = [(self.to_beats(s), d / self.beat_q, p) for s, d, p in sorted(src)]
            pick = v.get('pick', 'all')
            if pick not in ('all', 'top', 'second', 'bottom'):
                raise PlanError(f'voice {v["name"]}: pick must be all, top, second or bottom')
            ev = pick_line(src, pick, v['name'])
            self.events[v['name']] = ev
            used.setdefault(key, (src, set()))[1].update((s, p) for s, d, p in ev if p is not None)
        for (t, ch), (src, sung) in used.items():
            dropped = [n for n in src if (n[0], n[2]) not in sung and not any(
                s <= n[0] < s + d and p == n[2] for v in self.events.values() for s, d, p in v if p)]
            if dropped:
                doubled = sum(1 for s, d, p in dropped if (s, p + 12) in sung or (s, p - 12) in sung)
                self.warnings.append(f'track {t}: {len(dropped)} notes are sung by no voice ({doubled} of them '
                                     f'an octave from a sung note), first at {self.ref(dropped[0][0])} '
                                     f'({pitch_name(dropped[0][2])})')

    def _editorial(self):
        for e in self.plan.get('octave', []):
            a, z = self.beat_of(e['from']), self.beat_of(e['to'])
            shift = int(e['shift'])
            ev = self.events[e['voice']]
            for x in ev:
                if x[2] is not None and a <= x[0] <= z:
                    x[2] += shift
            word = {12: 'raised an octave', -12: 'lowered an octave'}.get(shift, f'moved {shift} semitones')
            self.editorial.append(f'{e["voice"]} {word} from {self.spoken(a)} to {self.spoken(z)}.')
        hold = self.plan.get('hold_through_rests', [])
        for v in hold:
            out = []
            for x in self.events[v]:
                s, d, p = x
                if p is None and out and out[-1][2] is not None and s % 1 == 0 and d % 1 == 0:
                    held = 0                    # whole beats held: same bar, no chord change
                    while (held < d and (s + held) // self.bpb == out[-1][0] // self.bpb
                           and s + held not in self.chords):
                        held += 1
                    out[-1][1] += held
                    if held < d:
                        out.append([s + held, d - held, None])
                    continue
                out.append(x)
            self.events[v] = out
        if hold:
            self.editorial.append(f'Where {"/".join(hold)} fall silent within a bar under unchanged '
                                  'harmony, the previous note is held.')

    # ---------- numbered notation ----------
    def number(self, p, voice):
        """MIDI pitch -> (degree, alteration, octave marks) for this voice's unmarked 1."""
        one = int(self.voice(voice).get('one', self.one))
        rel = p - one
        deg, alt = DEGREE[rel % 12]
        return deg, alt, (rel - MAJOR[deg - 1] - alt) // 12

    def pitch(self, deg, alt, octv, voice):
        return int(self.voice(voice).get('one', self.one)) + MAJOR[deg - 1] + alt + 12 * octv

    def voice(self, name):
        return next(v for v in self.voices if v['name'] == name)

    def chunks(self, voice):
        """Per beat: [(offset, length, kind, pitch)], kind note | hold | rest; lengths 1, 1/2, 1/4, 1/8."""
        ev, out, errors = self.events[voice], {}, []
        b = self.start
        while b < self.end:
            pieces = []
            for s, d, p in ev:
                a, z = max(s, b), min(s + d, b + 1)
                first = True
                while a < z:
                    off = a - b
                    size = next((c for c in CHUNKS if off % c == 0 and a + c <= z), None)
                    if size is None:
                        errors.append(f'{voice} {self.ref(b)}: a rhythm that underlines cannot write '
                                      f'(starts {float(off):g} beat into the beat, lasts {float(z - a):g})')
                        break
                    kind = 'rest' if p is None else ('note' if first and a == s else 'hold')
                    pieces.append((off, size, kind, p))
                    a += size; first = False
            out[b] = pieces
            b += 1
        return out, errors

    def tokens(self, voice, chunks):
        """The transcription-format token for every chunk, per beat."""
        out = {}
        for b, pieces in chunks.items():
            toks = []
            for off, size, kind, p in pieces:
                lines = '_' * {F(1): 0, F(1, 2): 1, F(1, 4): 2, F(1, 8): 3}[size]
                if kind == 'rest':
                    toks.append('0' + lines)
                elif kind == 'hold':
                    toks.append('.' + lines)
                else:
                    deg, alt, octv = self.number(p, voice)
                    acc = {1: '#', -1: 'b', 0: ''}[alt]
                    marks = "'" * octv if octv > 0 else ',' * -octv
                    toks.append(f'{acc}{deg}{marks}{lines}')
            out[b] = toks
        return out

    def read_back(self, voice, toks):
        """Read the tokens as a singer would, back into (start, length, pitch): the round-trip check."""
        ev, t = [], self.start
        for b in sorted(toks):
            for tok in toks[b]:
                m = re.fullmatch(r"([#b]?)([0-7]|\.)('*|,*)(_*)", tok)
                size = F(1, 2 ** len(m.group(4)))
                if m.group(2) == '.':
                    ev[-1][1] += size
                elif m.group(2) == '0':
                    if ev and ev[-1][2] is None:
                        ev[-1][1] += size
                    else:
                        ev.append([t, size, None])
                else:
                    octv = m.group(3).count("'") - m.group(3).count(',')
                    alt = {'#': 1, 'b': -1, '': 0}[m.group(1)]
                    ev.append([t, size, self.pitch(int(m.group(2)), alt, octv, voice)])
                t += size
        return ev


def pick_line(src, pick, name):
    """One line from a track: every note (all) or, at each moment, the top, second or bottom note."""
    if pick == 'all':
        ev = [[s, d, p] for s, d, p in src]
        for a, b in zip(ev, ev[1:]):
            if b[0] < a[0] + a[1]:
                raise PlanError(f'voice {name}: the track plays chords; choose pick top, second or bottom')
        return ev
    times = sorted({s for s, _, _ in src} | {s + d for s, d, _ in src})
    out = []
    for t, t2 in zip(times, times[1:]):
        snd = sorted((n for n in src if n[0] <= t < n[0] + n[1]), key=lambda n: -n[2])
        if pick == 'top':
            x = snd[0] if snd else None
        elif len(snd) < 2:
            x = None                                    # only the top line sounds: this voice rests
        else:
            x = snd[1] if pick == 'second' else snd[-1]
        if out and out[-1][2] is x:
            out[-1][1] = t2
        else:
            out.append([t, t2, x])
    return [[a, b - a, x[2] if x else None] for a, b, x in out]


def fill_rests(ev, start, end):
    out, t = [], start
    for s, d, p in ev:
        if p is None:
            continue
        if s > t:
            out.append([t, s - t, None])
        out.append([s, d, p]); t = s + d
    if t < end:
        out.append([t, end - t, None])
    merged = []
    for x in out:
        if merged and x[2] is None and merged[-1][2] is None:
            merged[-1][1] += x[1]
        else:
            merged.append(x)
    return merged


def normalise(ev):
    out = []
    for s, d, p in ev:
        if out and p is None and out[-1][2] is None:
            out[-1][1] += d
        else:
            out.append([s, d, p])
    return out


def analyse(song):
    """Tokens per voice, failures and warnings; nothing is written."""
    toks, errors = {}, []
    for v in song.events:
        ch, errs = song.chunks(v)
        errors += errs
        if errs:
            continue
        toks[v] = song.tokens(v, ch)
        back = song.read_back(v, toks[v])
        if normalise(back) != normalise(song.events[v]):
            errors.append(f'{v}: the numbers do not read back as the MIDI notes')
    warnings = list(song.warnings)
    names = sorted(song.chords.items())
    for i, (b, name) in enumerate(names):
        nxt = names[i + 1][0] if i + 1 < len(names) else song.end
        tones = chord_pcs(name)
        sung = {p % 12 for ev in song.events.values() for s, d, p in ev if p is not None and s < nxt and s + d > b}
        first = {p % 12 for ev in song.events.values() for s, d, p in ev if p is not None and s <= b < s + d}
        if tones - sung:
            warnings.append(f'{song.ref(b)} {name}: no voice sings ' + ', '.join(NAMES[x] for x in sorted(tones - sung)))
        if first - tones:
            warnings.append(f'{song.ref(b)} {name}: on the beat the voices also sing '
                            + ', '.join(NAMES[x] for x in sorted(first - tones)))
    return toks, errors, warnings


def bar_table(song, toks):
    lines = []
    for bar_start in range(int(song.start // song.bpb) * song.bpb, int(song.end), song.bpb):
        beats = [b for b in toks[song.voices[0]['name']] if bar_start <= b < bar_start + song.bpb]
        chord = '  '.join(f'{b % song.bpb + 1}:{song.chords[b]}' for b in beats if b in song.chords)
        lines.append(f'bar {song.bar_label(bar_start)}' + (f'   chords {chord}' if chord else ''))
        for v in song.voices:
            lines.append(f'  {v["name"]:<3}' + '  '.join(' '.join(toks[v['name']][b]) for b in beats))
    return '\n'.join(lines)


def transcription(song, toks, voice):
    """This voice in the choir-lead-sheet transcription format, with the chords bar by bar."""
    p = song.plan
    key = p['key'].replace('♭', 'b').replace('♯', '#')
    head = [f'title: {p.get("title", "Untitled").replace("%", "")}', f'key: {key}', f'one: {lily_pitch(int(song.voice(voice).get("one", song.one)))}',
            f'time: {song.bpb}/{int(4 / song.beat_q)}']
    bars, chords, current = [], [], None
    first = int(song.start // song.bpb) * song.bpb
    for bar_start in range(first, int(song.end), song.bpb):
        beats = [b for b in sorted(toks[voice]) if bar_start <= b < bar_start + song.bpb]
        bars.append(' '.join(t for b in beats for t in toks[voice][b]))
        spans = []
        for b in beats:
            if b in song.chords:
                current = song.chords[b]
            name = current or '-'
            if spans and spans[-1][0] == name and b not in song.chords:
                spans[-1][1] += 1
            else:
                spans.append([name, 1])
        chords.append(' '.join(n if len(spans) == 1 else f'{n}*{k}' for n, k in spans))
    text = '\n'.join(head) + '\nmelody:\n' + ' | '.join(bars) + ' |\n'
    if song.chords:
        text += 'chords:\n' + ' | '.join(chords) + ' |\n'
    return text


def lily_pitch(midi):
    """MIDI pitch -> LilyPond absolute pitch with flats (58 -> bes)."""
    names = ['c', 'des', 'd', 'es', 'e', 'f', 'ges', 'g', 'as', 'a', 'bes', 'b']
    octave = midi // 12 - 4
    return names[midi % 12] + ("'" * octave if octave > 0 else ',' * -octave)


def chord_key(song, name):
    """Chord tones as numbers in the key, bass last when it is not the root: 'F7/C' -> '5 7 2 4, bass 2'."""
    root, q, bass = parse_chord(name)
    def num(pc):
        deg, alt = DEGREE[(pc - song.key_pc) % 12]
        return {1: '#', -1: 'b', 0: ''}[alt] + str(deg)
    text = ' '.join(num(root + i) for i in QUALITIES[q])
    return text + (f', bass {num(bass)}' if bass != root else '')


# ---------- drawing ----------

FONT_PATHS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf',
              '/usr/share/fonts/dejavu/DejaVuSans.ttf', '/Library/Fonts/DejaVuSans.ttf',
              'C:/Windows/Fonts/DejaVuSans.ttf']


def render_pdf(song, toks, pdf_path):
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4, LETTER
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    plan = song.plan
    font = plan.get('font') or next((f for f in FONT_PATHS if os.path.isfile(f)), None)
    if font:
        pdfmetrics.registerFont(TTFont('Num', font)); R = B = 'Num'
        bold = font.replace('.ttf', '-Bold.ttf')
        if os.path.isfile(bold):
            pdfmetrics.registerFont(TTFont('NumB', bold)); B = 'NumB'
        flat, sharp = '♭', '♯'
    else:
        R, B, flat, sharp = 'Helvetica', 'Helvetica-Bold', 'b', '#'
    def chord_text(name):
        m = re.fullmatch(r'([A-G])([#b]?)(.*?)(?:/([A-G])([#b]?))?', name)
        out = m.group(1) + {'#': sharp, 'b': flat, '': ''}[m.group(2)] + m.group(3)
        if m.group(4):
            out += '/' + m.group(4) + {'#': sharp, 'b': flat, '': ''}[m.group(5)]
        return out
    W, H = {'A4': A4, 'Letter': LETTER}[plan.get('paper', 'A4')]
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setTitle(plan.get('title', 'Score'))
    LM, RM, label_w = 46, 30, 0
    names = [v['name'] for v in song.voices]
    fs = float(plan.get('font_size', 12.5))
    rowh = fs * 1.45
    per_line = int(plan.get('bars_per_line', 4))
    first_bar = int(song.start // song.bpb) * song.bpb
    lines, b = [], song.start
    bar = first_bar + (song.bpb if song.pickup else 0)
    while b < song.end:
        z = min(bar + per_line * song.bpb, song.end)
        lines.append((b, z)); b = z; bar = z
    width_beats = max(z - a for a, z in lines)
    beatw = (W - LM - RM) / float(width_beats)
    sysh = fs * 1.3 + len(names) * rowh + fs * 0.8
    # header
    key_name = chord_text(re.sub('♭', 'b', plan['key']))
    y = H - 46
    c.setFont(B, 18); c.drawCentredString(W / 2, y, plan.get('title', ''))
    if plan.get('subtitle'):
        y -= 15; c.setFont(R, 9.5); c.drawCentredString(W / 2, y, plan['subtitle'])
    y -= 19
    c.setFont(B, 11.5); c.drawString(LM - 20, y, f'1 = {key_name}     {song.bpb}/{int(4 / song.beat_q)}')
    c.setFont(R, 9); c.drawRightString(W - RM, y, plan.get('composer', ''))
    if plan.get('tempo'):
        c.setFont(R, 8); c.drawString(LM - 20, y - 12, plan['tempo'])
    if plan.get('arranger'):
        c.setFont(R, 8); c.drawRightString(W - RM, y - 12, plan['arranger'])
    y -= 34

    def dot(x, yy, r=1.15):
        c.circle(x, yy, r, stroke=0, fill=1)

    hold_dash = plan.get('hold_mark', 'dot') == 'dash'
    for li, (a, z) in enumerate(lines):
        rows = [y - fs * 1.3 - i * rowh for i in range(len(names))]
        if y - sysh < 40:
            raise PlanError('the song does not fit on one page: raise bars_per_line, or lower font_size')
        # chords and bar number
        for bt in range(int(a), int(z)):
            if F(bt) in song.chords:
                c.setFont(B, fs * 0.69); c.setFillColorRGB(0.55, 0.12, 0.1)
                c.drawString(LM + (bt - float(a)) * beatw + beatw / 2 - 4, y, chord_text(song.chords[F(bt)]))
                c.setFillColorRGB(0, 0, 0)
        if li:
            c.setFont(R, 6.5); c.setFillColorRGB(.45, .45, .45)
            c.drawString(LM - 4, y + 9, str(song.bar_label(a))); c.setFillColorRGB(0, 0, 0)
        for vi, v in enumerate(names):
            yy = rows[vi]
            c.setFont(B, fs * 0.76); c.drawRightString(LM - 10, yy, v)
            for bt in [x for x in sorted(toks[v]) if a <= x < z]:
                bx = LM + float(bt - a) * beatw
                heads = []
                for tok in toks[v][bt]:
                    m = re.fullmatch(r"([#b]?)([0-7]|\.)('*|,*)(_*)", tok)
                    acc, glyph, marks, lines_ = m.groups()
                    size = 1 / 2 ** len(lines_)
                    off = sum(1 / 2 ** len(re.search('_*$', t).group()) for t in toks[v][bt][:len(heads)])
                    cx = bx + (off + size / 2) * beatw
                    heads.append((cx, len(lines_)))
                    if glyph == '.':
                        if size == 1 and hold_dash:
                            c.setFont(R, fs); c.drawCentredString(cx, yy, '–')
                        else:
                            dot(cx, yy + fs * 0.33, 1.4)
                        continue
                    c.setFont(R, fs); c.drawCentredString(cx, yy, glyph)
                    if acc:
                        c.setFont(R, fs * 0.6); c.drawRightString(cx - fs * 0.3, yy + fs * 0.45, sharp if acc == '#' else flat)
                    octv = marks.count("'") - marks.count(',')
                    for k in range(abs(octv)):
                        if octv > 0:
                            dot(cx, yy + fs * 0.98 + k * 3.2)
                        else:
                            dot(cx, yy - 3.6 - 2.6 * len(lines_) - k * 3.2)
                # underlines: level n spans each run of chunks with at least n lines
                c.setLineWidth(0.8)
                half = fs * 0.36
                for level in (1, 2, 3):
                    run = []
                    for cx, n in heads + [(None, 0)]:
                        if n >= level:
                            run.append(cx)
                        elif run:
                            ly = yy - 2.6 * level
                            c.line(run[0] - half, ly, run[-1] + half, ly); run = []
        top, bot = rows[0] + fs + 2, rows[-1] - 11
        c.setLineWidth(0.7)
        c.line(LM - 4, top, LM - 4, bot)
        for bt in range(int(a) + 1, int(z) + 1):
            if bt % song.bpb == 0 or bt == song.end:
                x = LM + (bt - float(a)) * beatw
                c.line(x, top, x, bot)
        if z == song.end:
            xe = LM + float(z - a) * beatw
            c.setLineWidth(2.2); c.line(xe + 3, top, xe + 3, bot)
        y -= sysh
    # chord key and notes
    used = []
    for _, n in sorted(song.chords.items()):
        if n not in used:
            used.append(n)
    y -= 4
    c.setLineWidth(0.4); c.setStrokeColorRGB(.6, .6, .6); c.line(LM - 20, y + 10, W - RM, y + 10)
    c.setStrokeColorRGB(0, 0, 0)
    if used:
        c.setFont(B, 9); c.drawString(LM - 20, y - 4, f'Chord key (scale numbers in 1 = {key_name})')
        cols = 4; colw = (W - LM - RM + 20) / cols
        for i, n in enumerate(used):
            xx = LM - 20 + (i % cols) * colw; yy = y - 18 - (i // cols) * 12
            c.setFont(B, 8.4); c.setFillColorRGB(0.55, 0.12, 0.1); c.drawString(xx, yy, chord_text(n))
            c.setFillColorRGB(0, 0, 0); c.setFont(R, 8.4); c.drawString(xx + 40, yy, sym_numbers(chord_key(song, n), sharp, flat))
        y = y - 18 - ((len(used) - 1) // cols) * 12 - 16
    hold = '–' if hold_dash else '·'
    notes = [f'Reading: 1–7 = the major scale from {key_name}; the unmarked 1 is {pitch_name(song.one)}; '
             'a dot above or below = an octave up or down. All parts at sounding pitch. '
             f'{hold} on a beat = hold one more beat; · in an underlined group = hold for that part; '
             'one underline = ½ beat, two = ¼ beat; 0 = rest. Chords are marked where they change.']
    notes += [f'{v["name"]}: the unmarked 1 is {pitch_name(int(v["one"]))}.' for v in song.voices if 'one' in v]
    notes += song.editorial + plan.get('notes', [])
    c.setFont(R, 7); c.setFillColorRGB(.25, .25, .25)
    out_lines = [l for t in notes for l in simpleSplit(t, R, 7, W - RM - LM + 20)]
    for i, t in enumerate(out_lines):
        if y - i * 8.6 < 24:
            raise PlanError('the notes at the bottom do not fit on the page: shorten them or lower font_size')
        c.drawString(LM - 20, y - i * 8.6, t)
    c.save()


def sym_numbers(text, sharp, flat):
    return re.sub(r'(?<![A-Za-z])b(?=\d)', flat, text).replace('#', sharp)


# ---------- commands ----------

def cmd_inspect(path):
    notes, key, time, names = read_midi(path)
    print(f'key signature: {key or "none"}   time signature: {time or "none"}')
    for (t, ch), ns in sorted(notes.items()):
        poly = max(sum(1 for s2, d2, _ in ns if s2 <= s < s2 + d2) for s, _, _ in ns)
        print(f'track {t} "{names[t]}" channel {ch}: {len(ns)} notes, {pitch_name(min(n[2] for n in ns))}'
              f'–{pitch_name(max(n[2] for n in ns))}, up to {poly} at once, first note at quarter '
              f'{float(ns[0][0]):g}')
    print('Note: a MIDI file made by LilyPond starts at the pickup; find the first strong beat by ear or score.')


def major_key(midi_key):
    """mido's key ('Bb', 'Gm') -> the 1 = note; a minor key gives its relative major (Gm -> Bb)."""
    if not midi_key:
        return 'C'
    if midi_key.endswith('m'):
        return NAMES[(parse_root(midi_key[:-1]) + 3) % 12]
    return midi_key


def cmd_draft(path, plan_path):
    if os.path.exists(plan_path):
        sys.exit(f'refusing to overwrite {plan_path}')
    notes, key, time, names = read_midi(path)
    tracks = sorted(notes)
    plan = {'title': os.path.splitext(os.path.basename(path))[0], 'key': major_key(key),
            'time': time or '4/4', 'pickup_beats': 0, 'voices': []}
    if len(tracks) >= 4:
        plan['voices'] = [{'name': n, 'track': t, 'channel': ch, 'pick': 'top'} for n, (t, ch) in zip('SATB', tracks)]
    else:
        mean = {k: sum(n[2] for n in notes[k]) / len(notes[k]) for k in tracks}
        lo = min(tracks, key=mean.get)
        up = next(k for k in tracks if k != lo) if len(tracks) > 1 else lo
        plan['voices'] = [{'name': 'S', 'track': up[0], 'pick': 'top'}, {'name': 'A', 'track': up[0], 'pick': 'second'},
                          {'name': 'T', 'track': up[0], 'pick': 'bottom'}, {'name': 'B', 'track': lo[0], 'pick': 'top'}]
    song = Song(path, dict(plan))
    allnotes = [(song.to_beats(s), d / song.beat_q, p) for ns in notes.values() for s, d, p in ns]
    chords, prev = {}, None
    b = F(0)
    while b < song.end:
        snd = [p for s, d, p in allnotes if s <= b < s + d]
        if snd:
            pcs = {p % 12 for p in snd}
            c = candidates(pcs, min(snd) % 12) or candidates(pcs, None)
            name = c[0] if len(c) == 1 else '?' + '|'.join(c) if c else '?' + ' '.join(NAMES[x] for x in sorted(pcs))
            if name != prev:
                chords[song.ref(b)] = name
            prev = name
        b += 1
    plan['chords'] = chords
    plan['notes'] = []
    with open(plan_path, 'w') as f:
        json.dump(plan, f, indent=1, ensure_ascii=False)
    print(f'wrote {plan_path}: set pickup_beats, check the voices, and resolve every chord that starts with "?"')


def load(midi_path, plan_path):
    with open(plan_path) as f:
        plan = json.load(f)
    bad = [k for k, v in plan.get('chords', {}).items() if v.startswith('?')]
    if bad:
        raise PlanError(f'unresolved chords at {", ".join(bad)}: choose one name each')
    return Song(midi_path, plan)


def report(song):
    toks, errors, warnings = analyse(song)
    for w in warnings:
        print('WARNING:', w)
    for e in errors:
        print('FAIL:', e)
    return toks, errors


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    try:
        if a[:1] == ['inspect'] and len(a) == 2:
            return cmd_inspect(a[1])
        if a[:1] == ['draft'] and len(a) == 3:
            return cmd_draft(a[1], a[2])
        if a[:1] == ['table'] and len(a) == 3:
            song = load(a[1], a[2]); toks, errors = report(song)
            if not errors:
                print(bar_table(song, toks))
            sys.exit(1 if errors else 0)
        if a[:1] == ['render'] and len(a) == 4:
            out = a[3]
            if os.path.isdir(out) and os.listdir(out):
                sys.exit(f'refusing: {out} already holds files; use a new folder for each version')
            song = load(a[1], a[2]); toks, errors = report(song)
            if errors:
                sys.exit('FAIL: nothing written')
            os.makedirs(out, exist_ok=True)
            name = re.sub(r'[^\w.-]+', '-', song.plan.get('title', 'score')).strip('-') or 'score'
            pdf = os.path.join(out, name + '.pdf')
            try:
                render_pdf(song, toks, pdf)
            except PlanError:
                if os.path.exists(pdf):
                    os.remove(pdf)                       # our own partial output, in our new folder
                raise
            with open(os.path.join(out, name + '-table.txt'), 'w') as f:
                f.write(bar_table(song, toks) + '\n')
            for v in song.voices:
                with open(os.path.join(out, f'{name}-{v["name"]}.txt'), 'w') as f:
                    f.write(transcription(song, toks, v['name']))
            if shutil.which('pdftoppm'):
                subprocess.run(['pdftoppm', '-r', '110', '-png', pdf, os.path.join(out, name + '-preview')], check=True)
            print(f'OK: {pdf}; every voice reads back as its MIDI notes')
            return
    except (PlanError, KeyError, ValueError) as e:
        sys.exit(f'FAIL: {e}')
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
