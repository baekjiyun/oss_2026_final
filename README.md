# 🍱 오늘 뭐 먹지? — 점심 메뉴 추천 웹 애플리케이션

Streamlit(프론트엔드) + FastAPI(백엔드) + Docker + AWS EC2 기반의 점심 메뉴 추천 앱입니다.

사용자가 **예산 · 매운맛 선호 · 시간 여유 · 동행 여부 · 날씨**를 입력하면,
FastAPI가 규칙 기반(rule-based) 점수 추천 엔진으로 계산해 **점심 메뉴 TOP 3**를 반환하고,
Streamlit이 그 결과를 화면에 보여줍니다.

```
사용자 입력 → Streamlit → FastAPI(/recommend) 호출 → 추천 결과 JSON 반환 → Streamlit 화면 표시
```

> 추천 계산은 **전부 FastAPI에서** 수행합니다. Streamlit은 입력을 모아 요청을 보내고 결과를 표시만 합니다.

---

## 📁 프로젝트 구조

```
.
├── back/                 # FastAPI 백엔드
│   ├── main.py           # 추천 API (/recommend)
│   ├── requirements.txt
│   └── Dockerfile
├── front/                # Streamlit 프론트엔드
│   ├── app.py            # 입력 폼 + 결과 출력
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml    # 두 컨테이너를 함께 실행
├── .gitignore
└── README.md
```

---

## 추천 로직 (FastAPI)

`back/main.py`의 `score_menu()`가 메뉴마다 점수를 매겨 상위 3개를 반환합니다.

| 입력 항목 | 점수 반영 방식                                               |
| --------- | ------------------------------------------------------------ |
| 예산      | 예산 내 메뉴 가점, 초과 시 감점                              |
| 매운맛    | 선호 매운맛과 메뉴 매운 정도의 차이가 작을수록 가점          |
| 시간 여유 | '빨리' ↔ 빨리 나오는 메뉴 / '여유' ↔ 천천히 즐기는 메뉴 가점 |
| 동행      | 혼밥이면 혼밥하기 좋은 메뉴 가점                             |
| 날씨/기분 | 날씨에 어울리는 메뉴 가점                                    |

각 메뉴는 추천 **이유(reasons)** 와 함께 반환되어 결과를 설득력 있게 보여줍니다.

### API 명세

- `POST /recommend`
  - 요청(JSON):
    ```json
    {
      "budget": "보통 (~1.2만원)",
      "spicy": 2,
      "time": "빨리 먹어야 해요",
      "company": "혼밥",
      "weather": "추워요"
    }
    ```
  - 응답(JSON): `recommendations`(TOP 3) + `input_summary`
- `GET /health` : 헬스 체크
- `GET /docs` : Swagger UI (FastAPI 자동 문서)
