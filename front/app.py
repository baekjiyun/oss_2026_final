import os

import requests
import streamlit as st

# FastAPI 백엔드 주소 (Docker/EC2 환경에서는 환경변수로 주입)
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="오늘 뭐 먹지?", page_icon="🍱", layout="centered")

st.title("🍱 오늘 뭐 먹지?")
st.caption("점심 메뉴 고르기 힘든 당신을 위한 추천 앱 — 조건만 알려주면 골라드려요!")

st.divider()

# ------------------------------------------------------------------ 입력
st.subheader("1️⃣ 오늘의 점심 조건을 알려주세요")

col1, col2 = st.columns(2)

with col1:
    budget = st.selectbox(
        "💰 예산은 어느 정도?",
        ["저렴하게 (~8천원)", "보통 (~1.2만원)", "넉넉하게 (1.2만원+)"],
    )
    time = st.radio(
        "⏱️ 시간 여유는?",
        ["빨리 먹어야 해요", "여유 있어요"],
    )

with col2:
    company = st.radio(
        "👥 누구랑 먹나요?",
        ["혼밥", "같이 먹어요"],
    )
    weather = st.selectbox(
        "🌤️ 오늘 날씨/기분은?",
        ["맑아요", "더워요", "추워요", "비와요"],
    )

spicy = st.slider(
    "🌶️ 매운맛은 얼마나 원하세요? (0: 안매움 ~ 3: 아주매움)",
    min_value=0, max_value=3, value=1,
)

st.divider()

# ------------------------------------------------------------------ 요청 + 결과
st.subheader("2️⃣ 추천 받기")

if st.button("🍳 점심 메뉴 추천받기", type="primary", use_container_width=True):
    payload = {
        "budget": budget,
        "spicy": spicy,
        "time": time,
        "company": company,
        "weather": weather,
    }

    try:
        with st.spinner("FastAPI 서버에 추천 요청 중..."):
            resp = requests.post(f"{API_URL}/recommend", json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
    except requests.exceptions.RequestException as e:
        st.error(f"백엔드 호출에 실패했습니다 😢\n\n{e}")
    else:
        st.success("추천 결과가 도착했어요!")

        # 입력 요약
        summary = data.get("input_summary", {})
        st.write("**내가 입력한 조건**")
        st.write(" · ".join(f"{k}: {v}" for k, v in summary.items()))

        st.write("### 🏆 추천 점심 메뉴 TOP 3")
        for rank, item in enumerate(data["recommendations"], start=1):
            price = "💵" * item["price_level"]
            with st.container(border=True):
                st.markdown(
                    f"#### {rank}위 {item['emoji']} {item['name']} "
                    f"`{item['category']}`"
                )
                st.write(f"가격대 {price}  ·  추천점수 **{item['score']}점**")
                for reason in item["reasons"]:
                    st.write(f"- {reason}")

st.divider()
