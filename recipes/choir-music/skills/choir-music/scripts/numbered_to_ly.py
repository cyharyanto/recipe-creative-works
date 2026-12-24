#!/usr/bin/env python3
"""Turn a numbered-notation transcription into a LilyPond lead sheet, checking it bar by bar.

usage: numbered_to_ly.py TRANSCRIPTION.txt OUTPUT.ly

The transcription is typed exactly as the score shows it: numbers, octave dots, underlines,
continuation dots, slashed numbers, bar lines, triplets, fermatas. See references/transcription-format.md.

Checks before anything is written (any failure: nothing is written, exit code 1):
  - every bar adds up to the time signature (only the first and last bar may be shorter,
    and a repeat sign may fall inside a bar);
  - in each lyric stanza, every bar has as many syllables as sung notes (tied notes and notes
    inside a slur after its first take no syllable);
  - each chord bar fills its melody bar exactly;
  - every chord name and token is understood;
  - each triplet closes inside its bar, and no dot holds a note across a triplet's edge.
Prints a bar-by-bar table (beats, sung notes, syllables per stanza, chords) for proofreading.
Refuses to overwrite OUTPUT.ly.
"""
import os, re, sys
from fractions import Fraction as F

LETTERS = 'cdefgab'
NATURAL = dict(zip(LETTERS, (0, 2, 4, 5, 7, 9, 11)))
MAJOR = (0, 2, 4, 5, 7, 9, 11)
DURATIONS = {F(3, 2): '1.', F(1): '1', F(3, 4): '2.', F(1, 2): '2', F(3, 8): '4.', F(1, 4): '4',
             F(3, 16): '8.', F(1, 8): '8', F(3, 32): '16.', F(1, 16): '16', F(1, 32): '32'}
CHORD_QUALITIES = {'': '', 'm': ':m', 'min': ':m', '7': ':7', 'm7': ':m7', 'maj7': ':maj7',
                   'M7': ':maj7', 'dim': ':dim', 'dim7': ':dim7', 'aug': ':aug', '+': ':aug',
                   'sus': ':sus4', 'sus4': ':sus4', 'sus2': ':sus2', '7sus4': ':sus4.7',
                   '6': ':6', 'm6': ':m6', 'm7b5': ':m7.5-', '9': ':9', 'add9': ':5.9', 'm9': ':m9'}
NOTE_RE = re.compile(r"^(\()?([#b])?([0-7])('+|,+)?(_*)(\^)?(~)?(\))?$")
TRIPLET = F(2, 3)       # a triplet plays three notes in the time of two
CONT_RE = re.compile(r'^\.(_*)$')


class TranscriptionError(Exception):
    pass


def lily_name(letter, alter):
    """Dutch note names as LilyPond spells them: bes, es, as, fis, eses ..."""
    if alter >= 0:
        return letter + 'is' * alter
    if letter in 'ea':
        return letter + 's' + 'es' * (-alter - 1)
    return letter + 'es' * -alter


def parse_key(text):
    """'Bb', 'B♭', 'Bes', 'Es', 'F#', 'Fis', 'C' -> (letter, alteration)."""
    t = text.strip().replace('♭', 'b').replace('♯', '#')
    m = re.fullmatch(r'([A-Ga-g])(#|b|is|es|s)?', t)
    if not m:
        raise TranscriptionError(f'key "{text}" not understood (examples: Bb, Bes, Es, F#, Fis, C)')
    letter, acc = m.group(1).lower(), m.group(2) or ''
    alter = {'': 0, '#': 1, 'is': 1, 'b': -1, 'es': -1, 's': -1}[acc]
    if acc == 's' and letter not in 'ea':
        raise TranscriptionError(f'key "{text}" not understood')
    return letter, alter


def parse_pitch(text):
    """A LilyPond absolute pitch such as bes, c', fis, -> (letter, alteration, midi)."""
    m = re.fullmatch(r"([a-g])((?:is|es|s)*)('*|,*)", text.strip())
    if not m:
        raise TranscriptionError(f'pitch "{text}" not understood (examples: bes, c\', fis)')
    letter, acc, octs = m.groups()
    alter = acc.count('is') - acc.count('es') - (1 if acc in ('s', 'ses') else 0)
    octave = octs.count("'") - octs.count(',')
    return letter, alter, 48 + 12 * octave + NATURAL[letter] + alter


def default_one(letter, alter):
    """The unmarked 1 sits between G below middle C and F sharp above it."""
    midi = 60 + (NATURAL[letter] + alter) % 12
    return midi - 12 if midi > 66 else midi


class Key:
    def __init__(self, key_text, one_text=None):
        self.letter, self.alter = parse_key(key_text)
        if one_text:
            _, _, self.one = parse_pitch(one_text)
            if (self.one - NATURAL[self.letter] - self.alter) % 12:
                raise TranscriptionError(f'"one: {one_text}" is not the key note of "key: {key_text}"')
        else:
            self.one = default_one(self.letter, self.alter)

    def lily_key(self):
        return lily_name(self.letter, self.alter)

    def pitch(self, degree, accidental, octave_marks):
        """Scale degree (1-7) with raise/lower and octave dots -> LilyPond absolute pitch."""
        midi = self.one + MAJOR[degree - 1] + accidental + 12 * octave_marks
        letter = LETTERS[(LETTERS.index(self.letter) + degree - 1) % 7]
        natural = midi - ((midi - NATURAL[letter]) % 12)      # the letter's natural at or below
        if midi - natural > 6:
            natural += 12
        alter = midi - natural
        octave = natural // 12 - 4
        return lily_name(letter, alter) + ("'" * octave if octave > 0 else ',' * -octave)


def event_length(e):
    """How long a note or rest sounds, in whole notes: its written values, shortened in a triplet."""
    return sum(e['pieces'], F(0)) * e.get('scale', 1)


def split_duration(total):
    """Largest-first pieces that LilyPond can write as one note value each."""
    pieces, left = [], total
    for value in sorted(DURATIONS, reverse=True):
        while left >= value:
            pieces.append(value); left -= value
    if left:
        raise TranscriptionError(f'duration {total} cannot be written')
    return pieces


HEADER_FIELDS = ('title', 'subtitle', 'composer', 'poet', 'arranger', 'key', 'one', 'time', 'tempo')


def parse_header_and_blocks(text):
    """Header fields ("key: Bb") and blocks ("melody:", "chords:", "lyrics 1:", "notes:").
    "%" starts a comment, as in LilyPond."""
    header, blocks, current = {}, {}, None
    for raw in text.splitlines():
        if current == 'notes':          # free text to the end of the file
            blocks['notes'].append(raw.strip())
            continue
        line = raw.split('%', 1)[0].rstrip()
        if not line.strip():
            continue
        m = re.match(r'^([a-z][a-z0-9 ]*?)\s*:\s*(.*)$', line, re.I)
        name = m.group(1).lower() if m and not line[0].isspace() else None
        if name in HEADER_FIELDS:
            header[name] = m.group(2).strip(); current = None
        elif name in ('melody', 'chords', 'notes') or (name and re.fullmatch(r'lyrics \d+', name)):
            current = name; blocks[current] = [m.group(2)] if m.group(2).strip() else []
        elif current is None:
            raise TranscriptionError(f'line outside any block: "{raw.strip()}"')
        else:
            blocks[current].append(line)
    return header, blocks


def tokenize_music(lines):
    text = ' '.join(lines)
    return re.findall(r'[\^@]"[^"]*"|\S+', text)


class Melody:
    BAR_TOKENS = {'|': '|', '||': '||', '|.': '|.', '|:': '.|:', ':|': ':|.', ':|:': ':..:'}

    def __init__(self, tokens, key, measure, unit):
        self.key, self.measure, self.measure_unit = key, measure, unit
        self.bars = []          # per bar: dict(length, sung, items)
        self.errors = []
        self._parse(tokens)

    def _new_bar(self):
        self.bars.append({'length': F(0), 'sung': 0, 'items': []})

    def _parse(self, tokens):
        self._new_bar()
        last = None             # last event; None where a phrase opens (start, repeat sign)
        in_slur = False
        tie_pending = False
        markup = None
        triplet = None          # the open triplet's number, counted from 1; None outside a triplet
        triplets, triplet_start, broken = 0, F(0), False
        for tok in tokens:
            bar = self.bars[-1]
            if tok in self.BAR_TOKENS and triplet is not None:
                self.errors.append(f'bar {len(self.bars)}: a triplet must close inside its bar')
                triplet, broken = None, True    # its "}" in the next bar is part of the same mistake
            if tok in self.BAR_TOKENS:
                bar_full = bar['length'] == self.measure
                is_repeat = tok in ('|:', ':|', ':|:')
                if is_repeat:
                    last = None         # a dot right after a repeat sign opens a phrase: a rest
                if bar['length'] == 0 and is_repeat and len(self.bars) > 1:
                    self.bars[-2]['items'].append(('bar', self.BAR_TOKENS[tok]))
                    continue
                pickup = len(self.bars) == 1 and tok == '|:' and bar['length'] > 0
                if is_repeat and not bar_full and not pickup:
                    bar['items'].append(('bar', self.BAR_TOKENS[tok]))   # repeat sign inside a bar
                    continue
                if tok != '|':
                    bar['items'].append(('bar', self.BAR_TOKENS[tok]))
                self._new_bar()
                continue
            if tok == '3{':
                if triplet is not None:
                    self.errors.append(f'bar {len(self.bars)}: a triplet inside a triplet'); continue
                triplets += 1; triplet, triplet_start, broken = triplets, bar['length'], False
                bar['items'].append(('triplet', '\\tuplet 3/2 {')); continue
            if tok == '}':
                if triplet is None:
                    if not broken:
                        self.errors.append(f'bar {len(self.bars)}: "}}" closes no triplet')
                    broken = False; continue
                try:
                    split_duration(bar['length'] - triplet_start)
                except TranscriptionError:
                    self.errors.append(f'bar {len(self.bars)}: a triplet holds three equal notes\' worth, '
                                       'for example 3{ 5_ 6_ 7_ } or 3{ 5 6_ }')
                triplet = None
                bar['items'].append(('triplet', '}')); continue
            if tok in ('[1', '[2', '[3', ']'):
                bar['items'].append(('volta', tok)); continue
            if tok.startswith('^"'):
                markup = tok[2:-1]; continue
            if tok.startswith('@"'):
                bar['items'].append(('label', tok[2:-1])); continue
            scale = TRIPLET if triplet is not None else F(1)
            cont = CONT_RE.match(tok)
            if cont:
                value = self.measure_unit / (2 ** len(cont.group(1)))
                if last is None:            # a dot that opens a phrase is a rest
                    last = {'rest': True, 'pieces': [value], 'bar': bar, 'start': bar['length'],
                            'scale': scale, 'triplet': triplet}
                    bar['items'].append(('event', last)); bar['length'] += value * scale
                    continue
                if last.get('triplet') != triplet:
                    self.errors.append(f'bar {len(self.bars)}: a dot holds a note across the edge of a '
                                       'triplet; type the note again there and tie it (~)')
                    bar['length'] += value * scale
                    continue
                if last['bar'] is not bar:      # continuation across a bar line: a tie
                    event = dict(last, pieces=[value], bar=bar, start=F(0), markup=None, fermata=False,
                                 slur_open=False, slur_close=last.get('slur_close', False))
                    last['slur_close'] = False      # the slur ends on the held part
                    last['tie_out'] = True
                    bar['items'].append(('event', event)); last = event
                else:
                    last['pieces'].append(value)
                bar['length'] += value * scale
                continue
            m = NOTE_RE.match(tok)
            if not m:
                self.errors.append(f'bar {len(self.bars)}: token "{tok}" not understood'); continue
            open_slur, acc, digit, octs, unders, fermata, tie, close_slur = m.groups()
            value = self.measure_unit / (2 ** len(unders))
            degree = int(digit)
            if degree == 0:
                event = {'rest': True, 'pieces': [value], 'bar': bar, 'start': bar['length'],
                         'fermata': bool(fermata)}
            else:
                marks = (len(octs) if octs and octs[0] == "'" else -len(octs)) if octs else 0
                pitch = self.key.pitch(degree, {'#': 1, 'b': -1, None: 0}[acc], marks)
                sung = not tie_pending and not (in_slur and not open_slur)
                event = {'rest': False, 'pitch': pitch, 'pieces': [value], 'bar': bar,
                         'start': bar['length'],
                         'slur_open': bool(open_slur), 'slur_close': bool(close_slur),
                         'tie_out': bool(tie), 'markup': markup, 'fermata': bool(fermata)}
                markup = None
                if sung:
                    bar['sung'] += 1
                if open_slur:
                    in_slur = True
                if close_slur:
                    in_slur = False
                tie_pending = bool(tie)
            if degree == 0:
                tie_pending = False
            event['scale'], event['triplet'] = scale, triplet
            bar['items'].append(('event', event))
            bar['length'] += value * scale
            last = event
        if triplet is not None:
            self.errors.append(f'bar {len(self.bars)}: a triplet must close inside its bar')
        if not self.bars[-1]['items']:
            self.bars.pop()
        for i, bar in enumerate(self.bars, 1):
            first, final = i == 1, i == len(self.bars)
            if bar['length'] > self.measure or (bar['length'] < self.measure and not (first or final)):
                self.errors.append(f'bar {i}: {fmt_beats(bar["length"], self.measure_unit)} beats, '
                                   f'expected {fmt_beats(self.measure, self.measure_unit)}')

    def lily(self):
        out = []
        n = len(self.bars)
        for i, bar in enumerate(self.bars, 1):
            words = []
            if i == 1 and bar['length'] < self.measure:
                words.append(f'\\partial 1*{bar["length"].numerator}/{bar["length"].denominator}')
            if i == n and n > 1 and bar['length'] < self.measure:
                words.append(f'\\set Timing.measureLength = #(ly:make-moment '
                             f'{bar["length"].numerator}/{bar["length"].denominator})')
            for kind, item in bar['items']:
                if kind == 'bar':
                    words.append(f'\\bar "{item}"')
                elif kind == 'triplet':
                    words.append(item)
                elif kind == 'label':
                    words.append(f'\\sectionLabel "{esc(item)}"')
                elif kind == 'volta':
                    cmd = {'[1': '(volta "1.")', '[2': '(volta #f) (volta "2.")',
                           '[3': '(volta #f) (volta "3.")', ']': '(volta #f)'}[item]
                    words.append(f"\\set Score.repeatCommands = #'({cmd})")
                else:
                    words.append(self._event(item))
            words.append('|')
            out.append('  ' + ' '.join(words))
        return '\n'.join(out)

    def _event(self, e):
        """One note or rest as LilyPond durations. In 4/4 (and other even meters) a value that
        starts off the beat and runs over the middle of the bar is tied there, so beat 3 shows."""
        start, total = e['start'], sum(e['pieces'], F(0))      # written values; a triplet shortens them
        mid = self.measure / 2
        beats = self.measure / self.measure_unit
        if e.get('triplet'):
            pieces = split_duration(total)
        elif beats % 2 == 0 and beats >= 4 and start < mid < start + total and start % self.measure_unit:
            pieces = split_duration(mid - start) + split_duration(start + total - mid)
        else:
            pieces = split_duration(total)
        fermata = '\\fermata' if e.get('fermata') else ''
        if e['rest']:
            return ' '.join(f'r{DURATIONS[p]}' + (fermata if j == 0 else '') for j, p in enumerate(pieces))
        notes = []
        for j, p in enumerate(pieces):
            note = e['pitch'] + DURATIONS[p]
            if j == 0 and e.get('markup'):
                note += f'^\\markup {{ \\italic "{esc(e["markup"])}" }}'
            if j == 0:
                note += fermata
            last_piece = j == len(pieces) - 1
            if not last_piece or e.get('tie_out'):
                note += '~'
            if j == 0 and e.get('slur_open'):
                note += '('
            if last_piece and e.get('slur_close'):
                note += ')'
            notes.append(note)
        return ' '.join(notes)


def fmt_beats(value, unit):
    beats = value / unit
    return str(beats.numerator) if beats.denominator == 1 else f'{float(beats):g}'


def count_syllables(bar_text):
    toks = re.findall(r'"[^"]*"|\S+', bar_text)
    return sum(1 for t in toks if t not in ('--', '__'))


def parse_lyrics(lines):
    text = ' '.join(lines)
    bars = [b for b in text.split('|')]
    if bars and not bars[-1].strip():
        bars.pop()
    return [count_syllables(b) for b in bars], ' '.join(text.replace('|', ' ').split())


def parse_chord(name):
    m = re.fullmatch(r'([A-G])(#|b)?([^/]*)(?:/([A-G])(#|b)?)?', name)
    if not m:
        raise TranscriptionError(f'chord "{name}" not understood')
    root, racc, quality, bass, bacc = m.groups()
    if quality not in CHORD_QUALITIES:
        raise TranscriptionError(f'chord "{name}": quality "{quality}" not known '
                                 f'(known: {", ".join(q or "major" for q in CHORD_QUALITIES)})')
    acc = {'#': 1, 'b': -1, None: 0}
    text = lily_name(root.lower(), acc[racc])
    suffix = CHORD_QUALITIES[quality]
    slash = f'/{lily_name(bass.lower(), acc[bacc])}' if bass else ''
    return text, suffix, slash


def parse_chords(lines, melody):
    text = ' '.join(lines)
    bars = [b.split() for b in text.split('|')]
    if bars and not bars[-1]:
        bars.pop()
    out, errors, names = [], [], []
    if len(bars) != len(melody.bars):
        errors.append(f'chords: {len(bars)} bars, melody has {len(melody.bars)}')
    unit = melody.measure_unit
    for i, (cbar, mbar) in enumerate(zip(bars, melody.bars), 1):
        fixed = F(0)
        parsed = []
        for tok in cbar:
            name, _, beats = tok.partition('*')
            try:
                dur = F(beats) * unit if beats else None
            except ValueError:
                raise TranscriptionError(f'bar {i}: chord "{tok}": beats "{beats}" is not a number')
            if dur is not None:
                fixed += dur
            parsed.append([name, dur])
        free = [p for p in parsed if p[1] is None]
        if free:
            share = (mbar['length'] - fixed) / len(free)
            for p in free:
                p[1] = share
        total = sum((p[1] for p in parsed), F(0))
        names.append(' '.join(cbar))
        if total != mbar['length'] or any(p[1] <= 0 for p in parsed):
            errors.append(f'bar {i}: chords fill {fmt_beats(total, unit)} beats, melody bar has '
                          f'{fmt_beats(mbar["length"], unit)}')
            continue
        words = []
        for name, dur in parsed:
            try:
                pieces = split_duration(dur)
            except TranscriptionError:
                errors.append(f'bar {i}: chord "{name}" lasts {fmt_beats(dur, unit)} beats, which '
                              f'cannot be written; give beats explicitly, for example {name}*2')
                continue
            if name == '-':
                words += [f's{DURATIONS[p]}' for p in pieces]
                continue
            try:
                root, suffix, slash = parse_chord(name)
            except TranscriptionError as e:
                errors.append(f'bar {i}: {e}'); continue
            words.append(f'{root}{DURATIONS[pieces[0]]}{suffix}{slash}')
            words += [f's{DURATIONS[p]}' for p in pieces[1:]]
        out.append('  ' + ' '.join(words) + ' |')
    return '\n'.join(out), errors, names


def letters_for(label):
    """LilyPond variable names take letters only: stanza 1 -> wordsA."""
    n, out = int(label), ''
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def build(text):
    header, blocks = parse_header_and_blocks(text)
    if 'key' not in header or 'melody' not in blocks:
        raise TranscriptionError('the transcription needs at least "key:" and a "melody:" block')
    key = Key(header['key'], header.get('one'))
    m = re.fullmatch(r'\s*(\d+)\s*/\s*(\d+)\s*', header.get('time', '4/4'))
    if not m:
        raise TranscriptionError(f'time "{header["time"]}" not understood (examples: 4/4, 3/4, 6/8)')
    num, den = int(m.group(1)), int(m.group(2))
    unit = F(1, den)
    measure = unit * num
    melody = Melody(tokenize_music(blocks['melody']), key, measure, unit)
    errors = list(melody.errors)

    stanzas = []
    for name in sorted((b for b in blocks if b.startswith('lyrics')), key=lambda b: int(b.split()[1])):
        counts, lyric_text = parse_lyrics(blocks[name])
        label = name.split()[1]
        for i, (c, mbar) in enumerate(zip(counts, melody.bars), 1):
            if c != mbar['sung']:
                errors.append(f'{name}, bar {i}: {c} syllables for {mbar["sung"]} sung notes')
        if len(counts) > len(melody.bars):
            errors.append(f'{name}: {len(counts)} bars of words, melody has {len(melody.bars)}')
        stanzas.append((label, counts, lyric_text))

    chord_text, chord_names = '', []
    if 'chords' in blocks:
        chord_text, chord_errors, chord_names = parse_chords(blocks['chords'], melody)
        errors += chord_errors

    table = ['bar | beats | sung notes | ' + ' | '.join(f'stanza {s[0]} syllables' for s in stanzas)
             + (' | chords' if chord_names else '')]
    for i, mbar in enumerate(melody.bars, 1):
        cells = [str(i), fmt_beats(mbar['length'], unit), str(mbar['sung'])]
        cells += [str(s[1][i - 1]) if i <= len(s[1]) else '' for s in stanzas]
        if chord_names:
            cells.append(chord_names[i - 1] if i <= len(chord_names) else '')
        table.append(' | '.join(cells))
    if errors:
        return None, table, errors

    notes = [n.strip() for n in blocks.get('notes', []) if n.strip()]
    ly = [r'\version "2.24.0"', '#(set-global-staff-size 19)', '',
          '\\header {']
    for field in ('title', 'subtitle', 'poet', 'composer', 'arranger'):
        if header.get(field):
            ly.append(f'  {field} = "{esc(header[field])}"')
    ly += ['  tagline = ##f', '}', '',
           '\\paper {', '  #(set-paper-size "a4")', '  top-margin = 12\\mm  bottom-margin = 12\\mm',
           '  left-margin = 15\\mm right-margin = 15\\mm',
           '  system-system-spacing.basic-distance = #16',
           '  markup-system-spacing.basic-distance = #10', '}', '',
           'melody = {', f'  \\key {key.lily_key()} \\major \\time {num}/{den}']
    if header.get('tempo'):
        ly.append(f'  \\tempo {den} = {header["tempo"]}')
    ly += [melody.lily(), '  \\bar "|."', '}', '']
    if chord_text:
        ly += ['harmonies = \\chordmode {', chord_text, '}', '']
    for label, _, words in stanzas:
        ly += [f'words{letters_for(label)} = \\lyricmode {{',
               f'  \\set stanza = "{label}."' if len(stanzas) > 1 else '', f'  {words}', '}', '']
    ly += ['\\score {', '  <<']
    if chord_text:
        ly.append('    \\new ChordNames { \\set chordChanges = ##f \\harmonies }')
    ly.append('    \\new Staff { \\new Voice = "mel" \\melody }')
    for label, _, _ in stanzas:
        ly.append(f'    \\new Lyrics \\lyricsto "mel" \\words{letters_for(label)}')
    ly += ['  >>', '  \\layout {', '    indent = 0',
           '    \\context { \\Score \\accidentalStyle modern }',
           '    \\context { \\Lyrics \\override LyricSpace.minimum-distance = #1.6',
           '                \\override LyricHyphen.minimum-distance = #0.8 }', '  }',
           '  \\midi { }', '}']
    if notes:
        ly += ['', '\\markup \\vspace #1.5', '\\markup \\small \\column {',
               '  \\line { \\bold "Notes for the pianist" }']
        ly += [f'  \\line {{ "• {esc(n)}" }}' for n in notes]
        ly.append('}')
    return '\n'.join(l for l in ly if l) + '\n', table, []


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1:]
    if os.path.exists(out):
        sys.exit(f'refusing to overwrite {out}: write each version to a new file')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    try:
        ly, table, errors = build(text)
    except TranscriptionError as e:
        sys.exit(f'FAIL: {e}')
    print('\n'.join(table))
    if errors:
        print()
        for e in errors:
            print(f'FAIL: {e}')
        sys.exit(1)
    with open(out, 'x', encoding='utf-8') as f:
        f.write(ly)
    print(f'\nOK: {out}')


if __name__ == '__main__':
    main()
