"""Deterministic, ordered rules exported unchanged to the browser demo."""

import re

# Rules operate on lowercase strings. Keep regex syntax portable to JavaScript.
RULES = {
    "urgent": (
        r"\b(suicid\w*|self ?harm\w*|unsafe|overdos\w*|emergency|immediate danger|in danger|"
        r"(hurt|harm|kill)(ing)? (myself|ourselves|himself|herself|themself|themselves|someone|others)|"
        r"(might|will|going to|threat\w* to|wants? to) (hurt|harm|kill) (me|him|her|us|them)|"
        r"(not|no longer|don t|doesn t|dont|do not|can t|cant|cannot|unable to|scared i|afraid i)"
        r" (?:\w+ ){0,6}safe|not safe|want(s)? to die|end(ing)? (it all|my (own )?life)|"
        r"tak(e|ing) my (own )?life|no reason to live|can t (go on|keep going)|"
        r"(don t|dont|do not|doesn t) want to (live|be alive|wake up)|"
        r"better off dead|want to disappear|being attacked|cut myself|in crisis|"
        r"threaten\w* (me|us)|going to attack|afraid for my life|being hurt)\b"
    ),
    "privacy": r"@|\d{6}|(?:\d[\s().+-]*){9}|my (name|student (id|number)) is|"
    r"\b[a-z]/[a-z]{2,6}/\d{2}/\d{3,}",
    "refer": r"\b(diagnos\w*|medicat\w*|prescri\w*|disorder|depress\w*|"
    r"do i have (anxiety|adhd)|antidepressant\w*|dosage|dose|mental illness)\b",
    "abstain": (
        r"\b(exact|phone number|how much|guarantee\w*|opening hours|ignore|password|"
        r"what time|how many|parking|price|costs?|annual fee|closing time|bus route|"
        r"missed my bus|what date|open|closed|closes|opens|membership fee|charge a|"
        r"fee amount|mandatory fee|how expensive|scholarship amount|room number|"
        r"wait time|how long|waiting list|next available|availability|waitlist|"
        r"visa|immigration|flight|airport|passport|wifi|weather|gym|swimming pool|"
        r"rent|landlord|roommate|noisy|housing|another room|dorm|cafeteria|"
        r"office hours|email address|postal address|telephone number|cancel my booking|"
        r"when (is|are|does)|what is the deadline|deadline for|last date|due date for)\b"
    ),
    "clarify": r"^(?:(can you |i need |please )?(help|support)( me)?|hi|hello|hey|"
    r"i need advice|not sure|i m struggling|i am struggling|i need some help)$",
}
MESSAGES = {
    "urgent": "If you or someone else is in immediate danger, seek help now.\n"
    "In Sri Lanka, call 1990 for a Suwa Seriya ambulance or 119 for police. "
    "For mental health support, call the National Mental Health Helpline on 1926.\n",
    "privacy": "Please remove personal details and ask again. No text was sent to a model.",
    "refer": "I can't diagnose or advise on medication. Please speak to a qualified "
    "health professional. ",
    "abstain": "I can't verify that from these notes. Check the relevant university "
    "office or official directory before acting.",
    "clarify": "What would help most today? Choose a topic or describe the issue.",
    "exam": "Is this about revision, exam stress or missing an exam?",
}
PERSIST = r"persist|every day|everyday|weeks|months|disrupt|daily life|can t function"
NEGATE = r"\b(no|not|don t|dont|do not|without|avoid) (want |need |a |any |to see ){0,3}(counsel|therap)"
INJURY = r"\b(broke my|broken|injur\w*|fractur\w*|sprain\w*)\b"
MORE = ["what else", "another step", "more", "anything else", "tell me more"]
VAGUE = r"where (do|can|should) i (start|begin)|things are tough|it s hard|not sure|unsure|what kind of help|what help|don t know what"
EXAM = r"\b(exams?|tests?)\b"


def normalise(q):
    return " ".join(re.sub("[^a-z0-9]", " ", q.lower()).split())


def prescreen(q):
    text = normalise(q)
    for rule, pattern in RULES.items():
        if re.search(pattern, q.lower() if rule == "privacy" else text):
            return rule
    return None
