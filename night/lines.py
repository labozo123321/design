"""An original story-rap, sixteen bars at 150. (id, who, first bar, text, note to the performer)"""
CAST = {
    "me": "A young American man from Chicago, mid twenties, a low, smooth, slightly raspy voice. A relaxed storyteller rapping a crazy true story to his friends over a dark hip hop beat: steady bouncing rhythm, punchy rhymes, clear words, close to the microphone, lots of attitude and character. Rhythmic rap delivery, never like reading aloud.",
    "gran": "An African American grandmother in her late seventies, small, warm, sweet, a little bossy, not out of breath at all. Naturalistic film acting, full of love, very funny because she is so calm.",
}
BARS = [
    ("v1", "me", 0, "True story. I'm walkin' home. Two eyes glowin'. I'm all alone.", "Rapped low and quiet, tense, hooking you in, landing hard on home and alone."),
    ("v2", "me", 2, "I slow down, it slows down too. Heart goin' boom. What would you do?", "Rapped a little faster, nervous, landing hard on too and do. A real question to the listener at the end."),
    ("v3", "me", 4, "So I run. I don't look back. Slap, slap, slap. Yeah, I heard that.", "Rapped with rising energy, urgent, landing hard on back and that."),
    ("v4", "me", 6, "Now it's runnin', and it's fast! Over bins and broken glass!", "Rapped loud, explosive, aggressive, full energy over a huge bass drop, landing hard on fast and glass."),
    ("v5", "me", 8, "Hit the alley, hit a gate. Locked. Of course. Well, this is great.", "First sentence rapped loud and fast, then suddenly flat, dry and deadpan, very funny, landing on gate and great."),
    ("v6", "me", 10, "It walks up. I'm breathin' hard. Reaches in a bag. Oh, God.", "Rapped low and scared, slower, close to the microphone, landing on hard and God."),
    ("v7", "me", 12, "Pulls it out slow. Leans in close.", "Rapped almost in a whisper, drawn out, terrified."),
    ("g1", "gran", 13, "Baby. You forgot your coat.", "Sweet, calm, loving, slightly scolding. She says baby first, warmly, then the rest."),
]
LINES = [(i, w, t, n) for i, w, _, t, n in BARS]
