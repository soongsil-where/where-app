"""오늘 어디 가지? - 숭실대 교내 장소 추천 앱 (Streamlit)
실행:  pip install streamlit folium pandas numpy
       streamlit run app.py
"""
import os
import csv
from html import escape
import base64
import functools
from datetime import datetime
import numpy as np
import pandas as pd
import folium
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="오늘 어디 가지? : SSU SPOT", page_icon="📍", layout="wide")

# ───────────── 데이터 (기존 코드 그대로) ─────────────
columns = ["조용함", "사람없음", "개방감", "자연", "휴식성", "교류성", "공부",
           "수다", "혼자", "산책", "배달", "실내", "야외"]
rows = [
    ("안익태 앞 테이블", 3, 2, 5, 4, 3, 4, 2, 5, 3, 2, 5, 0, 5),
    ("안익태 1층", 4, 5, 2, 1, 4, 2, 3, 1, 5, 0, 0, 5, 0),
    ("돌계단(슈파크)", 2, 4, 4, 4, 4, 3, 1, 5, 5, 2, 5, 0, 5),
    ("나무계단", 4, 4, 3, 2, 5, 3, 2, 5, 3, 1, 5, 0, 5),
    ("축구장 보이는 테이블", 4, 5, 5, 4, 5, 3, 2, 4, 2, 2, 5, 0, 5),
    ("도서관 뒤 산책로", 5, 4, 3, 5, 5, 2, 1, 3, 5, 5, 1, 0, 5),
    ("형남홀", 4, 1, 3, 0, 5, 4, 5, 5, 5, 0, 0, 5, 0),
    ("형공 맨 위층 야외계단", 5, 5, 5, 3, 4, 2, 2, 2, 5, 2, 1, 0, 5),
    ("축구장 관중석 의자", 4, 5, 5, 4, 5, 2, 2, 2, 5, 2, 2, 0, 5),
    ("형공 바테이블", 3, 3, 3, 1, 4, 5, 3, 2, 5, 1, 1, 5, 0),
    ("나무계단 맨 위층 공터 테이블", 5, 5, 4, 2, 5, 4, 2, 4, 4, 1, 5, 0, 5),
    ("전산관 뒤 돌 테이블", 5, 4, 4, 4, 5, 4, 2, 4, 4, 3, 4, 0, 5),
    ("카페잉", 2, 3, 3, 1, 5, 2, 5, 4, 5, 1, 0, 5, 0),
    ("미래관 1층 소파", 4, 5, 2, 1, 5, 2, 2, 2, 5, 1, 1, 5, 0),
    ("피라미드 밑 쿱스켓", 3, 3, 1, 1, 4, 5, 2, 5, 4, 1, 0, 5, 0),
    ("학생회관 쿱스켓", 2, 2, 4, 1, 3, 5, 1, 5, 2, 1, 2, 5, 0),
    ("뚜레쥬르", 3, 3, 3, 1, 4, 4, 4, 4, 3, 1, 2, 5, 0),
    ("숭실포레스트", 4, 3, 4, 0, 5, 3, 4, 2, 4, 0, 1, 5, 0),
    ("도서관 세미나실", 5, 4, 2, 0, 2, 3, 5, 2, 4, 1, 0, 5, 0),
    ("도서관 1층 홀", 3, 2, 5, 1, 3, 4, 4, 2, 4, 0, 0, 5, 0),
    ("도서관 앞 테이블", 3, 2, 4, 3, 4, 3, 3, 3, 4, 2, 2, 0, 5),
    ("진리관 1층 테이블", 4, 5, 3, 2, 4, 2, 3, 3, 4, 1, 3, 0, 5),
    ("피라미드", 5, 3, 2, 0, 2, 1, 5, 0, 5, 0, 0, 5, 0),
    ("도서관", 5, 2, 2, 0, 2, 2, 5, 0, 4, 0, 0, 5, 0),
]
places = [dict(zip(["장소"] + columns, r)) for r in rows]

locations = {
    "안익태 앞 테이블": [37.49582977701373, 126.9551163612237],
    "안익태 1층": [37.49574039851084, 126.95504781590836],
    "돌계단(슈파크)": [37.49616625251122, 126.95501925932507],
    "나무계단": [37.49704481663428, 126.95824120300692],
    "축구장 보이는 테이블": [37.49687883060155, 126.95587013023776],
    "도서관 뒤 산책로": [37.496129760838855, 126.95889536403563],
    "형남홀": [37.49580065201149, 126.95608860043693],
    "형공 맨 위층 야외계단": [37.49574957857444, 126.95649599823626],
    "축구장 관중석 의자": [37.49760773340338, 126.95605666644484],
    "형공 바테이블": [37.495786124137446, 126.95595810697952],
    "나무계단 맨 위층 공터 테이블": [37.49696931588163, 126.95844183252731],
    "전산관 뒤 돌 테이블": [37.49557522660579, 126.95972824438839],
    "미래관 1층 소파": [37.49558287389538, 126.95845358314823],
    "피라미드 밑 쿱스켓": [37.49602669635794, 126.95814192295074],
    "학생회관 쿱스켓": [37.497137112436384, 126.9568554379535],
    "뚜레쥬르": [37.49732966864644, 126.95682325144531],
    "숭실포레스트": [37.496887953712644, 126.95821730652293],
    "도서관 1층 홀": [37.49622572542294, 126.95853151578685],
}

emotions = {
    "기분 좋음": {"교류성": 2, "개방감": 2}, "슬픔": {"조용함": 3, "휴식성": 2},
    "화남": {"사람없음": 2, "산책": 3}, "쓸쓸함": {"자연": 2, "휴식성": 2},
    "피곤함": {"휴식성": 4, "조용함": 2}, "불안함": {"조용함": 3, "사람없음": 2, "혼자": 1},
    "무기력함": {"자연": 2, "산책": 2, "개방감": 2},
}
emoji = {"기분 좋음": "😄", "슬픔": "😢", "화남": "😠", "쓸쓸함": "😔", "피곤함": "😴",
         "불안함": "😰", "무기력함": "🥱"}
# 감정을 '공간 욕구'로 묶어서 설명 (감정이 많아도 욕구는 몇 가지로 정리됨)
emotion_need = {"기분 좋음": "활력 유지", "슬픔": "회복", "화남": "진정", "쓸쓸함": "위로·연결",
                "피곤함": "회복", "불안함": "진정", "무기력함": "환기"}
activities = {  # 무엇을 하고 싶나요? (활동만)
    "공부": {"공부": 4, "조용함": 2}, "팀플·대화": {"수다": 3, "교류성": 2},
    "쉬기·멍때리기": {"휴식성": 3}, "식사·간식": {"배달": 4}, "산책": {"산책": 4, "자연": 2},
}
companions = {  # 누구와 함께인가요?
    "혼자": {"혼자": 3, "사람없음": 1}, "친구와": {"수다": 2, "교류성": 2},
    "여럿이(팀)": {"수다": 2, "교류성": 1, "개방감": 1},
}
moods = {  # 어떤 분위기? (최대 2개)
    "조용한": {"조용함": 3}, "한적한": {"사람없음": 3}, "자연과 가까운": {"자연": 3},
    "탁 트인": {"개방감": 3}, "아늑한": {"휴식성": 2, "조용함": 1}, "활기찬": {"교류성": 3},
}
placements = ["상관없음", "실내", "야외"]
slots = ["오전", "점심", "오후", "저녁", "수업 전후"]
seasons = ["평소", "시험기간"]
food = ["학생회관 쿱스켓", "피라미드 밑 쿱스켓", "뚜레쥬르", "카페잉", "숭실포레스트"]
lib = ["도서관", "도서관 1층 홀", "도서관 세미나실", "도서관 앞 테이블", "안익태 1층", "미래관 1층 소파"]
# 시간대·시기 혼잡도 보정 (장소 목록, 조건, 점수 변화) ※ 팀 가정값 → 현장 조사 후 교체
crowd_rules = [
    (food, "점심", {"사람없음": -2, "조용함": -1}),
    (food, "저녁", {"사람없음": 1}),
    (lib, "시험기간", {"사람없음": -2}),
    (["안익태 앞 테이블"], "수업 전후", {"사람없음": -2, "조용함": -2}),
    (["돌계단(슈파크)"], "저녁", {"교류성": -2}),
]
rubric = {
    "조용함": ("대화·소음이 계속 들림", "주변 소리가 거의 안 들림"),
    "사람없음": ("항상 붐빔", "평소 사람이 거의 없음"),
    "개방감": ("막히고 좁은 느낌", "시야가 탁 트임"),
    "자연": ("나무·풀이 안 보임", "녹지와 나무가 가득"),
    "휴식성": ("오래 앉아 있기 불편", "편하게 앉아 쉴 수 있음"),
    "교류성": ("말 걸기 어려운 분위기", "사람들과 어울리기 쉬움"),
    "공부": ("공부하기 어려움", "책상·집중 환경 갖춤"),
    "수다": ("대화하면 눈치 보임", "마음껏 대화 가능"),
    "혼자": ("혼자 있기 어색", "혼자여도 자연스러움"),
    "산책": ("걸을 거리가 없음", "걷기 좋은 길이 있음"),
    "배달": ("음식 받기 어려움", "음식 받고 먹기 편함"),
    "실내": ("실내가 아님(0점)", "완전한 실내"),
    "야외": ("야외가 아님(0점)", "완전한 야외"),
}
mood_keywords = {
    "기분 좋음": ["행복", "신나", "설레", "기쁘", "즐거", "최고", "기분 좋", "기분이 좋"],
    "슬픔": ["슬프", "우울", "눈물", "속상", "서운", "안 좋", "안좋", "별로", "힘들"],
    "화남": ["화나", "짜증", "열받", "답답", "스트레스"],
    "쓸쓸함": ["외로", "쓸쓸", "허전", "심심"],
    "피곤함": ["피곤", "졸려", "지쳐", "피로", "번아웃", "힘이 없"],
    "불안함": ["불안", "걱정", "초조", "긴장", "떨려", "무서"],
    "무기력함": ["무기력", "귀찮", "의욕", "멍해", "공허", "지루"],
}
danger_words = ["죽고 싶", "죽고싶", "자살", "사라지고 싶"]
ai_messages = {
    "기분 좋음": "좋은 기분을 이어갈 수 있는 장소를 골라봤어요.",
    "슬픔": "잠시 쉬면서 기분을 정리할 만한 장소를 골라봤어요.",
    "화남": "잠깐 머리를 식힐 수 있는 장소를 골라봤어요.",
    "쓸쓸함": "편하게 시간을 보낼 수 있는 장소를 골라봤어요.",
    "피곤함": "잠시 쉬어가기 좋은 장소를 골라봤어요.",
    "불안함": "조용히 마음을 가라앉힐 장소를 골라봤어요.",
    "무기력함": "바람 쐬며 환기할 만한 장소를 골라봤어요.",
}
reason_texts = {
    "조용함": "조용해서", "사람없음": "사람이 적어서", "개방감": "탁 트여 있어서",
    "자연": "자연을 느낄 수 있어서", "휴식성": "쉬기 좋아서", "교류성": "사람들과 어울리기 좋아서",
    "공부": "공부하기 좋아서", "수다": "수다 떨기 좋아서", "혼자": "혼자 있기 좋아서",
    "산책": "산책하기 좋아서", "배달": "배달 받기 편해서", "실내": "실내라서", "야외": "야외라서",
}


# 장소별 참고 문구 (추천 카드와 상세 화면에 표시)
notes = {
    "피라미드": "※ 시험기간에만 출입할 수 있어요",
    "안익태 앞 테이블": "※ 수업 전후에는 붐비고, 흡연하는 사람이 많을 수 있어요",
  }


# ───────────── 로직 (기존 함수 재사용) ─────────────
def analyze_mood(text):
    scores = {e: sum(w in text for w in ws) for e, ws in mood_keywords.items()}
    scores = {e: c for e, c in scores.items() if c > 0}
    return sorted(scores, key=scores.get, reverse=True)[:2]


def recommend(selected, activity, companion, mood_sel, placement, slot, season):
    df = pd.DataFrame(places)
    if season != "시험기간":  # 피라미드는 시험기간에만 출입 가능
        df = df[df["장소"] != "피라미드"]
    if placement in ("실내", "야외"):
        df = df[df[placement] > 0]
    df = df.copy()
    for names, key, delta in crowd_rules:  # 시간대·시기 혼잡도 보정
        if key in (slot, season):
            m = df["장소"].isin(names)
            for f, d in delta.items():
                df.loc[m, f] = (df.loc[m, f] + d).clip(0, 5)
    weights = {}
    for e in selected:  # 감정이 여러 개면 영향력을 나눔
        for f, w in emotions[e].items():
            weights[f] = weights.get(f, 0) + w / len(selected)
    for sel in [activities[activity], companions[companion]] + [moods[x] for x in mood_sel]:
        for f, w in sel.items():
            weights[f] = weights.get(f, 0) + w
    feats = list(weights)
    w_arr = np.array(list(weights.values()))
    df["추천점수"] = np.sum(df[feats].to_numpy() * w_arr, axis=1)
    df["적합도"] = (df["추천점수"] / (5 * w_arr.sum()) * 100).round().astype(int)
    return df.sort_values(["추천점수", "사람없음"], ascending=False).head(3), weights


def get_reasons(row, weights):
    c = {f: row[f] * w for f, w in weights.items() if row[f] >= 4}
    return [reason_texts[f] for f in sorted(c, key=c.get, reverse=True)[:2]]


def get_contributions(row, weights):
    mx = 5 * sum(weights.values())
    d = {f: round(row[f] * w / mx * 100, 1) for f, w in weights.items()}
    return dict(sorted(d.items(), key=lambda x: -x[1]))


def create_map(result, center=None):
    m = folium.Map(location=center or [37.49585, 126.95782], zoom_start=17,
                   tiles="OpenStreetMap", width="100%", height=420)
    for name, xy in locations.items():
        folium.Marker(xy, tooltip=name, icon=folium.Icon(color="gray", icon="info-sign")).add_to(m)
    colors = ["green", "blue", "orange"]
    for rank, (_, row) in enumerate(result.iterrows(), 1):
        if row["장소"] in locations:
            folium.Marker(
                locations[row["장소"]],
                tooltip=f"{rank}위: {row['장소']} ({row['적합도']}점)",
                popup=f"<b>{rank}위 {row['장소']}</b><br>{row['적합도']}점",
                icon=folium.Icon(color=colors[rank - 1], icon="star"),
            ).add_to(m)
    return m


# ───────────── UI 도우미 ─────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800&display=swap');
html,body,.stApp,button,input,textarea{font-family:'Noto Sans KR',sans-serif;}
.stApp{background:radial-gradient(ellipse 60% 22% at 18% 6%,#ffffffb3 0,transparent 70%),radial-gradient(ellipse 50% 20% at 88% 14%,#ffffff9e 0,transparent 70%),radial-gradient(circle 260px at 92% 42%,#9fe0d8 0,transparent 70%),radial-gradient(circle 220px at 6% 58%,#b8e6f7 0,transparent 70%),radial-gradient(ellipse 70% 18% at 50% 96%,#ffffffa6 0,transparent 70%),linear-gradient(180deg,#a9d9f5 0,#c6e9f5 240px,#d8f2ee 480px,#e9faf6 760px,#eefbf7 100%);background-attachment:fixed;}
.block-container{max-width:960px;margin:0 auto;padding:2rem 1.5rem 3rem;}
header,footer{visibility:hidden;}
.title{font-size:2.4rem;font-weight:800;color:#1d3f55;line-height:1.25;white-space:nowrap}
.sub{color:#456a7a;margin-bottom:.4rem}
.bubble{position:relative;background:#fff;border-radius:22px;padding:.8rem 1rem;box-shadow:0 3px 10px #0001;
  color:#234;font-weight:500;line-height:1.45}
.bubble.tr::after{content:"";position:absolute;right:-8px;bottom:16px;border:9px solid transparent;
  border-left-color:#fff;border-right:0}
.bubble.tl::after{content:"";position:absolute;left:-8px;bottom:16px;border:9px solid transparent;
  border-right-color:#fff;border-left:0}
.pinfo{flex:1}
.pcard.v{flex-direction:column}
.pcard.v .pimg{width:100%}
.pcard.v .pimg img,.pcard.v .noimg{height:170px}
.pcard.v .chev{display:none}
.chev{align-self:center;flex:none;width:28px;height:28px;border-radius:50%;background:#eef3f3;color:#889;
  display:flex;align-items:center;justify-content:center;font-size:1.1rem}
.mascot{font-size:7rem;text-align:center}
.card{background:#ffffffee;border-radius:22px;padding:1rem 1.1rem;box-shadow:0 3px 14px #1b9a9720;margin:.6rem 0}
.chip{display:inline-block;background:#dff3f1;color:#157b79;border-radius:999px;padding:2px 12px;
  margin:3px 4px 3px 0;font-size:.85rem;font-weight:600}
.tag{display:inline-block;background:#edf3f3;color:#667;border-radius:999px;padding:1px 9px;
  margin:2px 4px 0 0;font-size:.72rem}
.pcard{display:flex;gap:12px;background:#fff;border-radius:20px;padding:10px;
  box-shadow:0 3px 14px #1b9a9720;margin:.5rem 0}
.pimg{position:relative;width:36%;flex:none}
.pimg img,.noimg{width:100%;height:104px;object-fit:cover;border-radius:14px;background:#e3efee}
.noimg{display:flex;align-items:center;justify-content:center;font-size:2rem}
.badge{position:absolute;left:6px;top:6px;background:#fff3c4;border-radius:10px;padding:1px 9px;
  font-size:.78rem;font-weight:700}
.pname{font-size:1.25rem;font-weight:800;color:#1d3f55}
.pscore{font-size:1.7rem;font-weight:800;color:#1b9a97;line-height:1.2}
.bar-row{display:flex;align-items:center;gap:8px;margin:6px 0;font-size:.9rem}
.bar-label{width:62px}.bar-val{width:48px;text-align:right;font-weight:600}
.bar-bg{flex:1;background:#e3efee;border-radius:8px;height:10px}
.bar-fg{background:#2aa79f;border-radius:8px;height:10px}
.stButton,[data-testid="stButton"]{width:100%}
.stButton>button,[data-testid="stButton"]>button{max-width:460px}
.stButton>button,[data-testid="stButton"]>button{border-radius:999px;font-weight:600;width:100%;
  min-height:3rem;padding:.7rem 1.2rem;border:1px solid #bfe3df;background:#ffffffd9;color:#1d4a63}
.stButton>button[kind="primary"],.stButton button[data-testid="stBaseButton-primary"]{
  background:#1b8f8c;color:#fff;border:none;min-height:3.3rem;padding:.8rem 1.4rem;
  box-shadow:0 4px 12px #1b8f8c55}
[data-testid="stVerticalBlockBorderWrapper"]{background:#ffffffe6;border-radius:22px;
  box-shadow:0 3px 14px #1b9a9720;border:none!important;padding:.4rem .6rem}
.qhead{font-weight:800;color:#1d3f55;font-size:1.02rem;margin:.2rem 0 .3rem}
.qhead small{color:#7a93a0;font-weight:500;margin-left:4px}
.stButton>button{font-size:.92rem}
.phone{position:relative;background:linear-gradient(180deg,#bfe3fb,#e4f6f3);width:100%;max-width:460px;margin:1rem auto 1.2rem;aspect-ratio:3/4;border-radius:34px;
  box-shadow:0 10px 30px #1b9a9730;overflow:hidden;padding:2.2rem 2rem;box-sizing:border-box}
.phone-top .sub{color:#2f5b73}
.phone-title{font-size:2.1rem;font-weight:800;color:#1d3f55;line-height:1.2;margin:.2rem 0 .4rem}
.phone-bubble{position:absolute;right:6%;top:44%;max-width:44%;background:#fff;border-radius:22px;padding:.8rem 1rem;
  box-shadow:0 3px 10px #0001;font-size:1rem;line-height:1.45;color:#1d3f55}
.phone-mascot{position:absolute;left:4%;bottom:6%;width:46%;filter:drop-shadow(0 6px 10px #0002)}
.phone-mascot-emoji{position:absolute;left:8%;bottom:10%;font-size:6rem}

.hero{position:relative;display:flex;align-items:center;justify-content:space-between;gap:12px;
  min-height:400px;border-radius:28px;padding:2.2rem 2.4rem;margin:1rem 0 1.2rem;box-shadow:0 6px 24px #1b9a9722;overflow:hidden}
.hero-text{flex:1;max-width:55%}
.hero-title{font-size:2.6rem;font-weight:800;color:#1d3f55;line-height:1.2;white-space:nowrap;margin:.3rem 0}
.hero-mascot{width:230px;flex:none;filter:drop-shadow(0 6px 10px #0002)}

.stApp, .stApp p, .stApp label, .stApp button, .stApp input, .stApp textarea, .stApp h1, .stApp h2,
.stApp h3, .stApp h4, .stApp li, .stApp small, .stApp [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stWidgetLabel"] *, .stApp [data-testid="stSelectbox"] * {
  font-family:'Noto Sans KR',sans-serif !important;}
</style>""", unsafe_allow_html=True)

components.html("""<script>
const d = window.parent.document;
if (!d.getElementById("noto-kr")) {
  const l = d.createElement("link"); l.id = "noto-kr"; l.rel = "stylesheet";
  l.href = "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800&display=swap";
  d.head.appendChild(l);
}
</script>""", height=0)

ss = st.session_state
ss.setdefault("page", "home")

BASE = os.path.dirname(os.path.abspath(__file__))

# ★ 슝슝이 크기 설정: 캐릭터 쪽 숫자가 클수록 커져요
MASCOT_COLS = [2, 1]   # 일반 화면 [말풍선, 캐릭터]
HOME_COLS = [3, 3]     # 시작 화면 [캐릭터, 말풍선]


def find_img(name):
    """images 폴더에서 '이름.png/jpg/jpeg/webp' 파일을 찾아요. 없으면 None."""
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(BASE, "images", f"{name}.{ext}")
        if os.path.exists(p):
            return p
    return None


def go(page):
    ss.page = page
    st.rerun()


@functools.lru_cache(maxsize=None)
def img_uri(path):
    ext = path.rsplit(".", 1)[-1].lower().replace("jpg", "jpeg")
    with open(path, "rb") as f:
        return f"data:image/{ext};base64," + base64.b64encode(f.read()).decode()


def mascot(msg, home=False):
    """말풍선 + 슝슝이 (시안처럼 가로 배치). 화면별 mascot_<화면>.png → mascot.png → 이모지 순"""
    p = find_img("mascot_" + ss.page) or find_img("mascot")
    left, right = st.columns(HOME_COLS if home else MASCOT_COLS)
    bubble = f'<div class="bubble {"tl" if home else "tr"}" style="margin-top:{40 if home else 50}px">{msg}</div>'
    char_col, bubble_col = (left, right) if home else (right, left)
    with char_col:
        if p:
            st.image(p, use_container_width=True)
        else:
            st.markdown('<div class="mascot">🐴</div>', unsafe_allow_html=True)
    bubble_col.markdown(bubble, unsafe_allow_html=True)


def bars(data, maxv, unit):
    html = ""
    for k, v in data.items():
        html += (f'<div class="bar-row"><span class="bar-label">{k}</span>'
                 f'<div class="bar-bg"><div class="bar-fg" style="width:{min(v / maxv, 1) * 100:.0f}%">'
                 f'</div></div><span class="bar-val">{v:g}{unit}</span></div>')
    st.markdown(f'<div class="card">{html}</div>', unsafe_allow_html=True)


def radar_svg(labels, v1, v2=None):
    """오각형 레이더 차트 (팀 디자인). v1=나의 요구, v2=장소 점수(선택)"""
    import math
    n, cx, cy, R = len(labels), 150, 128, 84
    def pt(i, r):
        a = -math.pi / 2 + i * 2 * math.pi / n
        return cx + r * math.cos(a), cy + r * math.sin(a)
    def poly(v):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * val / 5) for i, val in enumerate(v)))
    g = ""
    for lv in range(1, 6):
        ring = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * lv / 5) for i in range(n)))
        g += f'<polygon points="{ring}" fill="none" stroke="#bcd9d6"/>'
    for i in range(n):
        x, y = pt(i, R)
        g += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#bcd9d6"/>'
    g += f'<polygon points="{poly(v1)}" fill="#2aa79f55" stroke="#1b8f8c" stroke-width="2.5"/>'
    if v2:
        g += f'<polygon points="{poly(v2)}" fill="#f0a63a44" stroke="#e8912a" stroke-width="2.5"/>'
    for i, t in enumerate(labels):
        x, y = pt(i, R + 17)
        g += (f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="12" '
              f'font-weight="700" fill="#1d3f55">{t}</text>')
    return f'<svg viewBox="0 0 300 256" role="img" aria-label="오각형 다이어그램">{g}</svg>'


def radar_card(title, labels, v1, v2=None, legend=False):
    note = ('<div class="sub" style="text-align:center">🟢 내가 원하는 특성 · 🟠 이 장소 점수</div>'
            if legend else "")
    st.markdown(f'<div class="card"><b>🔷 {title}</b>{radar_svg(labels, v1, v2)}{note}</div>',
                unsafe_allow_html=True)


# 선택지 앞에 붙는 이모티콘 (값은 그대로, 버튼 글자에만 표시)
ICONS = {
    "공부": "📚", "팀플·대화": "💬", "쉬기·멍때리기": "☁️", "식사·간식": "🍜", "산책": "🌳",
    "혼자": "😊", "친구와": "🧑‍🤝‍🧑", "여럿이(팀)": "👥",
    "조용한": "🤫", "한적한": "🍃", "자연과 가까운": "🌿", "탁 트인": "🌤️", "아늑한": "🛋️", "활기찬": "✨",
    "상관없음": "🔀", "실내": "🏢", "야외": "🏞️",
    "오전": "🌅", "점심": "🍱", "오후": "☀️", "저녁": "🌙", "수업 전후": "📖",
    "평소": "📅", "시험기간": "📝",
}


def pick_grid(no, label, options, key, multi=False, cols=2, maxn=None, note=""):
    """흰 카드 안에 선택지 버튼을 그리드로 배치. 선택된 항목은 강조 색"""
    ss.setdefault(key, [] if multi else None)
    with st.container(border=True):
        st.markdown(f'<div class="qhead">{no} {label}{f"<small>{note}</small>" if note else ""}</div>',
                    unsafe_allow_html=True)
        opts = list(options)
        for i in range(0, len(opts), cols):
            row = st.columns(cols)
            for j, opt in enumerate(opts[i:i + cols]):
                on = (opt in ss[key]) if multi else (ss[key] == opt)
                text = f"{ICONS.get(opt, '')} {opt}".strip()
                if row[j].button(text, key=f"{key}_{opt}", use_container_width=True,
                                 type="primary" if on else "secondary"):
                    if multi:
                        if on:
                            ss[key].remove(opt)
                        elif maxn is None or len(ss[key]) < maxn:
                            ss[key].append(opt)
                        if not ss[key]:
                            ss[key] = [opt] if False else ss[key]
                    else:
                        ss[key] = opt
                    st.rerun()


def nav(back):
    c1, _, c3 = st.columns([1, 4, 1])
    if c1.button("‹", key="back_" + ss.page):
        go(back)
    if c3.button("🏠", key="home_" + ss.page):
        go("home")


def get_tags(row):
    c = {f: row[f] * w for f, w in ss.weights.items() if row[f] >= 4}
    return sorted(c, key=c.get, reverse=True)[:3]


def tags_html(row):
    return "".join(f'<span class="tag">{t}</span>' for t in get_tags(row))


def note_html(name):
    return f"<br><small style='color:#c0392b'>{notes[name]}</small>" if name in notes else ""


def place_card(row, rank, vertical=False):
    name, p = row["장소"], find_img(row["장소"])
    img = f'<img src="{img_uri(p)}">' if p else '<div class="noimg">🏞️</div>'
    return (f'<div class="pcard{" v" if vertical else ""}"><div class="pimg">{img}<span class="badge">{rank}위</span></div>'
            f'<div class="pinfo"><b>{name}</b><div class="pscore">{row["적합도"]}점</div>'
            f'{tags_html(row)}{note_html(name)}</div><div class="chev">›</div></div>')


def save_feedback(rating, comment=""):
    """추천 만족도와 의견을 feedback.csv에 한 줄씩 저장"""
    row = [datetime.now().strftime("%Y-%m-%d %H:%M"), "/".join(ss.emotions), ss.activity,
           ss.companion, "/".join(ss.mood_sel), ss.placement, ss.slot, ss.season,
           ss.result.iloc[0]["장소"], rating, comment.strip().replace("\n", " ")]
    try:
        with open(os.path.join(BASE, "feedback.csv"), "a", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerow(row)
    except OSError:
        pass


# ── 후기·혼잡도 제보 / 즐겨찾기 / 슝슝이 응원 ──
REV_PATH = os.path.join(BASE, "reviews.csv")
REV_COLS = ["시각", "장소", "별점", "혼잡도", "한줄평"]
CROWD = ["한적해요", "보통이에요", "붐벼요"]
all_names = [p["장소"] for p in places]
def load_reviews(name):
    try:
        df = pd.read_csv(REV_PATH, header=None, names=REV_COLS, encoding="utf-8-sig")
        return df[df["장소"] == name]
    except Exception:
        return pd.DataFrame(columns=REV_COLS)


def add_review(name, stars, crowd, comment):
    comment = comment.strip().replace("\n", " ")[:100]
    try:
        with open(REV_PATH, "a", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), name, stars, crowd, comment])
        return True
    except OSError:
        return False


def star_str(v):
    n = pd.to_numeric(v, errors="coerce")
    n = 0 if pd.isna(n) else int(n)
    return "★" * n + "☆" * (5 - n)


def get_favs():
    if "favs" not in ss:  # 주소의 ?fav=... 에서 불러와서, 새로고침해도 유지돼요
        ss.favs = [n for n in str(st.query_params.get("fav", "")).split(",") if n in all_names]
    return ss.favs


def toggle_fav(name):
    favs = get_favs()
    if name in favs:
        favs.remove(name)
    else:
        favs.append(name)
    if favs:
        st.query_params["fav"] = ",".join(favs)
    elif "fav" in st.query_params:
        del st.query_params["fav"]


def place_extras(name):
    """즐겨찾기 버튼 + 후기·혼잡도 제보 (상세/장소 화면 공통)"""
    k = f"{ss.page}_{name}"
    if st.button("⭐ 즐겨찾기 해제" if name in get_favs() else "☆ 즐겨찾기 추가", key=k + "_fav"):
        toggle_fav(name)
        st.rerun()
    st.markdown("### 💬 이용 후기·혼잡도 제보")
    with st.expander("✏️ 후기 남기기"):
        stars = st.slider("별점", 1, 5, 4, key=k + "_s")
        crowd = st.radio("지금 혼잡도", CROWD, index=1, horizontal=True, key=k + "_c")
        text = st.text_input("한줄평 (100자 이내)", max_chars=100, key=k + "_t")
        if st.button("제보하기", key=k + "_b"):
            if add_review(name, stars, crowd, text):
                st.success("제보 고마워요! 다른 학생들에게 도움이 돼요.")
            else:
                st.warning("저장하지 못했어요. 잠시 후 다시 시도해 주세요.")
    rv = load_reviews(name)
    if rv.empty:
        st.caption("아직 제보가 없어요. 첫 후기를 남겨 주세요!")
        return
    avg = pd.to_numeric(rv["별점"], errors="coerce").mean()
    recent = rv["혼잡도"].tail(10).value_counts()
    summ = " · ".join(f"{c} {recent.get(c, 0)}" for c in CROWD)
    st.markdown(f'<div class="card"><b>★ {avg:.1f}</b> ({len(rv)}명) &nbsp; 최근 혼잡도: {summ}</div>',
                unsafe_allow_html=True)
    for _, r in rv.tail(5).iloc[::-1].iterrows():
        cm = "" if pd.isna(r["한줄평"]) else str(r["한줄평"])
        st.markdown(f'<div class="card" style="padding:.6rem 1rem">{star_str(r["별점"])} '
                    f'<small>{escape(str(r["혼잡도"]))} · {escape(str(r["시각"])[:10])}</small><br>'
                    f'{escape(cm)}</div>', unsafe_allow_html=True)


def mini_card(name):
    p, row = find_img(name), next(x for x in places if x["장소"] == name)
    img = f'<img src="{img_uri(p)}">' if p else '<div class="noimg">🏞️</div>'
    top = [f for f in sorted(columns, key=lambda f: -row[f]) if f not in ("실내", "야외")][:3]
    tags = "".join(f'<span class="tag">{t}</span>' for t in top)
    return (f'<div class="pcard"><div class="pimg">{img}</div><div class="pinfo"><b>{name}</b><br>{tags}</div>'
            f'<div class="chev">›</div></div>')


if False:  # 기존 캠퍼스 배경 사진 제거
    st.markdown("<style>.stApp{background:linear-gradient(180deg,#bfe3fbcc 0,#e4f6f3ee 55%,#f1fbf8 100%),"
                f"url({img_uri(find_img('bg_home'))}) center top/cover no-repeat;}}</style>",
                unsafe_allow_html=True)


st.markdown(f"<style>.block-container{{max-width:{1100 if ss.page in ('top3', 'map', 'detail', 'place') else 760}px;}}</style>",
            unsafe_allow_html=True)


# ───────────── 화면들 ─────────────
page = ss.page

if page == "home":
    bg = find_img("home_phone_bg") or find_img("home_web_bg")
    mp = find_img("mascot_home") or find_img("mascot")
    if bg:
        st.markdown(f"<style>.phone-bg{{background:url({img_uri(bg)}) center/cover no-repeat !important;}}</style>",
                    unsafe_allow_html=True)
    else:
        st.warning("배경 그림을 찾지 못했어요. app.py와 같은 폴더의 images 폴더에 home_phone_bg.jpg를 넣어 주세요.")
    mascot_html = f'<img src="{img_uri(mp)}" class="phone-mascot">' if mp else '<div class="phone-mascot-emoji">🐴</div>'
    st.markdown(
        '<div class="phone phone-bg">'
        '<div class="phone-top"><div class="sub">숭실대학교</div>'
        '<div class="phone-title">오늘 어디 가지? : SSU SPOT</div>'
        '<div class="sub">슝슝이와 함께하는<br>숭실대 공간 추천 서비스!</div></div>'
        '<div class="phone-bubble">안녕!<br>오늘은 어떤 공간이 필요해?</div>'
        f'{mascot_html}</div>',
        unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    with b1:
        if st.button("지금 시작하기 ›", type="primary", use_container_width=True):
            ss.pick = []
            go("mood")
    with b2:
        if st.button("🗺️ 숭실대 지도 보기", use_container_width=True):
            ss.selected = None
            ss.setdefault("result", None)
            go("map")

elif page == "mood":
    nav("home")
    mascot("오늘 무슨 일 있었어?<br>편하게 이야기해 줘!")
    st.markdown("**지금의 기분을 선택하거나, 직접 입력해 주세요!** (최대 2개)")
    ss.setdefault("pick", [])
    cols = st.columns(4)
    for i, e in enumerate(emotions):
        on = e in ss.pick
        if cols[i % 4].button(f"{e} {emoji[e]}", key="em" + e, type="primary" if on else "secondary"):
            if on:
                ss.pick.remove(e)
            elif len(ss.pick) < 2:
                ss.pick.append(e)
            st.rerun()
    text = st.text_area("직접 입력", placeholder="지금 기분을 자유롭게 적어보세요!", height=80,
                        label_visibility="collapsed")
    if st.button("다음 ›", type="primary"):
        if any(w in text for w in danger_words):
            st.error("많이 힘든 상황이신 것 같아요. 혼자 견디지 말고 가까운 사람에게 지금 마음을 이야기해 보세요.\n\n"
                     "자살예방 상담전화: 109 (24시간)")
        else:
            result = list(ss.pick)
            for e in analyze_mood(text):
                if e not in result:
                    result.append(e)
            if not result:
                st.warning("기분을 파악하지 못했어요. 기분을 고르거나 조금 더 적어 주세요.")
            else:
                ss.emotions = result[:2]
                go("choice")

elif page == "choice":
    nav("mood")
    mascot("거의 다 왔어! 조금만 더 알려줘!")
    ss.setdefault("activity", "공부"); ss.setdefault("companion", "혼자")
    ss.setdefault("mood_sel", ["조용한"]); ss.setdefault("placement", "상관없음")
    ss.setdefault("slot", "점심"); ss.setdefault("season", "평소")
    pick_grid("1", "무엇을 하고 싶나요?", list(activities), "activity", cols=2)
    pick_grid("2", "누구와 함께인가요?", list(companions), "companion", cols=3)
    pick_grid("3", "어떤 분위기가 좋나요?", list(moods), "mood_sel", multi=True, cols=2,
              maxn=2, note="(최대 2개)")
    pick_grid("4", "실내·야외", placements, "placement", cols=3)
    pick_grid("5", "언제 가나요?", slots, "slot", cols=3)
    pick_grid("6", "시기", seasons, "season", cols=2)
    if st.button("분석하기 ›", type="primary"):
        if not ss.mood_sel:
            st.warning("분위기를 1개 이상 골라 주세요.")
        else:
            ss.result, ss.weights = recommend(ss.emotions, ss.activity, ss.companion,
                                              ss.mood_sel, ss.placement, ss.slot, ss.season)
            go("analysis")

elif page == "analysis":
    nav("choice")
    mascot("음! 네가 말한 걸 바탕으로 이렇게 분석했어!")
    chip = lambda xs: "".join(f'<span class="chip">{x}</span>' for x in xs)
    needs = dict.fromkeys(emotion_need[e] for e in ss.emotions)
    conds = [ss.activity, ss.companion] + ss.mood_sel + [ss.placement, ss.slot, ss.season]
    st.markdown(f'<div class="card"><b>✨ AI 감정 분석 결과</b><br>현재 감정 {chip(ss.emotions)}<br>'
                f'공간 욕구 {chip(needs)}<br>선택 조건 {chip(conds)}</div>', unsafe_allow_html=True)
    st.markdown("**공간 요구 특성 (0~5점)**")
    top = max(ss.weights.values())
    req = {k: round(v / top * 5, 1) for k, v in sorted(ss.weights.items(), key=lambda x: -x[1])}
    bars(req, 5, "점")
    keys5 = list(req)[:5]
    radar_card("공간 요구 특성 오각형", keys5, [req[k] for k in keys5])
    for e in ss.emotions:
        st.caption(ai_messages[e])
    if ss.slot == "점심" or ss.season == "시험기간":
        st.caption("⏱ 시간대·시기에 따른 혼잡도 보정이 적용됐어요.")
    if st.button("추천 장소 보기 ›", type="primary"):
        go("top3")
    if st.button("📊 점수는 어떻게 나왔나요?"):
        ss.prev = "analysis"
        go("method")

elif page == "top3":
    nav("analysis")
    if ss.get("result") is None:
        go("home")
    mascot("여기 어때?<br>네 마음에 잘 맞을 것 같아!")
    st.markdown("### 🏆 추천 공간 TOP 3")
    for rank, (_, row) in enumerate(ss.result.iterrows(), 1):
        st.markdown(place_card(row, rank), unsafe_allow_html=True)
        if st.button("자세히 보기 ›", key=f"d{rank}"):
            ss.selected = row["장소"]
            go("detail")
    top_row = ss.result.iloc[0]
    keys5 = sorted(ss.weights, key=lambda k: -ss.weights[k])[:5]
    top_w = max(ss.weights.values())
    radar_card("나의 요구 vs 1위 장소", keys5, [round(ss.weights[k] / top_w * 5, 1) for k in keys5],
               [top_row[k] for k in keys5], legend=True)
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.markdown("**추천이 도움이 됐나요?**")
        comment = st.text_area("의견", placeholder="추천 결과나 앱에 대한 의견을 자유롭게 남겨 주세요 (선택)",
                               height=90, label_visibility="collapsed", key="fb_text")
        f1, f2 = st.columns(2)
        for col, label, val in ((f1, "👍 도움됐어요", "좋음"), (f2, "👎 아쉬워요", "아쉬움")):
            if col.button(label, key="fb" + val):
                save_feedback(val, comment)
                st.success("의견 고마워요! 추천을 개선하는 데 쓸게요.")
        if st.button("✉️ 의견만 보내기"):
            if comment.strip():
                save_feedback("의견", comment)
                st.success("의견이 저장됐어요. 고마워요!")
            else:
                st.warning("의견을 먼저 입력해 주세요.")
        if st.button("📊 점수는 어떻게 나왔나요?"):
            ss.prev = "top3"
            go("method")
        if st.button("🗺️ 캠퍼스 지도로 보기", type="primary"):
            ss.selected = None
            go("map")

elif page == "map":
    nav("top3" if ss.get("result") is not None else "home")
    mascot("지도로도 확인해볼까?")
    st.markdown("**📍 캠퍼스 지도** (회색: 전체 장소 / 색깔 별: 추천 TOP 3)")
    if ss.get("result") is None:
        components.html(create_map(pd.DataFrame(columns=["장소", "적합도"]))._repr_html_(), height=440)
    else:
        components.html(create_map(ss.result)._repr_html_(), height=440)
        top = ss.result.iloc[0]
        st.markdown(place_card(top, 1), unsafe_allow_html=True)
        if top["장소"] in locations:
            lat, lon = locations[top["장소"]]
            st.link_button("📍 이 장소로 가기 ›",
                           f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}&travelmode=walking",
                           type="primary")

elif page == "detail":
    nav("top3")
    if ss.get("result") is None or ss.get("selected") not in list(ss.result["장소"]):
        go("home")
    row = ss.result[ss.result["장소"] == ss.selected].iloc[0]
    name = row["장소"]
    L, R = st.columns(2)
    with L:
        if find_img(name):
            st.image(find_img(name), use_container_width=True)
        st.markdown(f'<div class="pname">{name}</div><div class="pscore" style="font-size:2.3rem">'
                    f'{row["적합도"]}점</div>{tags_html(row)}{note_html(name)}', unsafe_allow_html=True)
    with R:
        st.markdown("**📊 추천 점수 기여도**")
        bars(dict(list(get_contributions(row, ss.weights).items())[:5]), 30, "점")
        reasons = ", ".join(get_reasons(row, ss.weights)) or "선택 조건을 종합해서 골랐어요"
        mp = find_img("mascot_detail") or find_img("mascot")
        face = f'<img src="{img_uri(mp)}" style="width:180px;flex:none">' if mp else "🐴"
        st.markdown(f'<div class="card" style="display:flex;gap:12px;align-items:center;background:#dff3ef">'
                    f'{face}<div><b>슝슝이의 한마디!</b><br>{reasons} 지금 기분에 딱이에요! 💗</div></div>',
                    unsafe_allow_html=True)
    place_extras(name)
    if name in locations:
        components.html(create_map(ss.result, locations[name])._repr_html_(), height=440)

elif page == "favs":
    nav("home")
    st.markdown("## ⭐ 내 즐겨찾기")
    favs = get_favs()
    if not favs:
        st.info("아직 저장한 장소가 없어요. 추천 결과의 '자세히 보기'에서 ☆ 버튼을 눌러 저장해 보세요.")
        if st.button("추천 받으러 가기 ›", type="primary"):
            ss.pick = []
            go("mood")
    else:
        st.caption("이 주소를 북마크하면 즐겨찾기가 유지돼요.")
        cols = st.columns(2)
        for i, name in enumerate(favs):
            with cols[i % 2]:
                st.markdown(mini_card(name), unsafe_allow_html=True)
                if st.button("보기 ›", key="fv" + name):
                    ss.selected = name
                    go("place")

elif page == "place":
    nav("favs")
    name = ss.selected
    row = next(x for x in places if x["장소"] == name)
    L, R = st.columns(2)
    with L:
        if find_img(name):
            st.image(find_img(name), use_container_width=True)
        st.markdown(f'<div class="pname">{name}</div>{note_html(name)}', unsafe_allow_html=True)
    with R:
        st.markdown("**📊 공간 특성 (0~5점)**")
        top = [f for f in sorted(columns, key=lambda f: -row[f]) if f not in ("실내", "야외")][:5]
        bars({f: row[f] for f in top}, 5, "점")
    place_extras(name)
    if name in locations:
        components.html(create_map(ss.result, locations[name])._repr_html_() if ss.get("result") is not None else
                        create_map(pd.DataFrame(columns=["장소", "적합도"]), locations[name])._repr_html_(), height=440)

elif page == "method":
    nav(ss.get("prev", "home"))
    st.markdown("## 📊 점수는 어떻게 나왔나요?")
    st.markdown("""
**1. 계산 순서**  
기분·활동·동행·분위기를 고르면 각각 '공간 특성 가중치'로 바뀌어요. 장소마다 0~5점으로 매겨 둔
특성 점수에 이 가중치를 곱해 더한 뒤, 만점 대비 비율을 적합도로 보여 줘요.  
`적합도 = Σ(장소 특성 점수 × 가중치) ÷ (5 × Σ가중치) × 100`

**2. 감정이 많은데 어떻게 다루나요?**  
감정을 7가지로 나열하되 결과는 '공간 욕구'(진정·회복·위로·환기·활력)로 묶어 설명해요. 감정을 2개까지
고르면 가중치를 반씩 나눠 반영하고, 직접 쓴 글은 키워드로 분석해요. 위험 표현이 있으면 추천 대신 상담 안내를 보여 줘요.
(참고 개념: 주의회복이론, 스트레스 회복이론, 프라이버시 조절이론)

**3. 사람마다 느낌이 다른데 객관적인가요?**  
'객관적'이라기보다 **같은 기준표로 평가한 값**이에요. 소음·사람 수·실내외처럼 확인할 수 있는 특성은 아래
기준표로 매기고, 느낌에 따라 달라지는 부분(활동·동행·분위기)은 사용자가 직접 골라 가중치로 반영해요.
같은 카페도 '공부'와 '수다' 점수를 따로 두어 용도별로 달라지게 했어요.

**4. 시간대·시기 혼잡도**  
점심의 식당·카페, 시험기간의 도서관권은 사람없음 점수를 낮추고, 피라미드는 시험기간에만 추천해요.
보정값은 현재 팀의 가정값이며, 현장 조사 결과로 바꿀 예정이에요.

**5. 평가 데이터**  
현재 점수는 팀이 정한 예시 평가예요. 팀원들이 현장을 방문해 기준표대로 평가한 평균으로 교체할 예정이에요.
""")
    st.markdown("**점수 기준표**")
    st.dataframe(pd.DataFrame([(k, v[0], v[1]) for k, v in rubric.items()],
                              columns=["특성", "낮은 점수(0~1)", "높은 점수(5)"]), hide_index=True)
    st.markdown("**장소별 평가 점수**")
    st.dataframe(pd.DataFrame(places).set_index("장소"))

try:
    admin_code = st.secrets.get("ADMIN_CODE", None)
except Exception:
    admin_code = None
if admin_code and st.query_params.get("admin") == admin_code:
    st.divider()
    st.markdown("### 🔐 피드백 확인 (관리자)")
    fp = os.path.join(BASE, "feedback.csv")
    if os.path.exists(fp):
        fb = pd.read_csv(fp, header=None, names=["시각", "감정", "활동", "동행", "분위기", "실내외",
                                                  "시간대", "시기", "1위 장소", "평가", "의견"])
        st.dataframe(fb)
        st.download_button("CSV 다운로드", fb.to_csv(index=False).encode("utf-8-sig"), "feedback.csv")
    else:
        st.info("아직 저장된 피드백이 없어요.")

st.caption("※ 점수와 시간대·시기 보정값은 팀 예시 기준이며, 실시간 혼잡도는 반영하지 않습니다.")
