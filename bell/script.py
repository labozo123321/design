"""The Bellkeeper, part one, in a minute: who says what, and how it is played.

The narrator is recorded the way a person would record it: whole paragraphs in one breath of acting (READS), not a line at a time,
and never through a voice changer. slices.py finds the lines inside the reads. (id, who, text, seconds of air after it)"""

CAST = {
    "bram": "",  # chosen by audition: see READS
    "king": "A young man of twenty five with a light, smooth, spoiled, amused aristocratic English voice. Lazy and charming, used to getting his way. Natural film acting.",
    "giant": "An impossibly deep, slow, ancient male bass voice, huge and gentle, rough as stone, each word heavy. Sad, not evil.",
}

LINES = [
    ("n1", "bram", "There's a giant asleep under our city.", .35),
    ("n2", "bram", "For three hundred years, my family's bell has kept him down.", .40),
    ("n3", "bram", "My father always finished with three short rings.", 1.00),
    ("n4", "bram", "Then one night, he went down there to check on him, and he never came back up.", .55),
    ("n5", "bram", "So now, I ring it.", .60),
    ("n6", "bram", "And I've missed every one of my daughter's birthdays.", .55),
    ("n7", "bram", "Then we got a new king. And the king liked his sleep.", .35),
    ("k1", "king", "Melt it.", 1.75),
    ("n8", "bram", "The first night, I had dinner with my daughter. Best night of my life.", .55),
    ("n9", "bram", "The second night, the hills stood up.", 1.35),
    ("n10", "bram", "Everybody ran. I had a hammer, and no bell.", .45),
    ("n11", "bram", "So I used his head.", 2.45),
    ("g1", "giant", "You stopped.", .35),
    ("b1", "bram", "What?", .35),
    ("g2", "giant", "I thought you were all gone. So I let go.", .40),
    ("b2", "bram", "Let go of what?", .90),
    ("n12", "bram", "He was never asleep. He was holding a door shut.", .70),
    ("n13", "bram", "And then, from the other side, something rang back.", 2.45),
    ("n14", "bram", "Three short ones.", 1.0),
]
