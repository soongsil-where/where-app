"""오늘 어디 가지? - 숭실대 교내 장소 추천 앱 (Streamlit)
실행:  pip install streamlit folium pandas numpy
       streamlit run app.py
"""
import os
import csv
from datetime import datetime
import numpy as np
import pandas as pd
import folium
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="오늘 어디 가지?", page_icon="🐴", layout="centered")

# ───────────── 데이터 (기존 코드 그대로) ─────────────
columns = ["조용함", "사람없음", "개방감", "자연", "휴식성", "교류성", "공부",
           "수다", "혼자", "산책", "배달", "실내", "야외"]
rows = [
    ("안익태 앞 테이블", 3, 3, 5, 4, 4, 4, 2, 5, 3, 2, 3, 0, 5),
    ("안익태 1층", 5, 3, 2, 1, 5, 3, 4, 1, 5, 0, 0, 5, 0),
    ("돌계", 2, 4, 4, 4, 4, 5, 1, 4, 5, 2, 5, 0, 5),
    ("나계", 4, 4, 3, 2, 4, 4, 2, 4, 2, 1, 4, 0, 5),
    ("축구장 보이는 테이블", 4, 5, 5, 4, 5, 3, 2, 3, 2, 2, 5, 0, 5),
    ("도서관 뒤 산책로", 5, 4, 3, 5, 5, 2, 1, 3, 5, 5, 1, 0, 5),
    ("형홀", 4, 1, 3, 0, 4, 5, 4, 5, 5, 0, 0, 5, 0),
    ("형공 맨 위층 야외계단", 5, 5, 5, 3, 4, 2, 2, 2, 5, 2, 1, 0, 5),
    ("축구장 관중석 의자", 4, 5, 5, 4, 5, 2, 2, 2, 5, 2, 2, 0, 5),
    ("형공 바테이블", 3, 3, 3, 1, 4, 5, 3, 2, 5, 1, 1, 5, 0),
    ("나계 맨 위층 공터 테이블", 5, 5, 4, 2, 5, 4, 2, 4, 4, 1, 5, 0, 5),
    ("전산관 뒤 돌 테이블", 5, 4, 4, 4, 5, 4, 2, 4, 4, 3, 4, 0, 5),
    ("카페잉",                  2, 3, 3, 1, 5, 2, 5, 4, 5, 1, 0, 5, 0),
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
    "돌계": [37.49616625251122, 126.95501925932507],
    "나계": [37.49704481663428, 126.95824120300692],
    "축구장 보이는 테이블": [37.49687883060155, 126.95587013023776],
    "도서관 뒤 산책로": [37.496129760838855, 126.95889536403563],
    "형홀": [37.49580065201149, 126.95608860043693],
    "형공 맨 위층 야외계단": [37.49574957857444, 126.95649599823626],
    "축구장 관중석 의자": [37.49760773340338, 126.95605666644484],
    "형공 바테이블": [37.495786124137446, 126.95595810697952],
    "나계 맨 위층 공터 테이블": [37.49696931588163, 126.95844183252731],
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
slots = ["오전", "점심", "오후", "저녁"]
seasons = ["평소", "시험기간"]
food = ["학생회관 쿱스켓", "피라미드 밑 쿱스켓", "뚜레쥬르", "카페잉", "숭실포레스트"]
lib = ["도서관", "도서관 1층 홀", "도서관 세미나실", "도서관 앞 테이블", "안익태 1층", "미래관 1층 소파"]
# 시간대·시기 혼잡도 보정 (장소 목록, 조건, 점수 변화) ※ 팀 가정값 → 현장 조사 후 교체
crowd_rules = [
    (food, "점심", {"사람없음": -2, "조용함": -1}),
    (food, "저녁", {"사람없음": 1}),
    (lib, "시험기간", {"사람없음": -2}),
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
notes = {"피라미드": "※ 시험기간에만 출입할 수 있어요"}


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
.stApp{background:linear-gradient(180deg,#d6f1fb 0%,#e6f7f3 45%,#eafaf5 100%);}
.block-container{max-width:430px;padding-top:1.5rem;}
header,footer{visibility:hidden;}
.title{font-size:2rem;font-weight:800;color:#1d4a63;line-height:1.2}
.sub{color:#4b6b7a;margin-bottom:.5rem}
.bubble{background:#fff;border-radius:18px;padding:.7rem 1rem;box-shadow:0 2px 8px #0001;
        display:inline-block;margin:.4rem 0;color:#234}
.mascot{font-size:4.5rem;text-align:center}
.card{background:#fff;border-radius:18px;padding:1rem;box-shadow:0 2px 10px #0001;margin:.5rem 0}
.bar-row{display:flex;align-items:center;gap:8px;margin:5px 0;font-size:.9rem}
.bar-label{width:62px}.bar-val{width:48px;text-align:right;font-weight:600}
.bar-bg{flex:1;background:#e3efee;border-radius:8px;height:10px}
.bar-fg{background:#1fa89f;border-radius:8px;height:10px}
.score{font-size:2.2rem;font-weight:800;color:#159B99}
.stButton>button{border-radius:16px;font-weight:600;width:100%}
.stButton>button[kind="primary"]{background:#18918f;border:none}
</style>""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("page", "home")

BASE = os.path.dirname(os.path.abspath(__file__))

# ★ 슝슝이 사진 크기 설정: [왼쪽여백, 사진, 오른쪽여백] 비율
#   사진 숫자가 클수록 커져요. 예) [1,2,1]=작게  [1,3,1]=보통  [1,6,1]=크게  [0.1,1,0.1]=거의 꽉 차게
MASCOT_COLS = [1, 3, 1]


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


def mascot(msg):
    p = find_img("mascot_" + ss.page) or find_img("mascot")
    if p:
        st.columns(MASCOT_COLS)[1].image(p, use_container_width=True)
    else:
        st.markdown('<div class="mascot">🐴</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="bubble">{msg}</div>', unsafe_allow_html=True)


def bars(data, maxv, unit):
    html = ""
    for k, v in data.items():
        html += (f'<div class="bar-row"><span class="bar-label">{k}</span>'
                 f'<div class="bar-bg"><div class="bar-fg" style="width:{min(v / maxv, 1) * 100:.0f}%">'
                 f'</div></div><span class="bar-val">{v:g}{unit}</span></div>')
    st.markdown(f'<div class="card">{html}</div>', unsafe_allow_html=True)


def nav(back, label="← 뒤로"):
    if st.button(label, key="back_" + ss.page):
        go(back)


def save_feedback(rating):
    """추천 만족도를 feedback.csv에 한 줄씩 저장 (발표용 사용자 반응 자료)"""
    row = [datetime.now().strftime("%Y-%m-%d %H:%M"), "/".join(ss.emotions), ss.activity,
           ss.companion, "/".join(ss.mood_sel), ss.placement, ss.slot, ss.season,
           ss.result.iloc[0]["장소"], rating]
    try:
        with open(os.path.join(BASE, "feedback.csv"), "a", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerow(row)
    except OSError:
        pass


# ───────────── 화면들 ─────────────
page = ss.page

if page == "home":
    st.markdown('<div class="sub">숭실대학교</div><div class="title">오늘 어디 가지?</div>'
                '<div class="sub">슝슝이와 함께하는 숭실대 공간 추천 서비스!</div>', unsafe_allow_html=True)
    mascot("안녕!<br>오늘은 어떤 공간이 필요해?")
    if st.button("지금 시작하기 ›", type="primary"):
        go("mood")

elif page == "mood":
    nav("home")
    mascot("오늘 무슨 일 있었어?<br>편하게 이야기해 줘!")
    st.markdown("**지금의 기분을 선택하거나, 직접 입력해 주세요!** (최대 2개)")
    picked = st.multiselect("기분", list(emotions), max_selections=2,
                            format_func=lambda e: f"{e} {emoji[e]}", label_visibility="collapsed")
    text = st.text_area("직접 입력", placeholder="지금 기분을 자유롭게 적어보세요!", height=80,
                        label_visibility="collapsed")
    if st.button("다음 ›", type="primary"):
        if any(w in text for w in danger_words):
            st.error("많이 힘든 상황이신 것 같아요. 혼자 견디지 말고 가까운 사람에게 지금 마음을 이야기해 보세요.\n\n"
                     "자살예방 상담전화: 109 (24시간)")
        else:
            result = list(picked)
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
    mascot("거의 다 왔어! 조금만 더 알려줘")
    ss.activity = st.selectbox("① 무엇을 하고 싶나요?", list(activities))
    ss.companion = st.radio("② 누구와 함께인가요?", list(companions), horizontal=True)
    ss.mood_sel = st.multiselect("③ 어떤 분위기가 좋나요? (최대 2개)", list(moods),
                                 default=["조용한"], max_selections=2)
    ss.placement = st.radio("④ 실내·야외", placements, horizontal=True)
    c1, c2 = st.columns(2)
    ss.slot = c1.selectbox("⑤ 언제 가나요?", slots, index=1)
    ss.season = c2.selectbox("⑥ 시기", seasons)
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
    needs = " · ".join(dict.fromkeys(emotion_need[e] for e in ss.emotions))
    st.markdown(f"**AI 감정 분석 결과**  \n현재 감정 {' '.join(f'`{e}`' for e in ss.emotions)}"
                f" → 공간 욕구 **{needs}**")
    st.markdown(f"활동 `{ss.activity}` · 동행 `{ss.companion}` · 분위기 "
                f"{' '.join(f'`{m}`' for m in ss.mood_sel)} · `{ss.placement}` · `{ss.slot}` · `{ss.season}`")
    st.markdown("**공간 요구 특성 (0~5점)**")
    top = max(ss.weights.values())
    bars({k: round(v / top * 5, 1) for k, v in sorted(ss.weights.items(), key=lambda x: -x[1])}, 5, "점")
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
    mascot("여기 어때?<br>네 마음에 잘 맞을 것 같아!")
    st.markdown("### 🏆 추천 공간 TOP 3")
    for rank, (_, row) in enumerate(ss.result.iterrows(), 1):
        reasons = " · ".join(get_reasons(row, ss.weights)) or "선택 조건을 종합해 추천했어요."
        note = (f"<br><small style='color:#c0392b'>{notes[row['장소']]}</small>"
                if row["장소"] in notes else "")
        if find_img(row["장소"]):
            st.image(find_img(row["장소"]), use_container_width=True)
        st.markdown(f'<div class="card"><b>{rank}위 &nbsp;{row["장소"]}</b><br>'
                    f'<span class="score">{row["적합도"]}점</span><br>'
                    f'<span style="color:#667">{reasons}</span>{note}</div>', unsafe_allow_html=True)
        if st.button("자세히 보기 ›", key=f"d{rank}"):
            ss.selected = row["장소"]
            go("detail")
    st.markdown("**추천이 도움이 됐나요?**")
    f1, f2 = st.columns(2)
    for col, label, val in ((f1, "👍 도움됐어요", "좋음"), (f2, "👎 아쉬워요", "아쉬움")):
        if col.button(label, key="fb" + val):
            save_feedback(val)
            st.success("의견 고마워요! 추천을 개선하는 데 쓸게요.")
    if st.button("📊 점수는 어떻게 나왔나요?"):
        ss.prev = "top3"
        go("method")
    if st.button("🗺️ 캠퍼스 지도로 보기", type="primary"):
        ss.selected = None
        go("map")
    if st.button("🏠 처음으로"):
        go("home")

elif page == "map":
    nav("top3")
    mascot("지도로도 확인해볼까?")
    st.markdown("**📍 캠퍼스 지도** (회색: 전체 장소 / 색깔 별: 추천 TOP 3)")
    components.html(create_map(ss.result)._repr_html_(), height=440)

elif page == "detail":
    nav("top3")
    row = ss.result[ss.result["장소"] == ss.selected].iloc[0]
    if find_img(row["장소"]):
        st.image(find_img(row["장소"]), use_container_width=True)
    st.markdown(f"## {row['장소']}")
    st.markdown(f'<span class="score">{row["적합도"]}점</span>', unsafe_allow_html=True)
    if row["장소"] in notes:
        st.caption(notes[row["장소"]])
    st.markdown("**추천 점수 기여도**")
    bars(get_contributions(row, ss.weights), 30, "점")
    reasons = ", ".join(get_reasons(row, ss.weights)) or "선택 조건을 종합해서 골랐어요"
    mascot(f"슝슝이의 한마디! {reasons} 지금 기분에 딱이에요! 💗")
    if row["장소"] in locations:
        components.html(create_map(ss.result, locations[row["장소"]])._repr_html_(), height=440)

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

st.caption("※ 점수와 시간대·시기 보정값은 팀 예시 기준이며, 실시간 혼잡도는 반영하지 않습니다.")
