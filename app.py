import streamlit as st
import pandas as pd
import plotly.express as px
import random

import database

print("DATABASE PATH:", database.__file__)
print("HAS LEVEL:", hasattr(database, "get_user_level"))

from emotion_ai import analyze_emotion


# ===========================
# 기본 설정
# ===========================

st.set_page_config(
    page_title="🌉 Kumari Bridge",
    page_icon="🌉",
    layout="wide"
)

database.create_tables()


# ===========================
# Session State
# ===========================

if "login" not in st.session_state:
    st.session_state.login = False

if "username" not in st.session_state:
    st.session_state.username = ""


# ===========================
# 제목
# ===========================

st.title("🌉 Kumari Bridge")

st.caption(
    "퇴임 쿠마리 아동의 정서 회복과 사회 적응을 돕는 AI 정서 지원 프로그램"
)
# ===========================
# 로그인 / 회원가입 화면
# ===========================

def show_login():

    st.subheader("🔐 로그인")

    mode = st.radio(
        "",
        ["로그인", "회원가입"],
        horizontal=True
    )

    username = st.text_input("아이디")

    password = st.text_input(
        "비밀번호",
        type="password"
    )

    if mode == "회원가입":

        if st.button("회원가입"):

            if username.strip() == "" or password.strip() == "":

                st.warning("아이디와 비밀번호를 입력하세요.")

            else:

                if database.register_user(username, password):

                    st.success("회원가입이 완료되었습니다.")

                else:

                    st.error("이미 존재하는 아이디입니다.")

    else:

        if st.button("로그인"):

            if database.login_user(username, password):

                st.session_state.login = True

                st.session_state.username = username

                st.rerun()

            else:

                st.error("아이디 또는 비밀번호가 올바르지 않습니다.")
                # ===========================
# 메인 화면
# ===========================

def show_home():

    col1, col2 = st.columns([8, 2])

    with col1:

        st.subheader(
            f"👋 {st.session_state.username}님 환영합니다."
        )

    with col2:

        if st.button("로그아웃"):

            st.session_state.login = False
            st.session_state.username = ""

            st.rerun()

    st.divider()

    st.subheader("💭 오늘의 감정 기록")

    user_text = st.text_area(

        "오늘 있었던 일이나 현재 기분을 자유롭게 적어주세요.",

        height=180,

        placeholder="예) 오늘 친구와 즐거운 시간을 보내 기분이 좋았다."

    )

    analyze_btn = st.button("🤖 AI 감정 분석")

    return user_text, analyze_btn
    # ===========================
# 감정 분석
# ===========================

def analyze_and_save(user_text, analyze_btn):

    if not analyze_btn:
        return None, None

    if user_text.strip() == "":

        st.warning("내용을 입력해주세요.")

        return None, None

    emotion, score = analyze_emotion(user_text)

    database.save_emotion(
        st.session_state.username,
        emotion,
        score
    )

    icons = {

        "행복": "😄",
        "기쁨": "😊",
        "보통": "😐",
        "불안": "😟",
        "슬픔": "😢",
        "분노": "😠"

    }

    st.success("AI 감정 분석이 완료되었습니다.")

    st.markdown(
        f"## {icons.get(emotion,'🙂')} {emotion}"
    )

    st.metric(
        "감정 점수",
        f"{score}점"
    )

    st.progress(max(0, min(score / 100, 1)))
    return emotion, score
    # ===========================
# 감정 기록 및 그래프
# ===========================

def show_records():

    st.divider()

    st.subheader("📒 감정 기록")

    records = database.load_emotions(
        st.session_state.username
    )

    if len(records) == 0:

        st.info("아직 저장된 감정 기록이 없습니다.")

        return None, None

    df = pd.DataFrame(

        records,

        columns=[
            "감정",
            "점수",
            "날짜"
        ]

    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("📈 감정 변화")

    fig = px.line(

        df,

        x="날짜",

        y="점수",

        markers=True,

        title="감정 변화"

    )

    fig.update_layout(

        xaxis_title="날짜",

        yaxis_title="감정 점수",

        hovermode="x unified"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    latest_emotion = df.iloc[-1]["감정"]

    latest_score = float(df.iloc[-1]["점수"])

    return latest_emotion, latest_score
    # ===========================
# AI 상담
# ===========================

def show_ai_advice(latest_score):

    if latest_score is None:
        return

    st.divider()

    st.subheader("🤖 AI 상담")

    if latest_score >= 80:

        st.success("""
😊 현재 매우 긍정적인 감정 상태입니다.

• 지금의 좋은 기분을 계속 유지해 보세요.
• 오늘 감사했던 일을 기록해 보세요.
• 주변 사람과 기쁨을 함께 나누어 보세요.
""")

    elif latest_score >= 60:

        st.info("""
🙂 안정적인 감정 상태입니다.

• 새로운 활동에 도전해 보세요.
• 친구와 대화를 나누어 보세요.
• 충분한 휴식을 취해 보세요.
""")

    elif latest_score >= 40:

        st.warning("""
😟 약간의 불안감이 감지되었습니다.

• 심호흡을 5번 해보세요.
• 가벼운 산책을 추천합니다.
• 믿을 수 있는 사람과 이야기해 보세요.
""")

    else:

        st.error("""
😢 많이 힘든 하루였던 것 같습니다.

• 오늘은 충분히 쉬어 주세요.
• 가까운 사람에게 마음을 이야기해 보세요.
• 필요하다면 선생님이나 상담사에게 도움을 요청하세요.
""")
# ===========================
# 쿠마리 성장 미션
# ===========================

def show_growth_mission():

    st.divider()

    st.subheader("🌱 오늘의 쿠마리 성장 미션")

    missions = [

        "오늘 감사했던 일 한 가지 적기",

        "나의 장점 한 가지 적어보기",

        "가족 또는 친구에게 따뜻한 말 한마디 하기",

        "오늘 가장 행복했던 순간 떠올리기",

        "새로운 목표 하나 세우기",

        "오늘의 감정을 그림이나 글로 표현하기",

        "10분 동안 산책하기",

        "좋아하는 음악 한 곡 듣기",

        "오늘 나를 칭찬해 보기",

        "내일 하고 싶은 일 하나 적기"

    ]

    mission = random.choice(missions)

    st.info(f"### 🌱 오늘의 미션\n\n{mission}")

    if st.button("✅ 미션 완료"):

        database.add_xp(
            st.session_state.username,
            10
        )

        st.success("🎉 경험치 +10 획득!")

        st.balloons()

    level = 1
    xp = 0

    st.divider()

    st.subheader("🏅 성장 레벨")

    st.metric(
        "현재 레벨",
        f"Lv.{level}"
    )

    st.progress(min(xp / 100, 1.0))

    st.caption(
        f"현재 경험치 : {xp} XP"
    )
    # ===========================
# AI 감정 리포트
# ===========================

def show_report(latest_emotion, latest_score):

    if latest_emotion is None or latest_score is None:
        return

    st.divider()

    st.subheader("📄 AI 감정 리포트")

    if st.button("📄 리포트 생성"):

        report = f"""
==============================
🌉 Kumari Bridge 감정 리포트
==============================

사용자 : {st.session_state.username}

현재 감정 : {latest_emotion}

감정 점수 : {latest_score}점


[AI 분석 결과]

"""

        if latest_score >= 80:

            report += """
현재 긍정적인 감정 상태입니다.

좋은 감정을 유지하고,
행복했던 순간을 기록하는 습관을 추천합니다.
"""

        elif latest_score >= 60:

            report += """
비교적 안정적인 상태입니다.

새로운 활동과 사람들과의 소통을
계속 시도해 보세요.
"""

        elif latest_score >= 40:

            report += """
약간의 스트레스와 불안이 감지되었습니다.

휴식과 주변 사람과의 대화를 추천합니다.
"""

        else:

            report += """
현재 감정적으로 어려운 상태일 수 있습니다.

혼자 고민하지 말고 주변의 도움을 받아보세요.
"""

        report += """

---------------------------------

🌱 Kumari Bridge
AI Emotional Support System
"""

        st.text_area(
            "생성된 감정 리포트",
            report,
            height=300
        )
        # ===========================
# 오늘의 응원 메시지
# ===========================

def show_encouragement():

    st.divider()

    st.subheader("🌸 오늘의 응원 한마디")

    messages = [

        "오늘도 충분히 잘하고 있습니다. 😊",

        "작은 변화가 큰 성장으로 이어집니다. 🌱",

        "천천히 가도 괜찮습니다. 당신의 속도가 있습니다. 🌈",

        "새로운 시작은 새로운 가능성을 만듭니다. ✨",

        "당신의 노력은 반드시 의미 있는 결과를 만듭니다. 💙",

        "어제보다 조금 더 성장한 자신을 칭찬해주세요. ⭐",

        "힘든 순간도 성장하는 과정입니다. 🌉"

    ]

    st.success(
        random.choice(messages)
    )

    st.divider()

    st.caption(
        "© 2026 Kumari Bridge | AI Emotional Support System"
    )
    # ===========================
# 프로그램 실행 연결
# ===========================

def main():

    if not st.session_state.login:

        show_login()

    else:

        user_text, analyze_btn = show_home()

        analyze_and_save(
            user_text,
            analyze_btn
        )

        latest_emotion, latest_score = show_records()

        show_ai_advice(
            latest_score
        )

        show_growth_mission()

        show_report(
            latest_emotion,
            latest_score
        )

        show_encouragement()


# ===========================
# 실행
# ===========================

if __name__ == "__main__":

    main()