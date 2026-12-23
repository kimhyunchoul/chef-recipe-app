import json
import os
import re
from google import genai
from google.genai import types
import streamlit as st

st.set_page_config(
    page_title="한끼노트", page_icon="🍲", layout="centered"
)

# 1. 한끼노트 스타일 커스텀 CSS
st.markdown(
    """
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

html, body, [class*="css"] {
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
}
.stApp { background-color: #FAF6F0; }
.block-container {
    max-width: 480px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

/* 헤더 */
.app-header { display: flex; align-items: center; gap: 12px; margin-bottom: 0.2rem; }
.app-icon {
    width: 46px; height: 46px; border-radius: 14px;
    background: linear-gradient(135deg, #D96B4F, #C04A32);
    display: flex; align-items: center; justify-content: center;
    font-size: 24px; color: white;
    box-shadow: 0 4px 10px rgba(200, 85, 61, 0.25);
}
.app-title { font-size: 1.4rem; font-weight: 800; color: #231F1D; line-height: 1.15; margin: 0; }
.app-subtitle { font-size: 0.8rem; color: #7E746C; margin: 2px 0 0 0; }

/* 버튼 */
div.stButton > button {
    border-radius: 12px;
    font-weight: 700;
    border: 1px solid #E5DCD0;
    background-color: #FFFFFF;
    color: #3A332E;
}
div.stButton > button[kind="primary"] {
    background-color: #C8553D !important;
    color: #FFFFFF !important;
    border: none !important;
}

/* 입력창 */
div[data-baseweb="input"] {
    border-radius: 12px !important;
    border-color: #E5DCD0 !important;
    background-color: #FFFFFF !important;
}

/* 뱃지 */
.badge-cat {
    display: inline-block; background: #FFFFFF; color: #3A332E;
    font-size: 0.72rem; font-weight: 700; padding: 3px 10px;
    border-radius: 999px; margin-right: 5px;
    border: 1px solid #E8E0D6;
}
.badge-live {
    display: inline-block; background: #C8553D; color: #FFFFFF;
    font-size: 0.72rem; font-weight: 700; padding: 3px 10px;
    border-radius: 999px;
}
.badge-prog {
    display: inline-block; background: #EFEAE2; color: #6E655D;
    font-size: 0.75rem; font-weight: 700; padding: 3px 10px;
    border-radius: 999px; margin-left: 8px;
}

/* 상세 히어로 카드 */
.hero-card {
    background: linear-gradient(135deg, #FCEAE6 0%, #E7F0F2 100%);
    border-radius: 20px;
    padding: 18px 16px 14px 16px;
    margin: 8px 0 12px 0;
    border: 1px solid #EAE2D7;
}
.hero-flex { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.hero-title { font-size: 1.35rem; font-weight: 800; color: #231F1D; margin: 8px 0 6px 0; line-height: 1.25; }
.hero-summary { font-size: 0.85rem; color: #5C534C; line-height: 1.45; margin: 0; }
.hero-thumb { width: 108px; height: 82px; border-radius: 14px; object-fit: cover; flex-shrink: 0; box-shadow: 0 3px 8px rgba(0,0,0,0.1); }
.hero-link-box {
    margin-top: 14px;
    background: rgba(255, 255, 255, 0.88);
    border-radius: 12px;
    padding: 9px 12px;
    font-size: 0.78rem;
    color: #3A332E;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* 3칸 정보 카드 */
.stat-card {
    background: #FFFFFF;
    border: 1px solid #EDE5DA;
    border-radius: 14px;
    padding: 12px 6px;
    text-align: center;
}
.stat-label { font-size: 0.72rem; color: #8A8078; font-weight: 600; margin-bottom: 4px; }
.stat-value { font-size: 0.98rem; color: #231F1D; font-weight: 800; }

/* 목록 카드 */
.recipe-thumb { width: 100%; border-radius: 14px; object-fit: cover; margin-bottom: 10px; }
.recipe-title { font-size: 1.12rem; font-weight: 800; color: #231F1D; margin: 0 0 4px 0; }
.recipe-summary { font-size: 0.84rem; color: #6B625B; margin: 0 0 8px 0; line-height: 1.45; }
.recipe-meta { font-size: 0.78rem; color: #827870; font-weight: 600; }

/* 재료 행 */
.ing-amt {
    text-align: right;
    color: #C8553D;
    font-weight: 800;
    font-size: 0.92rem;
    padding-top: 6px;
}
.step-row {
    background: #FAF6F0;
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 8px;
    font-size: 0.88rem;
    color: #2E2925;
    line-height: 1.5;
}
.step-num {
    display: inline-block;
    background: #C8553D;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 0.72rem;
    width: 20px; height: 20px;
    line-height: 20px;
    text-align: center;
    border-radius: 50%;
    margin-right: 7px;
}
</style>
""",
    unsafe_allow_html=True,
)

# 2. 클라우드 금고(Secrets)에서 키와 비밀번호 불러오기
APP_PASSWORD = os.getenv("APP_PASSWORD") or st.secrets.get("APP_PASSWORD", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get(
    "GEMINI_API_KEY", ""
)

# 세션 상태 초기화
if "lang" not in st.session_state:
  st.session_state.lang = "KR"
if "category" not in st.session_state:
  st.session_state.category = "전체"
if "url_input" not in st.session_state:
  st.session_state.url_input = ""
if "view_idx" not in st.session_state:
  st.session_state.view_idx = None  # None이면 목록 화면, 숫자면 상세 화면
if "recipes" not in st.session_state:
  st.session_state.recipes = [
      {
          "title": "어남선생 갈배물회",
          "summary": (
              "갈배 음료와 3·8·4 황금비율 양념장으로 10분 만에 완성하는 시원한"
              " 물회 (KBS 편스토랑)"
          ),
          "category": "한식",
          "sub_category": "국·찌개",
          "total_time": "10분",
          "difficulty": "쉬움",
          "prep_cook": "5/5분",
          "base_servings": 2,
          "current_servings": 2,
          "url": "https://www.youtube.com/watch?v=mDBxzPS_6HQ",
          "thumb": "https://img.youtube.com/vi/mDBxzPS_6HQ/hqdefault.jpg",
          "ingredients": [
              {
                  "name": "갈배 음료 (238ml 소캔)",
                  "amount": 1,
                  "unit": "캔",
                  "note": "(238ml)",
              },
              {"name": "설탕", "amount": 3, "unit": "큰술", "note": ""},
              {"name": "식초", "amount": 8, "unit": "큰술", "note": ""},
              {"name": "고추장", "amount": 4, "unit": "큰술", "note": ""},
              {
                  "name": "액젓 또는 참치액",
                  "amount": 1,
                  "unit": "큰술",
                  "note": "",
              },
              {"name": "다진 마늘", "amount": 1, "unit": "큰술", "note": ""},
              {"name": "오이", "amount": 0.5, "unit": "개", "note": ""},
              {"name": "청양고추", "amount": 1, "unit": "개", "note": ""},
              {"name": "소면", "amount": 2, "unit": "인분", "note": ""},
          ],
          "steps": [
              "볼에 갈배 음료, 설탕 3큰술, 식초 8큰술, 고추장 4큰술, 참치액"
              " 1큰술, 다진 마늘 1큰술을 넣고 잘 섞어 양념장을 만듭니다.",
              "양념장은 냉동실에 잠시 넣어 살얼음이 살짝 끼게 차갑게"
              " 준비합니다.",
              "오이와 청양고추 등 채소를 먹기 좋게 채 썰어 그릇에 담습니다.",
              "삶아 찬물에 헹군 소면과 회를 올리고 차가운 육수를 부어"
              " 완성합니다.",
          ],
          "tips": (
              "예시 데이터입니다. 목록에서 실제 유튜브 링크로 변환하시면 영상"
              " 속 레시피로 자동 업데이트됩니다."
          ),
          "is_sample": True,
      }
  ]


def extract_youtube_id(url: str):
  m = re.search(r"(?:v=|/)([0-9A-Za-z_-]{11})(?:[?&/]|$)", url)
  return m.group(1) if m else None


def get_thumb_url(url: str):
  vid = extract_youtube_id(url)
  return f"https://img.youtube.com/vi/{vid}/hqdefault.jpg" if vid else ""


def format_amount(base_amt, base_srv, cur_srv, unit, note):
  try:
    val = float(base_amt) * (float(cur_srv) / max(float(base_srv), 1.0))
    if abs(val - round(val)) < 1e-6:
      val_str = str(int(round(val)))
    else:
      val_str = f"{val:.1f}".rstrip("0").rstrip(".")
    return f"{val_str}{unit} {note}".strip()
  except Exception:
    return f"{base_amt}{unit} {note}".strip()


def call_gemini_json(url: str, lang: str):
  client = genai.Client(api_key=GEMINI_API_KEY)
  lang_inst = (
      "Write all text values in clear, natural English."
      if lang == "EN"
      else "모든 텍스트 값을 자연스러운 한국어로 작성해줘."
  )
  prompt = f"""
이 유튜브 요리 영상을 분석해서 반드시 아래 JSON 형식으로만 응답해줘. (코드블록이나 부가 설명 없이 순수 JSON만)

{{
  "title": "요리 이름",
  "summary": "한 줄 설명",
  "category": "한식, 양식, 면·밥, 국·찌개 중 하나",
  "sub_category": "보조 태그(예: 국·찌개, 볶음, 샐러드)",
  "total_time": "예: 15분",
  "difficulty": "쉬움, 보통, 어려움 중 하나",
  "prep_cook": "예: 5/10분",
  "base_servings": 2,
  "ingredients": [
    {{"name": "재료명", "amount": 1, "unit": "큰술", "note": ""}}
  ],
  "steps": [
    "1단계 설명...",
    "2단계 설명..."
  ],
  "tips": "조리 팁 한두 줄"
}}

주의사항:
- amount는 반드시 숫자(정수 또는 소수)로만 작성 (예: 0.5, 1, 3, 200). 숫자로 표현하기 어려우면 1로 적고 unit에 '약간'으로 기재.
- {lang_inst}
"""
  last_err = None
  for model_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]:
    try:
      res = client.models.generate_content(
          model=model_name,
          contents=types.Content(
              parts=[
                  types.Part(file_data=types.FileData(file_uri=url)),
                  types.Part(text=prompt),
              ]
          ),
      )
      raw = res.text.strip()
      if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
      return json.loads(raw), None
    except Exception as e:
      last_err = e
      continue
  return None, last_err


# 3. 비밀번호 잠금
pw = st.text_input(
    "비밀번호",
    type="password",
    label_visibility="collapsed",
    placeholder="입장 비밀번호를 입력하세요",
)
if not pw:
  st.info("요리사 전용 비밀번호를 입력해 주세요.")
  st.stop()
if pw != APP_PASSWORD:
  st.error("비밀번호가 틀렸습니다.")
  st.stop()


# =========================================================
# [화면 A] 상세 레시피 화면 (올려주신 이미지 디자인)
# =========================================================
if st.session_state.view_idx is not None:
  idx = st.session_state.view_idx
  r = st.session_state.recipes[idx]

  # 상단 바: < 목록 | 요리 제목 | KR EN
  nav1, nav2, nav3 = st.columns([1.2, 2.5, 1.3])
  with nav1:
    if st.button("‹ 목록", use_container_width=True):
      st.session_state.view_idx = None
      st.rerun()
  with nav2:
    st.markdown(
        f"<div style='text-align:center; font-weight:800; font-size:0.98rem;"
        f" padding-top:8px; color:#231F1D; white-space:nowrap; overflow:hidden;"
        f" text-overflow:ellipsis;'>{r['title']}</div>",
        unsafe_allow_html=True,
    )
  with nav3:
    lk1, lk2 = st.columns(2)
    with lk1:
      if st.button(
          "KR",
          key="d_kr",
          type="primary" if st.session_state.lang == "KR" else "secondary",
          use_container_width=True,
      ):
        st.session_state.lang = "KR"
        st.rerun()
    with lk2:
      if st.button(
          "EN",
          key="d_en",
          type="primary" if st.session_state.lang == "EN" else "secondary",
          use_container_width=True,
      ):
        st.session_state.lang = "EN"
        st.rerun()

  # 히어로 카드 (파스텔 그라데이션 + 썸네일 + YouTube 추출 바)
  sub_badge = (
      f'<span class="badge-cat">{r.get("sub_category","")}</span>'
      if r.get("sub_category")
      else ""
  )
  live_badge = (
      '<span class="badge-live">실제 영상 연동</span>'
      if not r.get("is_sample")
      else '<span class="badge-live">예시 데이터</span>'
  )
  thumb_html = (
      f'<img src="{r["thumb"]}" class="hero-thumb" />' if r.get("thumb") else ""
  )
  short_url = (r["url"][:34] + "…") if len(r["url"]) > 35 else r["url"]

  st.markdown(
      f"""
        <div class="hero-card">
            <div class="hero-flex">
                <div style="flex:1;">
                    <div><span class="badge-cat">{r["category"]}</span>{sub_badge}{live_badge}</div>
                    <p class="hero-title">{r["title"]}</p>
                    <p class="hero-summary">{r["summary"]}</p>
                </div>
                {thumb_html}
            </div>
            <div class="hero-link-box">📺 YouTube 추출: {short_url}</div>
        </div>
        """,
      unsafe_allow_html=True,
  )

  # 3칸 요약 정보 카드 (총 소요시간 / 난이도 / 준비/조리)
  sc1, sc2, sc3 = st.columns(3)
  with sc1:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">총 소요시간</div><div'
        f' class="stat-value">{r.get("total_time","15분")}</div></div>',
        unsafe_allow_html=True,
    )
  with sc2:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">난이도</div><div'
        f' class="stat-value">{r.get("difficulty","쉬움")}</div></div>',
        unsafe_allow_html=True,
    )
  with sc3:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">준비/조리</div><div'
        f' class="stat-value">{r.get("prep_cook","5/10분")}</div></div>',
        unsafe_allow_html=True,
    )

  st.write("")

  # 재료 준비 카드 (체크리스트 + 실시간 인분 +/- 조절)
  ings = r.get("ingredients", [])
  checked_count = sum(
      1 for i in range(len(ings)) if st.session_state.get(f"chk_{idx}_{i}", False)
  )

  with st.container(border=True):
    st.markdown(
        f"<div style='margin-bottom:10px;'><span style='font-size:1.1rem;"
        f" font-weight:800; color:#231F1D;'>재료 준비</span><span"
        f" class='badge-prog'>{checked_count}/{len(ings)} 준비됨</span></div>",
        unsafe_allow_html=True,
    )

    # 기준 인분 조절 (-  2인분  +)
    with st.container(border=True):
      b1, b2, b3, b4 = st.columns([2.2, 0.7, 1.1, 0.7])
      with b1:
        st.markdown(
            "<div style='padding-top:7px; font-weight:600; color:#4A423C;"
            " font-size:0.9rem;'>기준 인분 조절</div>",
            unsafe_allow_html=True,
        )
      with b2:
        if st.button("－", key=f"minus_{idx}", use_container_width=True):
          if r["current_servings"] > 1:
            r["current_servings"] -= 1
            st.rerun()
      with b3:
        st.markdown(
            "<div style='text-align:center; padding-top:7px; font-weight:800;"
            f" color:#231F1D; font-size:0.98rem;'>{r['current_servings']}인분</div>",
            unsafe_allow_html=True,
        )
      with b4:
        if st.button("＋", key=f"plus_{idx}", use_container_width=True):
          r["current_servings"] += 1
          st.rerun()

    # 재료 체크리스트
    for i, ing in enumerate(ings):
      ic1, ic2 = st.columns([2.6, 1.4])
      with ic1:
        st.checkbox(ing["name"], key=f"chk_{idx}_{i}")
      with ic2:
        amt_str = format_amount(
            ing.get("amount", 1),
            r.get("base_servings", 2),
            r.get("current_servings", 2),
            ing.get("unit", ""),
            ing.get("note", ""),
        )
        st.markdown(f"<div class='ing-amt'>{amt_str}</div>", unsafe_allow_html=True)

  # 조리 순서 카드
  with st.container(border=True):
    st.markdown(
        "<div style='font-size:1.1rem; font-weight:800; color:#231F1D;"
        " margin-bottom:10px;'>조리 순서</div>",
        unsafe_allow_html=True,
    )
    for si, step in enumerate(r.get("steps", []), start=1):
      st.markdown(
          f'<div class="step-row"><span class="step-num">{si}</span>{step}</div>',
          unsafe_allow_html=True,
      )
    if r.get("tips"):
      st.caption(f"💡 **팁:** {r['tips']}")

  st.stop()


# =========================================================
# [화면 B] 목록 / 변환 화면 (한끼노트 메인)
# =========================================================
h1, h2 = st.columns([3, 1.3])
with h1:
  st.markdown(
      """
        <div class="app-header">
            <div class="app-icon">🍲</div>
            <div>
                <p class="app-title">한끼노트</p>
                <p class="app-subtitle">유튜브 영상으로 정리하는 레시피</p>
            </div>
        </div>
        """,
      unsafe_allow_html=True,
  )
with h2:
  st.write("")
  lc1, lc2 = st.columns(2)
  with lc1:
    if st.button(
        "KR",
        type="primary" if st.session_state.lang == "KR" else "secondary",
        use_container_width=True,
    ):
      st.session_state.lang = "KR"
      st.rerun()
  with lc2:
    if st.button(
        "EN",
        type="primary" if st.session_state.lang == "EN" else "secondary",
        use_container_width=True,
    ):
      st.session_state.lang = "EN"
      st.rerun()

# 영상 링크 변환 카드
with st.container(border=True):
  tc1, tc2 = st.columns([2.2, 1])
  with tc1:
    st.markdown("**📺 영상 링크로 레시피 변환**")
  with tc2:
    if st.button("예시 링크 넣기", use_container_width=True):
      st.session_state.url_input = "[https://www.youtube.com/watch?v=mDBxzPS_6HQ](https://www.youtube.com/watch?v=mDBxzPS_6HQ)"
      st.rerun()

  uc1, uc2 = st.columns([2, 1.1])
  with uc1:
    url_val = st.text_input(
        "유튜브 링크",
        value=st.session_state.url_input,
        placeholder="유튜브 요리 링크 붙여넣기",
        label_visibility="collapsed",
    )
  with uc2:
    convert_clicked = st.button(
        "✨ 레시피 만들기", type="primary", use_container_width=True
    )

  st.caption("• 유튜브 링크를 넣으면 재료 체크리스트와 조리 순서가 자동 생성됩니다.")

  if convert_clicked:
    if not url_val.startswith("http"):
      st.warning("올바른 유튜브 링크를 입력해 주세요.")
    else:
      with st.spinner("유튜브 영상을 분석해 한끼노트에 정리 중..."):
        data, err = call_gemini_json(url_val, st.session_state.lang)
        if data:
          base_srv = int(data.get("base_servings", 2) or 2)
          new_recipe = {
              "title": data.get("title", "새 레시피"),
              "summary": data.get("summary", ""),
              "category": data.get("category", "한식"),
              "sub_category": data.get("sub_category", ""),
              "total_time": data.get("total_time", "15분"),
              "difficulty": data.get("difficulty", "보통"),
              "prep_cook": data.get("prep_cook", "5/10분"),
              "base_servings": base_srv,
              "current_servings": base_srv,
              "url": url_val,
              "thumb": get_thumb_url(url_val),
              "ingredients": data.get("ingredients", []),
              "steps": data.get("steps", []),
              "tips": data.get("tips", ""),
              "is_sample": False,
          }
          st.session_state.recipes.insert(0, new_recipe)
          st.session_state.view_idx = 0
          st.session_state.url_input = ""
          st.rerun()
        else:
          st.error(f"분석 중 오류가 발생했습니다: {err}")

# 검색창 & 카테고리 칩
search_q = st.text_input(
    "검색",
    placeholder="🔍 요리 이름
