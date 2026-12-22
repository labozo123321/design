"""Episode 1, "Zero", as a film: who says what, and how it is played.
Each line: (id, who, text, direction, seconds of air after it). `direction` is a note to the actor, not a caption."""

CAST = {
    "wes": "A sixteen year old American boy. Natural, slightly husky low teenage voice, a little nasal, close to the microphone. He sounds like a real kid in an indie film, never like a narrator or an announcer.",
    "mom": "An American woman in her early forties, a nurse coming off a long shift. Warm, low, slightly rough alto voice. Naturalistic film acting, intimate, never theatrical.",
    "june": "A seven year old American girl. High, small, clear, slightly breathy real child's voice with a tiny lisp. Matter-of-fact and curious, like a real child in a film, not a cartoon.",
    "pop": "An American man in his seventies. Deep, gravelly, soft, tired voice with a slow Southern warmth. Naturalistic film acting.",
    "dee": "An American woman in her late thirties, loud, funny and affectionate, a big bright raspy voice with a smile in it. Naturalistic comedy film acting.",
    "miles": "A sixteen year old American boy, softer and higher than most, a little breathy, a nice kid with no spine. Natural, close, like an indie film.",
    "kid1": "A sixteen year old American boy with a lighter, quick voice, talking low to a friend in a school hallway.",
    "kid2": "A sixteen year old American girl with a dry, bored, quiet voice, talking low to a friend in a school hallway.",
}

LINES = [
    # 1. the kitchen, the night before the funeral
    ("m1", "mom", "There has to be one.", "Under her breath, exhausted, searching, holding herself together.", 0.9),
    ("p1", "pop", "Honey. It's late.", "Very gentle and quiet, worried about her.", 0.35),
    ("m2", "mom", "Four thousand pictures. And he's not in a single one?", "Her voice starts steady and cracks. She is about to cry and fights it. The last words almost break.", 1.0),
    ("p2", "pop", "He was always the one holding the camera.", "Slow, quiet, heartbroken, almost a whisper. An old man who lost his son.", 1.6),
    ("w1", "wes", "The picture at my dad's funeral was his driver's license.", "Flat, quiet, numb. He is telling you something he has never told anyone. No self pity.", 0.7),
    ("w2", "wes", "That's all we had.", "Quieter still, a small bitter breath of a laugh, then nothing.", 2.4),
    # 2. the yard, two years later
    ("d1", "dee", "Wes! Get in the picture!", "Shouting across a back yard, laughing, happy.", 0.25),
    ("w3", "wes", "I'm good! I'll take it.", "Calling back, easy, a bit too quick, a smile he puts on.", 0.3),
    ("d2", "dee", "You always take it!", "Shouting back, teasing, half laughing, half meaning it.", 1.3),
    # 3. the hallway: the joke, and whose it was
    ("k1", "kid1", "Yo. That's him.", "Hushed and gleeful, nudging a friend, about to laugh.", 0.12),
    ("k2", "kid2", "That's who we put up for prom king?", "Delighted disbelief, breaking into a laugh on the last words. Cruel without meaning it.", 0.15),
    ("k3", "kid1", "Bro, he's gonna think it's real.", "Laughing so hard he can barely get it out, trying to keep his voice down.", 1.5),
    ("w14", "wes", "Miles. Tell me it wasn't you.", "Quiet, shaky, already knows the answer. Pleading with his only friend. A long gap after the name.", 0.9),
    ("f1", "miles", "It's just a joke, man.", "Weak, guilty, cannot look at him, a nervous half laugh that dies.", 0.7),
    ("f2", "miles", "They said I could sit with them.", "Very quiet and ashamed. The truth. He knows how bad it is.", 2.8),
    # 4. the kitchen again
    ("j1", "june", "Wes? Which one are you in?", "Busy, curious, looking through photos on a table.", 0.4),
    ("w4", "wes", "Keep looking.", "Distracted, not really listening, light.", 0.9),
    ("j2", "june", "I looked at all of them.", "Simple and honest. A little puzzled. Slow.", 2.0),
    ("j3", "june", "It's okay. I put you in.", "Kind, proud of herself, comforting him.", 1.5),
    ("w5", "wes", "Why am I smiling?", "Soft, caught off guard, trying to make it a joke, his throat tight.", 0.8),
    ("j4", "june", "So I know what it looks like.", "Completely innocent and matter-of-fact. She does not know it hurts.", 2.6),
    # 5. the fridge, that night
    ("m3", "mom", "You're just like him, you know.", "Tender, tired, late at night, almost whispering, a sad smile.", 0.6),
    ("w6", "wes", "What, taking pictures?", "Quiet, a little defensive, shrugging it off.", 0.8),
    ("m4", "mom", "Hiding.", "One word, very soft, full of love. It hurts her to say it.", 2.6),
    # 6. his room, talking to his phone
    ("w7", "wes", "They put me up for prom king. As a joke.", "Alone at night, recording himself on his phone. Exhales first. Low, hurt, holding it down.", 0.6),
    ("w8", "wes", "My best friend did it.", "Barely gets it out. The part that actually hurts. Voice almost breaks, then goes flat.", 1.3),
    ("w15", "wes", "They wanted a king. Okay.", "Slow. Something in him turns cold and calm. The last word is quiet, final, dangerous.", 0.8),
    ("w16", "wes", "In a hundred days, nobody in that building laughs unless I laugh first.", "Low, cold, certain, slow. No shouting. Every word is a promise. Quiet power.", 1.0),
    ("w9", "wes", "I don't even know where to start. So you choose.", "The coldness drops and he is a kid again. An honest, tired half laugh on the first sentence. Then straight at us, quiet, meaning it.", 0.35),
    ("w10", "wes", "Option A. My aunt cuts my hair.", "Dry, already regretting it.", 0.25),
    ("d3", "dee", "Baby, I do poodles all day. How hard can you be?", "Cheerful, confident, very funny, no idea why he is worried.", 0.6),
    ("w11", "wes", "Or B. My grandpa trains me. Five a.m. Every day.", "Dread, slow, as if reading a prison sentence.", 0.5),
    ("p3", "pop", "That was the warm-up. Kings don't sleep in.", "Bright, brisk, enjoying himself, an old army sergeant with a dry sense of humor. Not sad at all.", 0.6),
    ("w12", "wes", "I'd honestly rather have the poodle thing.", "Deadpan, fast, under his breath, very funny.", 1.2),
    # 7. the camera
    ("j5", "june", "Wes? Dad's camera still has film in it.", "Whispering from a dark doorway, curious, a little afraid she is in trouble.", 0.9),
    ("w13", "wes", "What?", "Barely a breath. His whole body goes still.", 0.8),
    ("j6", "june", "Who's on it?", "Whisper, innocent, full of wonder.", 3.6),
]
