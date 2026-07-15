import random


EMOTION_KEYWORDS = {

    "행복": [

        "행복","기쁘","웃","즐겁","최고",

        "좋","사랑","칭찬","감사",

        "성공","합격","친구"

    ],

    "기쁨":[

        "설레","뿌듯","만족",

        "재미","편안","희망"

    ],

    "보통":[

        "그냥","평범","보통",

        "무난","괜찮"

    ],

    "불안":[

        "불안","걱정","긴장",

        "시험","떨","스트레스",

        "실수","부담"

    ],

    "슬픔":[

        "슬프","외롭","우울",

        "눈물","상처","힘들",

        "지쳤","속상"

    ],

    "분노":[

        "화","짜증","열받",

        "분노","억울",

        "답답","싫"

    ]

}


BASE_SCORE = {

    "행복":95,

    "기쁨":80,

    "보통":60,

    "불안":40,

    "슬픔":20,

    "분노":10

}


def analyze_emotion(text):

    text = text.lower()

    scores = {}

    for emotion in EMOTION_KEYWORDS:

        scores[emotion] = 0

        for keyword in EMOTION_KEYWORDS[emotion]:

            if keyword in text:

                scores[emotion] += 1

    highest = max(scores.values())

    if highest == 0:

        return "보통", random.randint(55,65)

    emotion = max(

        scores,

        key=scores.get

    )

    base = BASE_SCORE[emotion]

    score = random.randint(

        max(base-5,0),

        min(base+5,100)

    )

    return emotion, score