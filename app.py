"""오늘 어디 가지? - 숭실대 교내 장소 추천 앱 (Streamlit)
실행:  pip install streamlit folium pandas numpy
       streamlit run app.py
"""
import os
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
    "피곤함": {"휴식성": 4, "조용함": 2},
}
emoji = {"기분 좋음": "😄", "슬픔": "😢", "화남": "😠", "쓸쓸함": "😔", "피곤함": "😴"}
situations = {
    "공강": {"휴식성": 3}, "공부": {"공부": 4, "조용함": 2},
    "혼자 있고 싶음": {"혼자": 4, "사람없음": 2}, "친구와 수다": {"수다": 4, "교류성": 2},
    "산책": {"산책": 4, "자연": 2}, "배달음식": {"배달": 4},
}
preferences = {
    "조용한 곳": {"조용함": 3}, "사람 적은 곳": {"사람없음": 3}, "자연이 있는 곳": {"자연": 3},
    "탁 트인 곳": {"개방감": 3}, "쉬기 좋은 곳": {"휴식성": 3}, "실내": {"실내": 3}, "야외": {"야외": 3},
}
mood_keywords = {
    "기분 좋음": ["행복", "신나", "설레", "기쁘", "즐거", "최고", "기분 좋", "기분이 좋"],
    "슬픔": ["슬프", "우울", "눈물", "속상", "서운", "안 좋", "안좋", "별로", "힘들"],
    "화남": ["화나", "짜증", "열받", "답답", "스트레스"],
    "쓸쓸함": ["외로", "쓸쓸", "허전", "심심"],
    "피곤함": ["피곤", "졸려", "지쳐", "피로", "번아웃", "힘이 없"],
}
danger_words = ["죽고 싶", "죽고싶", "자살", "사라지고 싶"]
ai_messages = {
    "기분 좋음": "좋은 기분을 이어갈 수 있는 장소를 골라봤어요.",
    "슬픔": "잠시 쉬면서 기분을 정리할 만한 장소를 골라봤어요.",
    "화남": "잠깐 머리를 식힐 수 있는 장소를 골라봤어요.",
    "쓸쓸함": "편하게 시간을 보낼 수 있는 장소를 골라봤어요.",
    "피곤함": "잠시 쉬어가기 좋은 장소를 골라봤어요.",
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


def recommend(selected, situation, preference):
    df = pd.DataFrame(places)
    if preference in ("실내", "야외"):
        df = df[df[preference] > 0].copy()
    weights = {}
    for e in selected:
        for f, w in emotions[e].items():
            weights[f] = weights.get(f, 0) + w / len(selected)
    for sel in (situations[situation], preferences[preference]):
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
    ss.situation = st.selectbox("지금 무엇을 하고 싶나요?", list(situations))
    ss.preference = st.selectbox("어떤 분위기의 공간이 좋나요?", list(preferences))
    if st.button("분석하기 ›", type="primary"):
        ss.result, ss.weights = recommend(ss.emotions, ss.situation, ss.preference)
        go("analysis")

elif page == "analysis":
    nav("choice")
    mascot("음! 네가 말한 걸 바탕으로 이렇게 분석했어!")
    chips = " ".join(f"`{e}`" for e in ss.emotions)
    st.markdown(f"**AI 감정 분석 결과**  \n현재 감정 {chips} · 상황 `{ss.situation}` · 선호 `{ss.preference}`")
    st.markdown("**공간 요구 특성 (0~5점)**")
    top = max(ss.weights.values())
    bars({k: round(v / top * 5, 1) for k, v in sorted(ss.weights.items(), key=lambda x: -x[1])}, 5, "점")
    for e in ss.emotions:
        st.caption(ai_messages[e])
    if st.button("추천 장소 보기 ›", type="primary"):
        go("top3")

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

st.caption("※ 점수는 팀에서 정한 예시 기준이며, 실시간 혼잡도나 출입 가능 여부는 반영하지 않습니다.")
