import sqlite3
from datetime import datetime


DB_NAME = "kumari.db"


def connect():
    return sqlite3.connect(DB_NAME)


# -------------------------
# 테이블 생성
# -------------------------

def create_tables():

    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL,
        xp INTEGER DEFAULT 0,
        level INTEGER DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS emotions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        emotion TEXT,
        score INTEGER,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()



# -------------------------
# 회원가입
# -------------------------

def register_user(username, password):

    conn = connect()
    cur = conn.cursor()

    try:

        cur.execute(
            """
            INSERT INTO users(username,password)
            VALUES(?,?)
            """,
            (username,password)
        )

        conn.commit()

        return True

    except:

        return False

    finally:

        conn.close()



# -------------------------
# 로그인
# -------------------------

def login_user(username,password):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT username
        FROM users
        WHERE username=? AND password=?
        """,
        (username,password)
    )

    result = cur.fetchone()

    conn.close()

    return result is not None



# -------------------------
# 감정 저장
# -------------------------

def save_emotion(username, emotion, score):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO emotions(
            username,
            emotion,
            score,
            date
        )
        VALUES(?,?,?,?)
        """,
        (
            username,
            emotion,
            score,
            datetime.now().strftime("%Y-%m-%d")
        )
    )

    conn.commit()
    conn.close()



# -------------------------
# 감정 불러오기
# -------------------------

def load_emotions(username):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT emotion,score,date
        FROM emotions
        WHERE username=?
        ORDER BY id
        """,
        (username,)
    )

    data = cur.fetchall()

    conn.close()

    return data



# -------------------------
# 경험치
# -------------------------

def add_xp(username, amount):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT xp,level
        FROM users
        WHERE username=?
        """,
        (username,)
    )

    result = cur.fetchone()

    if result:

        xp, level = result

        xp += amount

        while xp >= 100:
            xp -= 100
            level += 1

        cur.execute(
            """
            UPDATE users
            SET xp=?, level=?
            WHERE username=?
            """,
            (
                xp,
                level,
                username
            )
        )

        conn.commit()

    conn.close()



# -------------------------
# 레벨 조회
# -------------------------

def get_user_level(username):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT level,xp
        FROM users
        WHERE username=?
        """,
        (username,)
    )

    result = cur.fetchone()

    conn.close()

    if result:
        return result

    return (1,0)