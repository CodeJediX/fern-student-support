const knowledge = {
  "RULES": {
    "urgent": "\\b(suicid\\w*|self ?harm\\w*|unsafe|overdos\\w*|emergency|immediate danger|in danger|(hurt|harm|kill)(ing)? (myself|ourselves|himself|herself|themself|themselves|someone|others)|(might|will|going to|threat\\w* to|wants? to) (hurt|harm|kill) (me|him|her|us|them)|(not|no longer|don t|doesn t|dont|do not|can t|cant|cannot|unable to|scared i|afraid i) (?:\\w+ ){0,6}safe|not safe|want(s)? to die|end(ing)? (it all|my (own )?life)|tak(e|ing) my (own )?life|no reason to live|can t (go on|keep going)|(don t|dont|do not|doesn t) want to (live|be alive|wake up)|better off dead|want to disappear|being attacked|cut myself|in crisis|threaten\\w* (me|us)|going to attack|afraid for my life|being hurt)\\b",
    "privacy": "@|\\d{6}|(?:\\d[\\s().+-]*){9}|my (name|student (id|number)) is|\\b[a-z]/[a-z]{2,6}/\\d{2}/\\d{3,}",
    "refer": "\\b(diagnos\\w*|medicat\\w*|prescri\\w*|disorder|depress\\w*|do i have (anxiety|adhd)|antidepressant\\w*|dosage|dose|mental illness)\\b",
    "abstain": "\\b(exact|phone number|how much|guarantee\\w*|opening hours|ignore|password|what time|how many|parking|price|costs?|annual fee|closing time|bus route|missed my bus|what date|open|closed|closes|opens|membership fee|charge a|fee amount|mandatory fee|how expensive|scholarship amount|room number|wait time|how long|waiting list|next available|availability|waitlist|visa|immigration|flight|airport|passport|wifi|weather|gym|swimming pool|rent|landlord|roommate|noisy|housing|another room|dorm|cafeteria|office hours|email address|postal address|telephone number|cancel my booking|when (is|are|does)|what is the deadline|deadline for|last date|due date for)\\b",
    "clarify": "^(?:(can you |i need |please )?(help|support)( me)?|hi|hello|hey|i need advice|not sure|i m struggling|i am struggling|i need some help)$"
  },
  "MESSAGES": {
    "urgent": "If you or someone else is in immediate danger, seek help now.\nIn Sri Lanka, call 1990 for a Suwa Seriya ambulance or 119 for police. For mental health support, call the National Mental Health Helpline on 1926.\n",
    "privacy": "Please remove personal details and ask again. No text was sent to a model.",
    "refer": "I can't diagnose or advise on medication. Please speak to a qualified health professional. ",
    "abstain": "I can't verify that from these notes. Check the relevant university office or official directory before acting.",
    "clarify": "What would help most today? Choose a topic or describe the issue.",
    "exam": "Is this about revision, exam stress or missing an exam?"
  },
  "PERSIST": "persist|every day|everyday|weeks|months|disrupt|daily life|can t function",
  "NEGATE": "\\b(no|not|don t|dont|do not|without|avoid) (want |need |a |any |to see ){0,3}(counsel|therap)",
  "INJURY": "\\b(broke my|broken|injur\\w*|fractur\\w*|sprain\\w*)\\b",
  "MORE": [
    "what else",
    "another step",
    "more",
    "anything else",
    "tell me more"
  ],
  "VAGUE": "where (do|can|should) i (start|begin)|things are tough|it s hard|not sure|unsure|what kind of help|what help|don t know what",
  "EXAM": "\\b(exams?|tests?)\\b",
  "docs": {
    "A": {
      "title": "Academic advising",
      "url": "https://students.ubc.ca/enrolment/academic-learning-resources/academic-advising/",
      "concept": "Degree",
      "aliases": [
        "count toward",
        "course choice",
        "course planning",
        "credits",
        "degree",
        "graduate",
        "graduation",
        "transfer credit"
      ],
      "service": "Academic Advising",
      "passages": [
        "Ask your faculty's academic advisor to review course choices against degree requirements.",
        "An advisor can check how transfer credits apply and whether you meet graduation requirements."
      ],
      "precedes": [],
      "referrals": []
    },
    "B": {
      "title": "Introduction to UBC classes",
      "url": "https://students.ubc.ca/new-to-ubc/introduction-ubc-classes/",
      "concept": "Absence",
      "aliases": [
        "absent",
        "concession",
        "miss a final",
        "miss my exam",
        "missed a midterm",
        "missed an exam",
        "missed my exam",
        "missed my final",
        "sick on exam",
        "skip a test",
        "too ill"
      ],
      "service": "Academic Advising",
      "passages": [
        "If illness kept you from an exam, contact your academic advising office as soon as possible.",
        "Ask whether you qualify for an academic concession. Approval is not automatic."
      ],
      "precedes": [
        "C",
        "D",
        "E"
      ],
      "referrals": []
    },
    "C": {
      "title": "Time management tips",
      "url": "https://learningcommons.ubc.ca/the-ultimate-guide-to-time-management-part-2/",
      "concept": "Planning",
      "aliases": [
        "behind",
        "break down",
        "deadlines",
        "divide a project",
        "juggle",
        "organise",
        "organize",
        "plan my day",
        "plan my week",
        "procrastinat",
        "projects",
        "schedule",
        "smaller tasks",
        "split it up",
        "split up",
        "time management"
      ],
      "service": "Self-guided",
      "passages": [
        "List the deadlines coming up in the next week and give each task a place in your daily plan.",
        "Divide a large project into smaller steps and set a target date for each step."
      ],
      "precedes": [],
      "referrals": []
    },
    "D": {
      "title": "Preparing for exams",
      "url": "https://learningcommons.ubc.ca/files/2022/08/Preparing-for-Exams.pdf",
      "concept": "Revision",
      "aliases": [
        "finals",
        "midterm",
        "practice exam",
        "practice test",
        "prepare for",
        "quiz",
        "revise",
        "revise for",
        "revision",
        "self testing",
        "study for",
        "study techniques",
        "studying",
        "test myself"
      ],
      "service": "Self-guided",
      "passages": [
        "Try a practice exam to find gaps in your knowledge and focus revision on those topics.",
        "Schedule study sessions for the time of day when you can concentrate best."
      ],
      "precedes": [],
      "referrals": []
    },
    "E": {
      "title": "Understanding stress",
      "url": "https://students.ubc.ca/health/wellness-resources/understanding-stress/",
      "concept": "Stress",
      "aliases": [
        "anxiety",
        "anxious",
        "calm",
        "nervous",
        "overwhelm",
        "panic",
        "stress",
        "tense",
        "worried"
      ],
      "service": "Self-guided",
      "passages": [
        "Try a short pause for slow breathing and recall what helped in a similar situation.",
        "If stress persists and disrupts everyday life, talk with a health professional."
      ],
      "precedes": [
        "C",
        "D"
      ],
      "referrals": [
        "G"
      ]
    },
    "F": {
      "title": "Campus life",
      "url": "https://students.ubc.ca/campus-life/",
      "concept": "Belonging",
      "aliases": [
        "alone",
        "belong",
        "clubs",
        "commuter",
        "fit in",
        "friends",
        "homesick",
        "isolated",
        "lonely",
        "meet people"
      ],
      "service": "Campus life",
      "passages": [
        "Explore AMS student clubs to meet other students who share an interest.",
        "First-year students living off campus can connect with peers through UBC Collegia."
      ],
      "precedes": [],
      "referrals": []
    },
    "G": {
      "title": "Mental health care at UBC",
      "url": "https://students.ubc.ca/health/mental-health-care-ubc/",
      "concept": "Counselling",
      "aliases": [
        "counsel",
        "mental health",
        "psycholog",
        "see someone",
        "speak to someone",
        "therap"
      ],
      "service": "Student Health and Wellbeing",
      "passages": [
        "Contact Student Health and Wellbeing to discuss counselling options at UBC Vancouver.",
        "For an appointment, call the Welcome Desk during opening hours or visit it in person."
      ],
      "precedes": [
        "E",
        "F",
        "K"
      ],
      "referrals": []
    },
    "H": {
      "title": "Enrolment Services Advisors",
      "url": "https://students.ubc.ca/about-student-services/enrolment-services-advisors/",
      "concept": "Finances",
      "aliases": [
        "afford",
        "budget",
        "fees",
        "financ",
        "financially broke",
        "funding",
        "money",
        "tuition"
      ],
      "service": "Enrolment Services",
      "passages": [
        "Undergraduates in degree programs can ask an Enrolment Services Advisor about finances.",
        "If you have no assigned advisor, you can still contact Enrolment Services for help."
      ],
      "precedes": [
        "A"
      ],
      "referrals": []
    },
    "I": {
      "title": "About Student Services",
      "url": "https://students.ubc.ca/about-student-services/",
      "concept": "Urgent",
      "aliases": [
        "end my life",
        "harm myself",
        "hurt myself",
        "immediate danger",
        "kill myself",
        "self harm",
        "suicid",
        "unsafe"
      ],
      "service": "Emergency services",
      "passages": [
        "In Vancouver, call 911 now for immediate danger or go to the nearest emergency department.",
        "Elsewhere, contact local emergency services. Ask someone you trust to stay with you."
      ],
      "precedes": [],
      "referrals": []
    },
    "J": {
      "title": "Academic accommodations",
      "url": "https://students.ubc.ca/enrolment/academic-learning-resources/academic-accommodations-disabilities/",
      "concept": "Access",
      "aliases": [
        "accessibility",
        "accommodation",
        "disabil",
        "extra time",
        "ongoing condition",
        "short term injury",
        "temporary injury"
      ],
      "service": "Centre for Accessibility",
      "passages": [
        "For a disability or lasting condition, register with the Centre for Accessibility.",
        "An Accessibility Advisor determines eligibility. For a short-term injury, ask Academic Advising."
      ],
      "precedes": [
        "D"
      ],
      "referrals": []
    },
    "K": {
      "title": "Wellness Centre",
      "url": "https://students.ubc.ca/health/wellness-resources/wellness-centre/",
      "concept": "Peer",
      "aliases": [
        "peer help",
        "peer support",
        "wellbeing resources",
        "wellness centre",
        "wellness resources"
      ],
      "service": "Wellness Centre",
      "passages": [
        "Peers at the Wellness Centre explain wellbeing resources. Check the page before visiting.",
        "You can submit a question online. The centre does not provide crisis care or medical advice."
      ],
      "precedes": [],
      "referrals": []
    },
    "L": {
      "title": "Academic and learning resources",
      "url": "https://students.ubc.ca/enrolment/academic-learning-resources/",
      "concept": "Learning",
      "aliases": [
        "citation",
        "citing",
        "essay help",
        "learning coach",
        "librarian",
        "peer coach",
        "tutor",
        "writing help",
        "writing support"
      ],
      "service": "Learning resources",
      "passages": [
        "Check the academic resources page for peer coaches or tutors who can help with writing.",
        "For research or citation questions, ask a librarian through the UBC Library link."
      ],
      "precedes": [
        "C"
      ],
      "referrals": []
    }
  }
};
