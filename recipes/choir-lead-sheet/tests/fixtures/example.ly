\version "2.24.0"
#(set-global-staff-size 19)
\header {
  title = "Morning Light"
  subtitle = "Lead Sheet (Piano)"
  composer = "Example tune for the choir-lead-sheet recipe"
  tagline = ##f
}
\paper {
  #(set-paper-size "a4")
  top-margin = 12\mm  bottom-margin = 12\mm
  left-margin = 15\mm right-margin = 15\mm
  system-system-spacing.basic-distance = #16
  markup-system-spacing.basic-distance = #10
}
melody = {
  \key d \major \time 4/4
  \tempo 4 = 76
  \partial 1*1/4 a'8 b'8 |
  d''4 cis''8 b'8 a'4 fis'4 |
  g'4. fis'8 e'4 r8 a'8 |
  b'8 b'16 cis''16 d''8 e''8 d''4 cis''8( b'8) |
  a'2. a'8 b'8 |
  d''4 cis''8 b'8 a'4 gis'8 a'8 |
  b'4. a'16 g'16 fis'4 e'4 |
  a8 d'8 e'8 fis'8 e'4. cis'8 |
  d'2. r4 |
  \bar "|."
}
harmonies = \chordmode {
  s4 |
  d1 |
  g2 a2 |
  b2:m g2 |
  a1 |
  d2 a4 e4 |
  g2 d4 a4:7 |
  d2 a2:7 |
  d1 |
}
wordsA = \lyricmode {
  Morn -- ing light up -- on the hill, wa -- ters run -- ning qui -- et -- ly and slow -- ly sing -- ing, all the birds a -- wake to greet the day, and all the hearts that have wait -- ed through the night.
}
\score {
  <<
    \new ChordNames { \set chordChanges = ##f \harmonies }
    \new Staff { \new Voice = "mel" \melody }
    \new Lyrics \lyricsto "mel" \wordsA
  >>
  \layout {
    indent = 0
    \context { \Score \accidentalStyle modern }
    \context { \Lyrics \override LyricSpace.minimum-distance = #1.6
                \override LyricHyphen.minimum-distance = #0.8 }
  }
  \midi { }
}
\markup \vspace #1.5
\markup \small \column {
  \line { \bold "Notes for the pianist" }
  \line { "• E (bar 6) matches the raised fourth (G sharp) in the melody." }
}
