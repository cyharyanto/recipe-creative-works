import glob, hashlib, json, os, shutil, subprocess
from fractions import Fraction as F
import mido
import pytest
import midi_to_numbered as mtn
import numbered_to_ly
import midi_fixtures as fx
from conftest import SKILL, run

ASSETS = os.path.join(SKILL, 'assets')
MIDI = os.path.join(ASSETS, 'example-satb.mid')
PLAN = os.path.join(ASSETS, 'example-plan.json')


def numbered(*args):
    return run('midi_to_numbered.py', *args)


def example_plan(**changes):
    with open(PLAN) as f:
        plan = json.load(f)
    plan.update(changes)
    return plan


def write_plan(tmp_path, plan, name='plan.json'):
    path = tmp_path / name
    path.write_text(json.dumps(plan))
    return path


def song(plan=None, midi=MIDI):
    return mtn.Song(midi, plan or example_plan())


def tokens(s):
    toks, errors, warnings = mtn.analyse(s)
    assert errors == [], errors
    return toks


def bars(s, toks, voice):
    """A voice as typed in numbered notation, bar by bar: '3_ 5_ | 6 . 5_ 4_ | ...'."""
    first = int(s.start // s.bpb) * s.bpb
    out = []
    for bar in range(first, int(s.end), s.bpb):
        out.append(' '.join(t for b in sorted(toks[voice]) if bar <= b < bar + s.bpb for t in toks[voice][b]))
    return ' | '.join(out) + ' |'


def test_the_committed_example_is_the_one_the_fixture_writes(tmp_path):
    fx.example_midi(tmp_path / 'example.mid')
    assert (tmp_path / 'example.mid').read_bytes() == open(MIDI, 'rb').read()


def test_every_voice_of_the_example_reads_as_it_was_written():
    s = song()
    toks = tokens(s)
    for v in 'SATB':
        assert bars(s, toks, v) == fx.EXAMPLE[v], v


def test_bar_positions_count_the_pickup_bar_as_bar_zero():
    s = song()
    assert s.ref(s.beat_of('0:3')) == '0:3' and s.beat_of('0:3') == 2
    assert s.beat_of('1:1') == 3
    assert mtn.Song(MIDI, example_plan(pickup_beats=0, chords={})).beat_of('1:1') == 0


def test_without_the_pickup_the_bar_lines_fall_a_beat_early():
    s = mtn.Song(MIDI, example_plan(pickup_beats=0, chords={}, lyrics={}))
    assert bars(s, tokens(s), 'S').startswith('3_ 5_ 6 . |')
    _, errors, _ = mtn.analyse(mtn.Song(MIDI, example_plan(pickup_beats=0, chords={})))
    assert errors[0].startswith('lyrics 1, bar 1: 2 syllables for 3 sung notes')


def test_octave_dots_follow_the_unmarked_one():
    s = song()
    assert s.number(65, 'S') == (1, 0, 0) and s.number(77, 'S') == (1, 0, 1) and s.number(41, 'B') == (1, 0, -2)
    assert s.number(59, 'T') == (4, 1, -1)              # B natural in F: raised 4, octave below
    high = mtn.Song(MIDI, example_plan(one=77))
    assert bars(high, tokens(high), 'S').startswith("3,_ 5,_ |")


def test_a_rhythm_underlines_cannot_write_is_refused(tmp_path):
    third = F(1, 3)
    notes = [(i * third, third, 60 + i) for i in range(3)] + [(F(1), F(2), 65)]
    path = tmp_path / 'triplet.mid'
    fx.write_midi(path, [('melody', 0, notes)], key='C', time=(3, 4))
    s = mtn.Song(str(path), {'key': 'C', 'time': '3/4', 'voices': [{'name': 'S', 'track': 1}]})
    toks, errors, _ = mtn.analyse(s)
    assert errors and 'S 1:1' in errors[0] and 'cannot write' in errors[0]
    plan = write_plan(tmp_path, {'key': 'C', 'time': '3/4', 'voices': [{'name': 'S', 'track': 1}]})
    out = tmp_path / 'out'
    code, text = numbered('render', path, plan, out)
    assert code != 0 and 'nothing written' in text and not out.exists()


def test_a_track_that_plays_chords_needs_a_pick():
    with pytest.raises(mtn.PlanError, match='plays chords'):
        song(example_plan(voices=[{'name': 'S', 'track': 1, 'pick': 'all'}]))


def test_voices_from_a_chord_track_rest_or_meet_in_unison(tmp_path):
    notes = [(0, 1, 72), (1, 1, 72), (1, 1, 65), (2, 1, 72), (2, 1, 67), (2, 1, 64)]
    path = tmp_path / 'thin.mid'
    fx.write_midi(path, [('upper', 0, notes)], key='C', time=(3, 4))
    plan = {'key': 'C', 'time': '3/4', 'voices': [{'name': 'S', 'track': 1, 'pick': 'top'},
            {'name': 'A', 'track': 1, 'pick': 'second'}, {'name': 'T', 'track': 1, 'pick': 'bottom'}]}
    s = mtn.Song(str(path), plan)
    toks = tokens(s)
    assert [bars(s, toks, v) for v in 'SAT'] == ["1' 1' 1' |", '0 4 5 |', '0 4 3 |']


def test_octave_doubling_is_reported_as_doubling():
    s = song()
    assert any('9 notes are sung by no voice (9 of them an octave from a sung note)' in w for w in s.warnings)


def test_hold_through_rests_only_under_the_same_chord_and_is_printed(tmp_path):
    notes = [(0, 1, 60), (3, 1, 60), (6, 1, 64)]
    melody = [(b, 1, 72) for b in range(9)]
    path = tmp_path / 'gaps.mid'
    fx.write_midi(path, [('s', 0, melody), ('b', 1, notes)], key='C', time=(3, 4))
    plan = {'key': 'C', 'time': '3/4', 'voices': [{'name': 'S', 'track': 1}, {'name': 'B', 'track': 2}],
            'chords': {'1:1': 'C', '2:1': 'C', '2:3': 'G', '3:1': 'C'}, 'hold_through_rests': ['B']}
    s = mtn.Song(str(path), plan)
    assert bars(s, tokens(s), 'B') == '1 . . | 1 . 0 | 3 . . |'
    assert any('previous note is held' in text for _, text in s.editorial)


def test_octave_moves_only_the_passage_and_is_printed():
    s = song(example_plan(octave=[{'voice': 'B', 'from': '2:1', 'to': '2:2', 'shift': 12}]))
    assert bars(s, tokens(s), 'B').split(' | ')[2] == '3, 2, 5,,'
    assert s.editorial == [({'B'}, 'B raised an octave from bar 2 beat 1 to bar 2 beat 2.')]


def test_chords_are_checked_against_the_voices():
    s = song()
    _, _, warnings = mtn.analyse(s)
    assert '2:2 G7: no voice sings D' in warnings
    wrong = song(example_plan(chords={'1:1': 'D'}))
    _, _, warnings = mtn.analyse(wrong)
    assert any(w.startswith('1:1 D: on the beat the voices also sing') for w in warnings)


def test_bad_chords_and_positions_are_refused(tmp_path):
    with pytest.raises(mtn.PlanError, match='not understood'):
        song(example_plan(chords={'1:1': 'Hmaj'}))
    with pytest.raises(mtn.PlanError, match='outside the song'):
        song(example_plan(chords={'9:1': 'F'}))
    with pytest.raises(mtn.PlanError, match='beat must be'):
        song(example_plan(chords={'1:4': 'F'}))
    plan = write_plan(tmp_path, example_plan(chords={'1:1': '?Bb|Gm7'}))
    code, text = numbered('table', MIDI, plan)
    assert code != 0 and 'unresolved chords at 1:1' in text


def test_chord_key_spells_chords_in_the_key():
    s = mtn.Song(MIDI, example_plan(key='Bb', chords={}))
    assert mtn.chord_key(s, 'F7/C') == '5 7 2 4, bass 2'
    assert mtn.chord_key(s, 'Cm/Eb') == '2 4 6, bass 4'
    assert mtn.chord_key(song(), 'G7') == '2 #4 6 1'


def test_draft_suggests_chords_and_refuses_to_overwrite(tmp_path):
    plan = tmp_path / 'draft.json'
    code, text = numbered('draft', MIDI, plan)
    assert code == 0, text
    data = json.loads(plan.read_text())
    assert data['key'] == 'F' and data['time'] == '3/4' and [v['pick'] for v in data['voices']] == ['top', 'second', 'bottom', 'top']
    assert data['chords']                                   # pickup not yet set, so positions are a beat early
    code, text = numbered('draft', MIDI, plan)
    assert code != 0 and 'refusing to overwrite' in text


def test_render_writes_a_new_folder_and_leaves_the_midi_untouched(tmp_path):
    before = hashlib.sha256(open(MIDI, 'rb').read()).hexdigest()
    out = tmp_path / 'v1'
    code, text = numbered('render', MIDI, PLAN, out)
    assert code == 0, text
    assert 'every voice reads back as its MIDI notes' in text
    names = sorted(os.listdir(out))
    assert {'Evening-Hymn.pdf', 'Evening-Hymn-table.txt', 'Evening-Hymn-S.txt', 'Evening-Hymn-B.txt'} <= set(names)
    assert open(out / 'Evening-Hymn.pdf', 'rb').read(5) == b'%PDF-'
    code, text = numbered('render', MIDI, PLAN, out)
    assert code != 0 and 'already holds files' in text
    assert hashlib.sha256(open(MIDI, 'rb').read()).hexdigest() == before


def test_a_song_that_does_not_fit_on_one_page_fails(tmp_path):
    plan = write_plan(tmp_path, example_plan(bars_per_line=1, font_size=30))
    out = tmp_path / 'big'
    code, text = numbered('render', MIDI, plan, out)
    assert code != 0 and 'does not fit on one page' in text
    assert not (out / 'Evening-Hymn.pdf').exists()


def test_transcriptions_read_back_through_the_lead_sheet_converter():
    s = song()
    toks = tokens(s)
    for v in 'SATB':
        ly, table, errors = numbered_to_ly.build(mtn.transcription(s, toks, v))
        assert errors == [], (v, errors)
    ly, _, _ = numbered_to_ly.build(mtn.transcription(s, toks, 'S'))
    assert "\\partial 1*1/4 a'8 c''8 | d''2 c''8 bes'8 | a'4 g'4 c''8 bes'8 |" in ' '.join(ly.split())
    assert 'f4/a g4:7 c4 |' in ' '.join(ly.split())


@pytest.mark.skipif(not shutil.which('lilypond'), reason='LilyPond is not installed')
def test_lilypond_plays_every_voice_as_the_midi(tmp_path):
    s = song()
    toks = tokens(s)
    for v in 'SATB':
        ly, _, _ = numbered_to_ly.build(mtn.transcription(s, toks, v))
        src = tmp_path / f'{v}.ly'
        src.write_text(ly.replace('\\layout', '\\midi { }\n  \\layout', 1))
        subprocess.run(['lilypond', '-s', '-o', str(tmp_path / v), str(src)], check=True)
        played = mido.MidiFile(glob.glob(str(tmp_path / f'{v}.mid*'))[0])
        tracks = []
        for tr in played.tracks:
            now, on, got = 0, {}, []
            for msg in tr:
                now += msg.time
                if msg.type == 'note_on' and msg.velocity > 0:
                    on[msg.note] = now
                elif msg.type in ('note_on', 'note_off') and msg.note in on:
                    start = on.pop(msg.note)
                    got.append((F(start, played.ticks_per_beat) + s.start, F(now - start, played.ticks_per_beat), msg.note))
            tracks.append(sorted(got))
        want = [(a, b, p) for a, b, p in s.events[v] if p is not None]
        assert want in tracks, v


def test_a_wrong_octave_dot_is_caught_by_reading_back(monkeypatch):
    s = song()
    real = s.number
    monkeypatch.setattr(s, 'number', lambda p, v: (lambda d, a, o: (d, a, 0))(*real(p, v)))
    _, errors, _ = mtn.analyse(s)
    assert 'B: the numbers do not read back as the MIDI notes' in errors


def test_a_minor_key_in_the_midi_drafts_its_relative_major():
    assert mtn.major_key('Gm') == 'Bb' and mtn.major_key('Bb') == 'Bb' and mtn.major_key(None) == 'C'


def test_plan_names_and_layout_are_checked():
    with pytest.raises(mtn.PlanError, match='each voice once'):
        song(example_plan(voices=[{'name': 'S', 'track': 1, 'pick': 'top'}] * 2))
    with pytest.raises(mtn.PlanError, match='"X" is not one of the voices'):
        song(example_plan(hold_through_rests=['X']))
    with pytest.raises(mtn.PlanError, match='bars_per_line'):
        song(example_plan(bars_per_line=0))


def test_chord_names_with_flat_signs_reach_the_lead_sheet_spelled_plainly():
    s = song(example_plan(chords={'1:1': 'B♭'}))
    assert s.chords[F(3)] == 'Bb'
    ly, _, errors = numbered_to_ly.build(mtn.transcription(s, tokens(s), 'S'))
    assert errors == []


def test_a_half_beat_pickup_starts_with_a_rest(tmp_path):
    path = tmp_path / 'half.mid'
    fx.write_midi(path, [('s', 0, [(0, F(1, 2), 67), (F(1, 2), 3, 72)])], key='C', time=(3, 4))
    s = mtn.Song(str(path), {'key': 'C', 'time': '3/4', 'pickup_beats': 0.5, 'voices': [{'name': 'S', 'track': 1}]})
    assert bars(s, tokens(s), 'S') == "0_ 5_ | 1' . . |"


def test_lead_writes_the_tune_as_a_lead_sheet(tmp_path):
    out = tmp_path / 'lead v1'
    code, text = numbered('lead', MIDI, PLAN, out)
    assert code == 0, text
    lead = (out / 'Evening-Hymn-lead.txt').read_text()
    assert 'subtitle: Lead Sheet (Piano)' in lead and 'tempo: 90' in lead
    assert 'melody:\n' + fx.EXAMPLE['S'] in lead
    assert 'lyrics 1:\nEve -- ning |' in lead and "notes:\nG7 (bar 2)" in lead
    assert (out / 'Evening-Hymn-lead.ly').read_text().startswith('\\version')
    if shutil.which('lilypond'):
        assert open(out / 'Evening-Hymn-lead.pdf', 'rb').read(5) == b'%PDF-'
    code, text = numbered('lead', MIDI, PLAN, out)
    assert code != 0 and 'already holds files' in text


def test_lead_refuses_words_that_do_not_fit_the_tune(tmp_path):
    plan = write_plan(tmp_path, example_plan(lyrics={'1': 'Eve -- ning | light is | ing on the hill; | qui -- et -- ly we | rest. |'}))
    out = tmp_path / 'lead'
    code, text = numbered('lead', MIDI, plan, out)
    assert code != 0 and 'lyrics 1, bar 1: 2 syllables for 3 sung notes' in text and not out.exists()


def test_lead_takes_its_own_chords_and_any_voice_as_the_tune(tmp_path):
    s = song(example_plan(lead_chords={'0:3': 'F', '1:1': 'Bb', '2:1': 'F', '3:2': 'C', '4:1': 'F'}))
    lead = mtn.transcription(s, tokens(s), 'T', lead=True)
    assert 'chords:\nF | Bb | F | F*1 C*2 | F |' in lead
    assert "melody:\n0 | 1 . 2, | 5, #4, 5, |" in lead
    plan = write_plan(tmp_path, example_plan(tune='X'))
    code, text = numbered('lead', MIDI, plan, tmp_path / 'x')
    assert code != 0 and 'tune "X" is not one of the voices' in text


def test_edits_reach_the_lead_sheet_only_for_the_tune():
    s = song(example_plan(hold_through_rests=['A'], octave=[{'voice': 'S', 'from': '4:1', 'to': '4:1', 'shift': -12}]))
    lead = mtn.transcription(s, tokens(s), 'S', lead=True)
    assert 'S lowered an octave from bar 4 beat 1 to bar 4 beat 1.' in lead and 'previous note is held' not in lead


# ---------- any form to the others: transcriptions to MIDI, and listening files ----------

def assemble(*args):
    return run('transcription_to_midi.py', *args)


def example_parts(tmp_path):
    """The example's four voices, as transcriptions of a choir score in numbered notation."""
    s = song()
    toks = tokens(s)
    files = []
    for v in 'SATB':
        path = tmp_path / f'{v}.txt'
        path.write_text(mtn.transcription(s, toks, v, lead=(v == 'S')))
        files.append(f'{v}={path}')
    return files


def test_a_choir_score_typed_voice_by_voice_becomes_the_same_song(tmp_path):
    out = tmp_path / 'from score'
    code, text = assemble(out, *example_parts(tmp_path))
    assert code == 0, text
    plan = json.loads((out / 'Evening-Hymn-plan.json').read_text())
    assert plan['pickup_beats'] == 1 and plan['tune'] == 'S' and plan['chords'] == example_plan()['chords']
    assert plan['lyrics'] == example_plan()['lyrics'] and 'subtitle' not in plan
    again = mtn.Song(str(out / 'Evening-Hymn.mid'), plan)
    toks = tokens(again)
    for v in 'SATB':
        assert bars(again, toks, v) == fx.EXAMPLE[v], v


def test_a_lead_sheet_typed_as_numbers_gives_a_melody_score(tmp_path):
    lead = tmp_path / 'lead.txt'
    s = song()
    lead.write_text(mtn.transcription(s, tokens(s), 'S', lead=True))
    out = tmp_path / 'from lead'
    code, text = assemble(out, f'Melody={lead}')
    assert code == 0, text
    plan = json.loads((out / 'Evening-Hymn-plan.json').read_text())
    assert [v['name'] for v in plan['voices']] == ['Melody'] and plan['bpm'] == 90
    code, text = numbered('render', out / 'Evening-Hymn.mid', out / 'Evening-Hymn-plan.json', tmp_path / 'score')
    assert code == 0, text


def test_the_tempo_counts_beats_of_the_bottom_number(tmp_path):
    src = tmp_path / 'six.txt'
    src.write_text('title: Six\nkey: F\ntime: 6/8\ntempo: 120\nmelody:\n1 2 3 4 5 6 | 5 . . . . . |\n')
    code, text = assemble(tmp_path / 'out', f'Melody={src}')
    assert code == 0, text
    plan = json.loads((tmp_path / 'out' / 'Six-plan.json').read_text())
    assert plan['bpm'] == 60                                # 120 eighths a minute = 60 quarters
    tempo = next(m.tempo for m in mido.MidiFile(tmp_path / 'out' / 'Six.mid').tracks[0] if m.type == 'set_tempo')
    assert round(mido.tempo2bpm(tempo)) == 60


def test_a_chord_between_beats_is_refused():
    with pytest.raises(mtn.PlanError, match='chords start on a beat'):
        song(example_plan(chords={'1:1': 'Bb', '1:2.5': 'C'}))


def test_a_half_diminished_chord_reaches_the_lead_sheet():
    root, suffix, slash = numbered_to_ly.parse_chord('Bm7b5')
    assert (root, suffix, slash) == ('b', ':m7.5-', '')
    assert mtn.chord_pcs('Bm7b5') == {11, 2, 5, 9}


def test_a_lone_last_bar_joins_the_line_before():
    s = song()                                              # pickup, bars 1 to 3, and a 2-beat last bar
    assert mtn.score_lines(s, 4) == [(s.start, s.end)]
    lines = mtn.score_lines(s, 3)                           # bar 4 alone would make a second line
    assert len(lines) == 1 and lines[0][1] == s.end
    assert len(mtn.score_lines(s, 2)) == 2


def test_the_reading_guide_names_only_a_voice_with_its_own_one():
    plan = example_plan(voices=[dict(v, one=65) for v in example_plan()['voices']])
    plan['voices'][3]['one'] = 53                           # the bass written an octave lower
    notes = mtn.page_notes(song(plan), 'F', '·')
    assert [n for n in notes if 'the unmarked 1 is' in n][1:] == ['B: the unmarked 1 is F3.']


def test_words_over_a_slur_survive_the_trip_through_midi(tmp_path):
    out = tmp_path / 'from lead'
    code, text = assemble(out, f'Melody={os.path.join(ASSETS, "example-transcription.txt")}')
    assert code == 0, text
    plan_path = out / 'Morning-Light-plan.json'
    plan = json.loads(plan_path.read_text())
    assert 'sing _ -- | ing,' in plan['lyrics']['1']           # (7_ 6_) in bar 3 sings "sing" on two notes
    code, text = numbered('render', out / 'Morning-Light.mid', plan_path, tmp_path / 'score')
    assert code == 0, text
    assert 'NOTE: 3 bars per line, so the words fit' in text   # four bars of 4/4 with words are too crowded
    plan_path.write_text(json.dumps(dict(plan, bars_per_line=4)))
    code, text = numbered('render', out / 'Morning-Light.mid', plan_path, tmp_path / 'score 4')
    assert code != 0 and 'need more room' in text and not os.listdir(tmp_path / 'score 4')


def test_voices_that_disagree_on_the_bars_are_refused(tmp_path):
    files = example_parts(tmp_path)
    alto = (tmp_path / 'A.txt').read_text()
    (tmp_path / 'A.txt').write_text(alto.replace('0 | 4 . 7, |', '0 0 | 4 . 7, |'))
    code, text = assemble(tmp_path / 'out', *files)
    assert code != 0 and 'A has other bar lengths than S' in text and not (tmp_path / 'out').exists()
    (tmp_path / 'A.txt').write_text(alto.replace('0 | 4 . 7, |', '0 | 4 . 7, 7, |'))
    code, text = assemble(tmp_path / 'out', *files)
    assert code != 0 and 'A.txt: bar 2: 4 beats, expected 3' in text


def test_listen_plays_the_page_with_one_practice_file_per_voice(tmp_path):
    s = song(example_plan(octave=[{'voice': 'B', 'from': '1:1', 'to': '4:1', 'shift': 12}]))
    out = tmp_path / 'listen'
    plan = write_plan(tmp_path, s.plan)
    code, text = numbered('listen', MIDI, plan, out)
    assert code == 0, text
    assert sorted(os.listdir(out)) == ['Evening-Hymn-choir.mid'] + [f'Evening-Hymn-practice-{v}.mid' for v in 'ABST']
    choir = mido.MidiFile(out / 'Evening-Hymn-choir.mid')
    names = [next(m.name for m in t if m.type == 'track_name') for t in choir.tracks[1:]]
    assert names == ['S', 'A', 'T', 'B', 'Chords (piano)']
    bass = [m.note for m in choir.tracks[4] if m.type == 'note_on']
    assert bass[1] == 46 + 12                               # the edit is heard: B flat raised an octave
    alto = mido.MidiFile(out / 'Evening-Hymn-practice-A.mid')
    loud = {next(m.name for m in t if m.type == 'track_name'): max((m.velocity for m in t if m.type == 'note_on'), default=0)
            for t in alto.tracks[1:]}
    assert loud['A'] > loud['S'] and loud['A'] > loud['B']


def test_words_under_the_tune_need_a_syllable_or_underscore_for_every_note():
    s = song()
    placed, errors = mtn.place_lyrics(s, tokens(s))
    assert errors == [] and [w for _, _, w, _ in placed['1']][:4] == ['Eve', 'ning', 'light', 'is']
    assert [j for _, _, w, j in placed['1'] if w in ('ning', 'ing')] == [True, True]   # also over the bar line
    held = song(example_plan(lyrics={'1': 'Eve _ | light is fad -- | ing on the hill; | qui -- et -- ly we | rest. |'}))
    placed, errors = mtn.place_lyrics(held, tokens(held))
    assert errors == [] and len(placed['1']) == 13 and 'ning' not in [w for _, _, w, _ in placed['1']]


def test_a_triplet_plays_three_notes_in_the_time_of_two_and_a_fermata_as_written():
    import numbered_to_ly as conv
    import transcription_to_midi as t2m
    melody = conv.Melody(conv.tokenize_music(['1 3{ 2_ 3_ 4_ } 5^ . |']), conv.Key('C'), F(1), F(1, 4))
    assert melody.errors == []
    notes, heads, end = t2m.notes(melody)
    assert [(s, d) for s, d, _ in notes] == [(0, 1), (1, F(1, 3)), (F(4, 3), F(1, 3)), (F(5, 3), F(1, 3)), (2, 2)]
    assert end == 4 and heads == [[True] * 5]
