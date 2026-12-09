"""Beat sheet: for each narration cue, what is on screen and why it is shown that way.
Keyed by cue start time so it stays tied to timeline.CUES. `python -m scivid docs` turns this
into docs/BEAT-SHEET.md."""

BEATS = {
    0.5:  ("Title question. Two pendulums hang still under it.",
           "Open with a question the viewer can answer by guessing; they commit before the reveal."),
    5.3:  ("Both pendulums are released together. A counter under each counts swings. Lengths are labeled 0.25 m and 1 m.",
           "The viewer sees the answer before hearing it. Counters make 'twice as long' something you can read off."),
    10.2: ("The long pendulum's weight grows to a heavier one mid-swing. Its counter keeps the same pace.",
           "Change one thing at a time: only mass changes, and nothing happens to the timing."),
    17.3: ("One line: 'Length sets the beat', with the period formula as a tag.",
           "The formula comes after the viewer has watched it happen, and is never read aloud."),
}
