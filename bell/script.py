"""The Bellkeeper, part one, in a minute: who says what, and how it is played.

The narrator is recorded the way a person would record it: whole paragraphs in one breath of acting (READS), not a line at a time,
and never through a voice changer. slices.py finds the lines inside the reads. (id, who, text, seconds of air after it)"""

CAST = {
    "bram": "Male narrator in his early forties. A warm, rich, natural baritone with a slight rasp. He speaks like a gifted storyteller confiding in a friend late at night: conversational, vivid, emotionally alive, with natural rises and falls in pitch, crisp clear diction and a steady, forward-moving pace. Clean, close, professional studio recording.",
    "king": "A young man of twenty five with a light, smooth, spoiled, amused aristocratic English voice. Lazy and charming, used to getting his way. Natural film acting.",
    "giant": "An impossibly deep, slow, ancient male bass voice, huge and gentle, rough as stone, each word heavy. Sad, not evil.",
}

LINES = [
    ("n1", "bram", "There's a giant asleep under our city.", 0.28),
    ("n2", "bram", "For three hundred years, my family's bell has kept him down.", 0.32),
    ("n3", "bram", "My father always finished with three short rings.", 0.90),
    ("n4", "bram", "Then one night, he went down there to check on him, and he never came back up.", 0.45),
    ("n5", "bram", "So now, I ring it.", 0.50),
    ("n6", "bram", "And I've missed every one of my daughter's birthdays.", 0.45),
    ("n7", "bram", "Then we got a new king. And the king liked his sleep.", 0.28),
    ("k1", "king", "Melt it.", 1.58),
    ("n8", "bram", "The first night, I had dinner with my daughter. Best night of my life.", 0.42),
    ("n9", "bram", "The second night, the hills stood up.", 1.10),
    ("n10", "bram", "Everybody ran. I had a hammer, and no bell.", 0.35),
    ("n11", "bram", "So I used his head.", 2.12),
    ("g1", "giant", "You stopped.", 0.30),
    ("b1", "bram", "What?", 0.30),
    ("g2", "giant", "I thought you were all gone. So I let go.", 0.32),
    ("b2", "bram", "Let go of what?", 0.75),
    ("n12", "bram", "He was never asleep. He was holding a door shut.", 0.60),
    ("n13", "bram", "And then, from the other side, something rang back.", 2.45),
    ("n14", "bram", "Three short ones.", 1.00),
]

# the narrator's whole part, read once from top to bottom
READ = "There's a giant asleep under our city. For three hundred years, my family's bell has kept him down. My father always finished with three short rings. Then one night, he went down there to check on him... and he never came back up. So now, I ring it. And I've missed every one of my daughter's birthdays.\n\nThen we got a new king. And the king liked his sleep.\n\nThe first night, I had dinner with my daughter. Best night of my life. The second night... the hills stood up! Everybody ran. I had a hammer, and no bell. So I used his head.\n\nWhat? ... Let go of what?\n\nHe was never asleep. He was holding a door shut. And then, from the other side... something rang back. Three short ones."
SEED = 11
