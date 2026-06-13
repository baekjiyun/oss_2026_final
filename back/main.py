from typing import List, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="오늘 뭐 먹지? 점심 메뉴 추천 API",
    description="사용자 입력을 받아 규칙 기반으로 점심 메뉴를 추천하는 API",
    version="1.0.0",
)

# Streamlit(다른 컨테이너/호스트)에서의 호출을 허용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# 메뉴 데이터베이스
#   price_level : 1(저렴 ~8천) / 2(보통 ~1.2만) / 3(넉넉 1.2만+)
#   spicy       : 0(안매움) ~ 3(아주매움)
#   speed       : "fast"(빨리 나오고 빨리 먹음) / "slow"(여유롭게)
#   solo_ok     : 혼밥하기 부담 없는지
#   weather     : 어울리는 날씨 태그
# ---------------------------------------------------------------------------
MENUS: List[Dict] = [
    {"name": "김치찌개", "category": "한식", "emoji": "🍲", "price_level": 1,
     "spicy": 2, "speed": "fast", "solo_ok": True, "weather": ["추워요", "비와요"]},
    {"name": "마라탕", "category": "중식", "emoji": "🌶️", "price_level": 2,
     "spicy": 3, "speed": "slow", "solo_ok": True, "weather": ["추워요", "비와요"]},
    {"name": "냉면", "category": "한식", "emoji": "🥶", "price_level": 2,
     "spicy": 1, "speed": "fast", "solo_ok": True, "weather": ["더워요", "맑아요"]},
    {"name": "초밥", "category": "일식", "emoji": "🍣", "price_level": 3,
     "spicy": 0, "speed": "slow", "solo_ok": False, "weather": ["맑아요", "더워요"]},
    {"name": "돈까스", "category": "일식", "emoji": "🍱", "price_level": 2,
     "spicy": 0, "speed": "fast", "solo_ok": True, "weather": ["맑아요", "추워요"]},
    {"name": "파스타", "category": "양식", "emoji": "🍝", "price_level": 3,
     "spicy": 1, "speed": "slow", "solo_ok": False, "weather": ["맑아요", "비와요"]},
    {"name": "햄버거", "category": "양식", "emoji": "🍔", "price_level": 1,
     "spicy": 0, "speed": "fast", "solo_ok": True, "weather": ["맑아요", "더워요"]},
    {"name": "쌀국수", "category": "아시안", "emoji": "🍜", "price_level": 2,
     "spicy": 1, "speed": "fast", "solo_ok": True, "weather": ["추워요", "비와요"]},
    {"name": "떡볶이", "category": "분식", "emoji": "🥘", "price_level": 1,
     "spicy": 3, "speed": "fast", "solo_ok": True, "weather": ["비와요", "추워요"]},
    {"name": "제육볶음", "category": "한식", "emoji": "🍳", "price_level": 1,
     "spicy": 2, "speed": "fast", "solo_ok": True, "weather": ["맑아요", "추워요"]},
    {"name": "짬뽕", "category": "중식", "emoji": "🍲", "price_level": 2,
     "spicy": 3, "speed": "fast", "solo_ok": True, "weather": ["추워요", "비와요"]},
    {"name": "샐러드", "category": "양식", "emoji": "🥗", "price_level": 2,
     "spicy": 0, "speed": "fast", "solo_ok": True, "weather": ["더워요", "맑아요"]},
    {"name": "스테이크", "category": "양식", "emoji": "🥩", "price_level": 3,
     "spicy": 0, "speed": "slow", "solo_ok": False, "weather": ["맑아요"]},
    {"name": "비빔밥", "category": "한식", "emoji": "🍚", "price_level": 1,
     "spicy": 1, "speed": "fast", "solo_ok": True, "weather": ["맑아요", "더워요"]},
    {"name": "라멘", "category": "일식", "emoji": "🍜", "price_level": 2,
     "spicy": 1, "speed": "slow", "solo_ok": True, "weather": ["추워요", "비와요"]},
]

BUDGET_TO_LEVEL = {
    "저렴하게 (~8천원)": 1,
    "보통 (~1.2만원)": 2,
    "넉넉하게 (1.2만원+)": 3,
}


class RecommendRequest(BaseModel):
    budget: str = Field(..., description="예산 (저렴/보통/넉넉)")
    spicy: int = Field(..., ge=0, le=3, description="매운맛 선호 0~3")
    time: str = Field(..., description="'빨리 먹어야 해요' 또는 '여유 있어요'")
    company: str = Field(..., description="'혼밥' 또는 '같이 먹어요'")
    weather: str = Field(..., description="오늘 날씨/기분")


class MenuResult(BaseModel):
    name: str
    category: str
    emoji: str
    price_level: int
    score: int
    reasons: List[str]


class RecommendResponse(BaseModel):
    recommendations: List[MenuResult]
    input_summary: Dict[str, str]


def score_menu(menu: Dict, req: RecommendRequest) -> MenuResult:
    """입력값과 메뉴를 비교해 점수와 추천 이유를 계산한다."""
    score = 0
    reasons: List[str] = []

    # 1) 예산 매칭 (예산 안이면 가점, 초과하면 감점)
    budget_level = BUDGET_TO_LEVEL.get(req.budget, 2)
    if menu["price_level"] <= budget_level:
        score += 30
        if menu["price_level"] == budget_level:
            reasons.append("예산에 딱 맞는 가격대예요")
        else:
            reasons.append("예산보다 저렴해서 부담 없어요")
    else:
        score -= 20

    # 2) 매운맛 선호 (차이가 작을수록 가점)
    spicy_gap = abs(menu["spicy"] - req.spicy)
    score += (3 - spicy_gap) * 12
    if spicy_gap == 0:
        reasons.append("원하는 매운맛 정도와 일치해요")
    elif spicy_gap >= 2:
        reasons.append("매운맛 취향과는 조금 차이가 있어요")

    # 3) 시간 여유
    if req.time == "빨리 먹어야 해요" and menu["speed"] == "fast":
        score += 20
        reasons.append("빨리 나와서 점심시간 절약돼요")
    elif req.time == "여유 있어요" and menu["speed"] == "slow":
        score += 15
        reasons.append("여유롭게 즐기기 좋은 메뉴예요")

    # 4) 혼밥 적합성
    if req.company == "혼밥":
        if menu["solo_ok"]:
            score += 18
            reasons.append("혼밥하기 부담 없어요")
        else:
            score -= 15
    else:  # 같이 먹어요
        if not menu["solo_ok"]:
            score += 12
            reasons.append("같이 먹으면 더 좋은 메뉴예요")

    # 5) 날씨/기분 매칭
    if req.weather in menu["weather"]:
        score += 20
        reasons.append(f"{req.weather} 같은 날씨에 잘 어울려요")

    if not reasons:
        reasons.append("무난하게 즐길 수 있는 메뉴예요")

    return MenuResult(
        name=menu["name"],
        category=menu["category"],
        emoji=menu["emoji"],
        price_level=menu["price_level"],
        score=score,
        reasons=reasons,
    )


@app.get("/")
def root():
    return {"message": "오늘 뭐 먹지? 점심 메뉴 추천 API가 동작 중입니다.", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    """입력값을 받아 상위 3개 점심 메뉴를 추천한다."""
    scored = [score_menu(menu, req) for menu in MENUS]
    scored.sort(key=lambda m: m.score, reverse=True)
    top3 = scored[:3]

    summary = {
        "예산": req.budget,
        "매운맛": ["안 매움", "약간", "매움", "아주 매움"][req.spicy],
        "시간": req.time,
        "동행": req.company,
        "날씨": req.weather,
    }
    return RecommendResponse(recommendations=top3, input_summary=summary)
