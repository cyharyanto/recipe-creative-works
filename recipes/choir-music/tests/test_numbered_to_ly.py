import os
import pytest
import numbered_to_ly as conv
from conftest import SKILL, run


def song(melody, key='Bb', time='4/4', lyrics=None, chords=None):
    text = f'title: T\nkey: {key}\ntime: {time}\nmelody:\n{melody}\n'
    if chords is not None:
        text += f'chords:\n{chords}\n'
    for n, words in enumerate(lyrics or [], 1):
        text += f'lyrics {n}:\n{words}\n'
    return text


def melody_line(ly):
    """The music inside 'melody = { ... }', without the key and time line."""
    body = ly.split('melody = {', 1)[1].split('\n}', 1)[0]
    return ' '.join(l.strip() for l in body.splitlines() if l.strip() and '\\key' not in l)


def build_ok(text):
    ly, table, errors = conv.build(text)
    assert errors == [], errors
    return ly


def test_pitches_in_b_flat_follow_the_key_and_octave_marks():
    ly = build_ok(song("1 3 5 1' | 1, 5, #4 b7 |"))
    assert melody_line(ly).startswith("bes4 d'4 f'4 bes'4 | bes,4 f4 e'4 as'4 |")
    assert '\\key bes \\major' in ly


def test_one_can_be_moved_to_another_octave():
    ly = build_ok('title: T\nkey: C\none: c\'\'\nmelody:\n1 . . . |\n')
    assert "c''1" in melody_line(ly)


def test_one_must_be_the_key_note():
    with pytest.raises(conv.TranscriptionError):
        conv.build('key: C\none: d\'\nmelody:\n1 . . . |\n')


def test_underlines_dots_and_ties_across_the_bar_line():
    ly = build_ok(song("1_ 2_ 3__ 4__ 5_ 6 . | . 5 3 1 |"))
    assert melody_line(ly) == "bes8 c'8 d'16 es'16 f'8 g'2~ | g'4 f'4 d'4 bes4 | \\bar \"|.\""


def test_off_beat_note_over_the_middle_of_the_bar_is_tied_at_beat_three():
    ly = build_ok(song("1_ 2 . 3 ._ |"))
    assert melody_line(ly).startswith("bes8 c'4.~ c'8 d'4. |")


def test_a_bar_that_does_not_add_up_fails_and_names_the_bar():
    ly, table, errors = conv.build(song("1 2 3 4 | 5 6 7 | 1' . . . |"))
    assert ly is None
    assert errors == ['bar 2: 3 beats, expected 4']


def test_pickup_and_short_last_bar():
    ly = build_ok(song("5_ 6_ | 1' . . . | 1' . . |"))
    assert '\\partial 1*1/4' in ly
    assert '\\set Timing.measureLength = #(ly:make-moment 3/4)' in ly


def test_an_opening_dot_and_a_dot_after_a_repeat_sign_are_rests():
    ly = build_ok(song(". 1 2 3 | 4 :| . 3 4 | 5 . . . |"))
    line = melody_line(ly)
    assert line.startswith("r4 bes4 c'4 d'4 | es'4 \\bar \":|.\" r4 d'4 es'4 |")


def test_tied_and_slurred_notes_take_no_syllable():
    text = song("1~ 1 (2 3) | 5 . . . |", lyrics=['Hal -- le | lu |'])
    ly, table, errors = conv.build(text)
    assert errors == []
    assert table[1].split(' | ')[:4] == ['1', '4', '2', '2']


def test_a_syllable_mismatch_fails_with_the_stanza_and_bar():
    text = song("1 2 3 4 | 5 . . . |", lyrics=['a b c d | e |', 'a b c | e |'])
    _, _, errors = conv.build(text)
    assert errors == ['lyrics 2, bar 1: 3 syllables for 4 sung notes']


def test_chords_fill_each_bar_and_are_spelled_for_lilypond():
    ly = build_ok(song("1 2 3 4 | 5 . . . |", chords='Bb*2 Eb/G F7 | Gm7 |'))
    harmonies = ly.split('harmonies = \\chordmode {', 1)[1].split('}', 1)[0]
    assert harmonies.split() == ['bes2', 'es4/g', 'f4:7', '|', 'g1:m7', '|']


@pytest.mark.parametrize('chords, message', [
    ('Bb*3 | F |', 'bar 1: chords fill 3 beats, melody bar has 4'),
    ('Bb | Hm |', 'bar 2: chord "Hm" not understood'),
    ('Bb | Fxyz |', 'quality "xyz" not known'),
    ('Bb |', 'chords: 1 bars, melody has 2'),
])
def test_chord_errors_are_reported(chords, message):
    _, _, errors = conv.build(song("1 2 3 4 | 5 . . . |", chords=chords))
    assert any(message in e for e in errors), errors


def test_voltas_labels_and_two_stanzas():
    text = song('@"Refrain" |: 1 2 3 4 | [1 5 . . . :| [2 1\' . . . ] |.',
                lyrics=['a b c d | e | f |', 'g h i j | k | l |'])
    ly = build_ok(text)
    assert '\\sectionLabel "Refrain"' in ly
    assert "(volta \"1.\")" in ly and "(volta #f) (volta \"2.\")" in ly
    assert 'wordsA = \\lyricmode' in ly and 'wordsB = \\lyricmode' in ly
    assert '\\set stanza = "2."' in ly


def test_reminder_accidentals_are_switched_on():
    assert '\\accidentalStyle modern' in build_ok(song('1 . . . |'))


def test_stanza_names_are_letters_only():
    assert [conv.letters_for(str(n)) for n in (1, 2, 26, 27)] == ['A', 'B', 'Z', 'AA']


def test_the_example_converts_and_matches_its_known_good_output(tmp_path):
    out = tmp_path / 'example.ly'
    code, text = run('numbered_to_ly.py', os.path.join(SKILL, 'assets', 'example-transcription.txt'), out)
    assert code == 0, text
    expected = os.path.join(os.path.dirname(__file__), 'fixtures', 'example.ly')
    with open(expected, encoding='utf-8') as f:
        assert out.read_text(encoding='utf-8') == f.read()


def test_failing_transcription_writes_nothing_and_existing_output_is_kept(tmp_path):
    bad = tmp_path / 'bad.txt'; bad.write_text(song('1 . . . | 2 3 4 | 5 . . . |'), encoding='utf-8')
    out = tmp_path / 'bad.ly'
    code, text = run('numbered_to_ly.py', bad, out)
    assert code == 1 and 'FAIL: bar 2: 3 beats, expected 4' in text
    assert not out.exists()
    good = tmp_path / 'good.txt'; good.write_text(song('1 . . . |'), encoding='utf-8')
    out.write_text('earlier version', encoding='utf-8')
    code, text = run('numbered_to_ly.py', good, out)
    assert code != 0 and 'refusing to overwrite' in text
    assert out.read_text(encoding='utf-8') == 'earlier version'


def test_a_slur_ending_on_a_note_held_over_the_bar_line_closes_once():
    line = melody_line(build_ok(song('1 2 (3 4) | . 5 6 7 |')))
    assert line.startswith("bes4 c'4 d'4( es'4~ | es'4) f'4 g'4 a'4 |")


def test_a_pickup_before_an_opening_repeat_is_its_own_bar():
    ly = build_ok(song('5 |: 1 2 3 4 | 5 . . . :|'))
    assert '\\partial 1*1/4' in ly
    assert melody_line(ly).startswith("\\partial 1*1/4 f'4 \\bar \".|:\" | bes4")


def test_notes_are_free_text_to_the_end_of_the_file():
    text = song('1 . . . |') + 'notes:\nMelody: altos in the refrain\nkey: change at bar 5\nTry 50% softer\n'
    ly = build_ok(text)
    assert 'Melody: altos in the refrain' in ly and 'Try 50% softer' in ly
    assert "bes1" in melody_line(ly)


def test_the_bar_table_keeps_chords_on_their_own_bars_when_one_fails():
    _, table, errors = conv.build(song('1 2 3 4 | 5 6 7 1\' | 1 . . . |', chords='Bb F | Eb*3 | Bb |'))
    assert errors
    assert [row.split(' | ')[-1] for row in table[1:]] == ['Bb F', 'Eb*3', 'Bb']


@pytest.mark.parametrize('text', [song('1 . . . |', chords='Bb*x |'), song('1 . . . |', time='C')])
def test_a_bad_number_is_a_fail_line_not_a_crash(tmp_path, text):
    src = tmp_path / 'in.txt'; src.write_text(text, encoding='utf-8')
    code, out = run('numbered_to_ly.py', src, tmp_path / 'out.ly')
    assert code == 1 and 'FAIL' in out and 'Traceback' not in out


def test_markup_and_labels_are_escaped():
    ly = build_ok(song('@"Verse\\1" ^"Men\\women" 1 . . . |'))
    assert '\\sectionLabel "Verse\\\\1"' in ly
    assert '\\italic "Men\\\\women"' in ly


def test_a_triplet_is_three_notes_in_the_time_of_two():
    text = song('1 3{ 2_ 3_ 4_ } 5 6 |', lyrics=['a b c d e f |'])
    ly, table, errors = conv.build(text)
    assert errors == []
    assert melody_line(ly).startswith("bes4 \\tuplet 3/2 { c'8 d'8 es'8 } f'4 g'4 |")
    assert table[1].split(' | ')[:4] == ['1', '4', '6', '6']


def test_a_triplet_over_the_middle_of_the_bar_is_not_split_at_beat_three():
    line = melody_line(build_ok(song('1 3{ 2 3 4 } 5 |')))
    assert line.startswith("bes4 \\tuplet 3/2 { c'4 d'4 es'4 } f'4 |")


def test_a_dot_inside_a_triplet_holds_its_note():
    line = melody_line(build_ok(song('3{ 1 . 2 } 3 4 |')))
    assert line.startswith("\\tuplet 3/2 { bes2 c'4 } d'4 es'4 |")


@pytest.mark.parametrize('melody, message', [
    ('1 2 3{ 3_ 4_ 5_ | 6_ } 7 . . |', 'bar 1: a triplet must close inside its bar'),
    ('1 3{ 2_ 3_ } 4 5 3{ 6_ } |', "bar 1: a triplet holds three equal notes' worth"),
    ('1 2 3 4 } | 5 . . . |', 'bar 1: "}" closes no triplet'),
    ('1 3{ 2_ 3{ 3_ 4_ } } 5 6 |', 'bar 1: a triplet inside a triplet'),
    ('1 2 3 3{ . 4_ 5_ } |', 'bar 1: a dot holds a note across the edge of a triplet'),
    ('3{ 1_ 2_ 3_ } . 4 5 |', 'bar 1: a dot holds a note across the edge of a triplet'),
])
def test_triplet_mistakes_are_named(melody, message):
    _, _, errors = conv.build(song(melody))
    assert any(e.startswith(message) for e in errors), errors


def test_a_fermata_marks_a_note_or_rest_and_stays_on_the_first_tied_part():
    line = melody_line(build_ok(song('1 2 3 4^ | 5 0^ 6^ . | . 7 1\' . |')))
    assert line.startswith("bes4 c'4 d'4 es'4\\fermata | f'4 r4\\fermata g'2\\fermata~ | g'4 a'4 bes'2 |")


def test_a_fermata_with_a_slur_and_a_tie_keeps_all_three():
    line = melody_line(build_ok(song('(1 2^) 3 4^~ | 4 . . . |')))
    assert line.startswith("bes4( c'4\\fermata) d'4 es'4\\fermata~ | es'1 |")


def test_a_triplet_left_open_at_the_bar_line_is_one_mistake_not_two():
    _, _, errors = conv.build(song('1 2 3{ 3_ 4_ 5_ | 6_ } 7 . . |'))
    assert errors == ['bar 1: a triplet must close inside its bar']


def test_a_triplet_of_a_quarter_and_an_eighth_is_allowed():
    line = melody_line(build_ok(song('3{ 1 2_ } 3 4 5 |')))
    assert line.startswith("\\tuplet 3/2 { bes4 c'8 } d'4 es'4 f'4 |")
