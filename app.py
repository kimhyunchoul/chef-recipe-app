import json
import os
import re
import streamlit as st
from google import genai
from google.genai import types

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    HAS_TRANSCRIPT = True
except ImportError:
    HAS_TRANSCRIPT = False

st.set_page_config(page_title="한끼노트", page_icon="🍲", layout="centered")

# ---------------------------------------------------------
# 1. 한끼노트 스타일 CSS
# ---------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

html, body, [class*="css"] {
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background-color: #FAF6F0;
}

.block-container {
    max-width: 480px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

.hk-header {
    display: flex;
    align-items: center;
    gap: 12px;
}
.hk-logo {
    width: 46px;
    height: 46px;
    border-radius: 14px;
    background: linear-gradient(135deg, #D96B4F, #C04A32);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    color: #FFFFFF;
    box-shadow: 0 4px 10px rgba(200, 85, 61, 0.25);
    flex-shrink: 0;
}
.hk-title {
    font-size: 1.42rem;
    font-weight: 800;
    color: #231F1D;
    line-height: 1.15;
    margin: 0;
}
.hk-subtitle {
    font-size: 0.80rem;
    color: #7E746C;
    margin: 2px 0 0 0;
}

div.stButton > button {
    border-radius: 999px;
    font-weight: 700;
    border: 1px solid #E5DCD0;
    background-color: #FFFFFF;
    color: #3A332E;
    padding: 0.42rem 0.65rem;
    font-size: 0.84rem;
}
div.stButton > button[kind="primary"] {
    background-color: #C8553D !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 3px 8px rgba(200, 85, 61, 0.22);
}

div[data-baseweb="input"] {
    border-radius: 12px !important;
    border-color: #E5DCD0 !important;
    background-color: #FFFFFF !important;
}

.badge-cat {
    display: inline-block;
    background: #FFFFFF;
    color: #3A332E;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    margin-right: 5px;
    border: 1px solid #E8E0D6;
}
.badge-live {
    display: inline-block;
    background: #C8553D;
    color: #FFFFFF;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}
.badge-prog {
    display: inline-block;
    background: #EFEAE2;
    color: #6E655D;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    margin-left: 8px;
}

.recipe-thumb {
    width: 100%;
    border-radius: 14px;
    object-fit: cover;
    margin-bottom: 10px;
}
.recipe-title {
    font-size: 1.12rem;
    font-weight: 800;
    color: #231F1D;
    margin: 4px 0;
}
.recipe-summary {
    font-size: 0.84rem;
    color: #6B625B;
    margin: 0 0 8px 0;
    line-height: 1.45;
}
.recipe-meta {
    font-size: 0.78rem;
    color: #827870;
    font-weight: 600;
}

.hero-card {
    background: linear-gradient(135deg, #FCEAE6 0%, #E7F0F2 100%);
    border-radius: 20px;
    padding: 18px 16px 14px 16px;
    margin: 8px 0 12px 0;
    border: 1px solid #EAE2D7;
}
.hero-flex {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
}
.hero-title {
    font-size: 1.32rem;
    font-weight: 800;
    color: #231F1D;
    margin: 8px 0 6px 0;
    line-height: 1.25;
}
.hero-summary {
    font-size: 0.84rem;
    color: #5C534C;
    line-height: 1.45;
    margin: 0;
}
.hero-thumb {
    width: 108px;
    height: 82px;
    border-radius: 14px;
    object-fit: cover;
    flex-shrink: 0;
    box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}
.hero-link-box {
    margin-top: 14px;
    background: rgba(255, 255, 255, 0.9);
    border-radius: 12px;
    padding: 9px 12px;
    font-size: 0.78rem;
    color: #3A332E;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.stat-card {
    background: #FFFFFF;
    border: 1px solid #EDE5DA;
    border-radius: 14px;
    padding: 12px 6px;
    text-align: center;
}
.stat-label {
    font-size: 0.72rem;
    color: #8A8078;
    font-weight: 600;
    margin-bottom: 4px;
}
.stat-value {
    font-size: 0.98rem;
    color: #231F1D;
    font-weight: 800;
}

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
    width: 20px;
    height: 20px;
    line-height: 20px;
    text-align: center;
    border-radius: 50%;
    margin-right: 7px;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. Secrets / 환경변수 안전 불러오기
# ---------------------------------------------------------
def get_secret(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val:
        return val
    try:
        return str(st.secrets.get(key, default))
    except Exception:
        return default

APP_PASSWORD = get_secret("APP_PASSWORD")
GEMINI_API_KEY = get_secret("GEMINI_API_KEY")

# ---------------------------------------------------------
# 3. 언어별 UI 텍스트 사전
# ---------------------------------------------------------
UI_TEXT = {
    "KR": {
        "app_name": "한끼노트",
        "subtitle": "유튜브 영상으로 정리하는 레시피",
        "convert_title": "📺 영상 링크로 레시피 변환",
        "sample_btn": "예시 링크 넣기",
        "url_ph": "유튜브 요리 링크 붙여넣기",
        "make_btn": "✨ 레시피 만들기",
        "caption": "• 유튜브 링크를 넣으면 재료 체크리스트와 조리 순서가 자동 생성됩니다.",
        "search_ph": "요리 이름이나 재료 검색",
        "my_recipes": "내 레시피 모음",
        "saved": "개 저장됨",
        "open_btn": "레시피 열기 ›",
        "back": "‹ 목록",
        "total_time": "총 소요시간",
        "difficulty": "난이도",
        "prep_cook": "준비/조리",
        "ing_title": "재료 준비",
        "done": "준비됨",
        "serving_ctrl": "기준 인분 조절",
        "serving_unit": "인분",
        "serving_base_suffix": "인분 기준",
        "steps_title": "조리 순서",
        "tip": "팁",
        "live_badge": "실제 영상 연동",
        "sample_badge": "예시 데이터",
        "spinner": "유튜브 영상을 분석해 한끼노트에 정리 중...",
        "no_key": "GEMINI_API_KEY가 설정되어 있지 않습니다. 환경변수나 Streamlit Secrets에 키를 넣어주세요.",
        "bad_url": "올바른 유튜브 영상 링크를 입력해 주세요.",
        "pw_prompt": "앱 비밀번호를 입력하세요",
        "pw_error": "비밀번호가 맞지 않습니다.",
        "empty_search": "검색 결과에 맞는 레시피가 없어요.",
        "cats": [
            ("all", "전체"),
            ("korean", "한식"),
            ("western", "양식"),
            ("noodle_rice", "면·밥"),
            ("soup", "국·찌개"),
        ],
    },
    "EN": {
        "app_name": "Hankki Note",
        "subtitle": "Turn YouTube videos into recipes",
        "convert_title": "📺 Convert YouTube Link",
        "sample_btn": "Try Sample",
        "url_ph": "Paste YouTube cooking link",
        "make_btn": "✨ Create Recipe",
        "caption": "• Paste a YouTube link to auto-generate ingredients & steps.",
        "search_ph": "Search dish or ingredient",
        "my_recipes": "My Recipes",
        "saved": " saved",
        "open_btn": "Open Recipe ›",
        "back": "‹ Back",
        "total_time": "Total Time",
        "difficulty": "Difficulty",
        "prep_cook": "Prep/Cook",
        "ing_title": "Ingredients",
        "done": "ready",
        "serving_ctrl": "Servings",
        "serving_unit": " servings",
        "serving_base_suffix": " servings",
        "steps_title": "Instructions",
        "tip": "Tip",
        "live_badge": "YouTube Synced",
        "sample_badge": "Sample Data",
        "spinner": "Analyzing YouTube video and structuring recipe...",
        "no_key": "GEMINI_API_KEY is not set. Add it to env vars or Streamlit Secrets.",
        "bad_url": "Please enter a valid YouTube video link.",
        "pw_prompt": "Enter app password",
        "pw_error": "Incorrect password.",
        "empty_search": "No matching recipes found.",
        "cats": [
            ("all", "All"),
            ("korean", "Korean"),
            ("western", "Western"),
            ("noodle_rice", "Noodle/Rice"),
            ("soup", "Soup"),
        ],
    },
}

# ---------------------------------------------------------
# 4. 유틸리티 함수 (YouTube ID / 자막 / Gemini 변환)
# ---------------------------------------------------------
def extract_video_id(url: str) -> str | None:
    patterns = [
        r"(?:v=|/)([0-9A-Za-z_-]{11})(?:[&?/]|$)",
        r"youtu\.be/([0-9A-Za-z_-]{11})",
        r"shorts/([0-9A-Za-z_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url.strip())
        if m:
            return m.group(1)
    return None

def format_amount(val) -> str:
    try:
        num = float(val)
        if num == 0:
            return "적당량"
        if num.is_integer():
            return str(int(num))
        return f"{num:.1f}".rstrip("0").rstrip(".")
    except Exception:
        return str(val)

def fetch_transcript_text(video_id: str) -> str:
    if not HAS_TRANSCRIPT:
        return ""
    try:
        api = YouTubeTranscriptApi()
        if hasattr(api, "fetch"):
            fetched = api.fetch(video_id, languages=["ko", "en"])
            return "\n".join(snippet.text for snippet in fetched)
        else:
            transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=["ko", "en"])
            return "\n".join(item["text"] for item in transcript)
    except Exception:
        return ""

def generate_recipe_from_youtube(url: str, video_id: str) -> dict:
    client = genai.Client(api_key=GEMINI_API_KEY)
    transcript = fetch_transcript_text(video_id)

    schema_prompt = f"""
You are a bilingual Korean/English recipe editor.
Extract a practical, accurate cooking recipe from the following YouTube cooking video.
Return ONLY valid JSON matching this exact structure (no markdown fences):
{{
  "category_key": "korean" | "western" | "noodle_rice" | "soup",
  "sub_tag": {{"KR": "국·찌개", "EN": "Soup"}},
  "cat_label": {{"KR": "한식", "EN": "Korean"}},
  "title": {{"KR": "요리명", "EN": "English Title"}},
  "summary": {{"KR": "한 줄 설명", "EN": "Short English summary"}},
  "total_time": {{"KR": "15분", "EN": "15 min"}},
  "difficulty": {{"KR": "쉬움", "EN": "Easy"}},
  "prep_cook": {{"KR": "5/10분", "EN": "5/10 min"}},
  "base_servings": 2,
  "ingredients": [
    {{"name": {{"KR": "재료명", "EN": "Ingredient"}}, "amount": 1, "unit": {{"KR": "큰술", "EN": " tbsp"}}, "note": ""}}
  ],
  "steps": {{
    "KR": ["1단계 설명", "2단계 설명"],
    "EN": ["Step 1 description", "Step 2 description"]
  }},
  "tips": {{"KR": "조리 팁", "EN": "Cooking tip"}}
}}
YouTube URL: {url}
"""
    contents = []
    if transcript:
        contents.append(f"{schema_prompt}\n\nVideo Transcript:\n{transcript[:18000]}")
    else:
        contents.append(
            types.Content(
                parts=[
                    types.Part(file_data=types.FileData(file_uri=url)),
                    types.Part(text=schema_prompt),
                ]
            )
        )

    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    raw = resp.text.strip()
    match = re.search(r"\{.*\}", raw, re.S)
    data = json.loads(match.group(0) if match else raw)

    data["current_servings"] = int(data.get("base_servings", 2) or 2)
    data["url"] = url
    data["thumb"] = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
    data["is_sample"] = False
    return data

# ---------------------------------------------------------
# 5. 세션 상태 초기화
# ---------------------------------------------------------
if "lang" not in st.session_state:
    st.session_state.lang = "KR"
if "cat_key" not in st.session_state:
    st.session_state.cat_key = "all"
if "url_input" not in st.session_state:
    st.session_state.url_input = ""
if "view_idx" not in st.session_state:
    st.session_state.view_idx = None
if "recipes" not in st.session_state:
    st.session_state.recipes = [
        {
            "category_key": "korean",
            "sub_tag": {"KR": "국·찌개", "EN": "Cold Soup"},
            "cat_label": {"KR": "한식", "EN": "Korean"},
            "title": {"KR": "어남선생 갈배물회", "EN": "Eonam's Pear Mulhoe"},
            "summary": {
                "KR": "갈배 음료와 3·8·4 황금비율 양념장으로 10분 만에 완성하는 시원한 물회 (KBS 편스토랑)",
                "EN": "Refreshing Korean raw fish cold soup with pear drink and 3·8·4 sauce ratio in 10 mins",
            },
            "total_time": {"KR": "10분", "EN": "10 min"},
            "difficulty": {"KR": "쉬움", "EN": "Easy"},
            "prep_cook": {"KR": "5/5분", "EN": "5/5 min"},
            "base_servings": 2,
            "current_servings": 2,
            "url": "https://www.youtube.com/watch?v=mDBxzPS_6HQ",
            "thumb": "https://img.youtube.com/vi/mDBxzPS_6HQ/hqdefault.jpg",
            "ingredients": [
                {"name": {"KR": "갈배 음료 (238ml 소캔)", "EN": "Korean Pear Drink (238ml)"}, "amount": 1, "unit": {"KR": "캔", "EN": " can"}, "note": "(238ml)"},
                {"name": {"KR": "설탕", "EN": "Sugar"}, "amount": 3, "unit": {"KR": "큰술", "EN": " tbsp"}, "note": ""},
                {"name": {"KR": "식초", "EN": "Vinegar"}, "amount": 8, "unit": {"KR": "큰술", "EN": " tbsp"}, "note": ""},
                {"name": {"KR": "고추장", "EN": "Gochujang"}, "amount": 4, "unit": {"KR": "큰술", "EN": " tbsp"}, "note": ""},
                {"name": {"KR": "액젓 또는 참치액", "EN": "Fish sauce or Tuna extract"}, "amount": 1, "unit": {"KR": "큰술", "EN": " tbsp"}, "note": ""},
                {"name": {"KR": "다진 마늘", "EN": "Minced garlic"}, "amount": 1, "unit": {"KR": "큰술", "EN": " tbsp"}, "note": ""},
                {"name": {"KR": "오이", "EN": "Cucumber"}, "amount": 0.5, "unit": {"KR": "개", "EN": " pc"}, "note": ""},
                {"name": {"KR": "청양고추", "EN": "Cheongyang chili pepper"}, "amount": 1, "unit": {"KR": "개", "EN": " pc"}, "note": ""},
                {"name": {"KR": "소면", "EN": "Somyeon noodles"}, "amount": 2, "unit": {"KR": "인분", "EN": " servings"}, "note": ""},
            ],
            "steps": {
                "KR": [
                    "볼에 갈배 음료, 설탕 3큰술, 식초 8큰술, 고추장 4큰술, 참치액 1큰술, 다진 마늘 1큰술을 넣고 잘 섞어 양념장을 만듭니다.",
                    "양념장은 냉동실에 잠시 넣어 살얼음이 살짝 끼게 차갑게 준비합니다.",
                    "오이와 청양고추 등 채소를 먹기 좋게 채 썰어 그릇에 담습니다.",
                    "넓은 프라이팬에 소면을 2분 삶아 찬물에 헹군 뒤, 회와 함께 올리고 차가운 육수를 부어 완성합니다.",
                ],
                "EN": [
                    "Mix pear drink, 3 tbsp sugar, 8 tbsp vinegar, 4 tbsp gochujang, 1 tbsp tuna extract, and 1 tbsp minced garlic in a bowl.",
                    "Chill the sauce mixture in the freezer until slightly slushy.",
                    "Julienne cucumber and chili pepper into bite-sized strips and place in a bowl.",
                    "Boil somyeon for 2 mins in a wide pan, rinse cold, top with fish, and pour the icy broth over.",
                ],
            },
            "tips": {
                "KR": "예시 데이터입니다. 목록에서 실제 유튜브 링크로 변환하시면 영상 속 레시피로 자동 정리됩니다.",
                "EN": "This is sample data. Paste a real YouTube link on the main page to extract an actual recipe.",
            },
            "is_sample": True,
        }
    ]

# 선택적 비밀번호 잠금 (APP_PASSWORD가 설정된 경우에만 작동)
if APP_PASSWORD and not st.session_state.get("authenticated", False):
    t_pw = UI_TEXT[st.session_state.lang]
    st.markdown(f"<h2 style='text-align:center;'>🍲 {t_pw['app_name']}</h2>", unsafe_allow_html=True)
    pw = st.text_input(t_pw["pw_prompt"], type="password")
    if st.button("확인", type="primary", use_container_width=True):
        if pw == APP_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error(t_pw["pw_error"])
    st.stop()

lang = st.session_state.lang
t = UI_TEXT[lang]

# ---------------------------------------------------------
# 6. 공통 헤더 (로고 + KR/EN 전환 버튼)
# ---------------------------------------------------------
h_col1, h_col2 = st.columns([3.2, 1.3], vertical_alignment="center")
with h_col1:
    st.markdown(
        f"""
        <div class="hk-header">
            <div class="hk-logo">🍲</div>
            <div>
                <p class="hk-title">{t['app_name']}</p>
                <p class="hk-subtitle">{t['subtitle']}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h_col2:
    b_kr, b_en = st.columns(2)
    with b_kr:
        if st.button("KR", type="primary" if lang == "KR" else "secondary", use_container_width=True):
            st.session_state.lang = "KR"
            st.rerun()
    with b_en:
        if st.button("EN", type="primary" if lang == "EN" else "secondary", use_container_width=True):
            st.session_state.lang = "EN"
            st.rerun()

st.write("")

# ---------------------------------------------------------
# 7. 상세 화면 vs 홈 목록 화면
# ---------------------------------------------------------
if st.session_state.view_idx is not None and 0 <= st.session_state.view_idx < len(st.session_state.recipes):
    idx = st.session_state.view_idx
    recipe = st.session_state.recipes[idx]

    if st.button(t["back"]):
        st.session_state.view_idx = None
        st.rerun()

    badge_html = (
        f"<span class='badge-cat'>{recipe['cat_label'][lang]}</span>"
        f"<span class='badge-cat'>{recipe['sub_tag'][lang]}</span>"
        f"<span class='badge-live'>{t['sample_badge'] if recipe.get('is_sample') else t['live_badge']}</span>"
    )
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-flex">
                <div style="flex:1; min-width:0;">
                    <div>{badge_html}</div>
                    <p class="hero-title">{recipe['title'][lang]}</p>
                    <p class="hero-summary">{recipe['summary'][lang]}</p>
                </div>
                <img class="hero-thumb" src="{recipe['thumb']}" />
            </div>
            <div class="hero-link-box">▶ {recipe['url']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(f"<div class='stat-card'><div class='stat-label'>{t['total_time']}</div><div class='stat-value'>{recipe['total_time'][lang]}</div></div>", unsafe_allow_html=True)
    with s2:
        st.markdown(f"<div class='stat-card'><div class='stat-label'>{t['difficulty']}</div><div class='stat-value'>{recipe['difficulty'][lang]}</div></div>", unsafe_allow_html=True)
    with s3:
        st.markdown(f"<div class='stat-card'><div class='stat-label'>{t['prep_cook']}</div><div class='stat-value'>{recipe['prep_cook'][lang]}</div></div>", unsafe_allow_html=True)

    st.write("")

    # 인분 조절
    base_srv = max(1, int(recipe.get("base_servings", 2)))
    curr_srv = max(1, int(recipe.get("current_servings", base_srv)))
    sc1, sc2, sc3, sc4 = st.columns([2.2, 0.7, 1.1, 0.7], vertical_alignment="center")
    with sc1:
        st.markdown(f"**{t['serving_ctrl']}** ({base_srv}{t['serving_base_suffix']})")
    with sc2:
        if st.button("－", key=f"srv_minus_{idx}", use_container_width=True) and curr_srv > 1:
            recipe["current_servings"] = curr_srv - 1
            st.rerun()
    with sc3:
        st.markdown(f"<div style='text-align:center; font-weight:800;'>{curr_srv}{t['serving_unit']}</div>", unsafe_allow_html=True)
    with sc4:
        if st.button("＋", key=f"srv_plus_{idx}", use_container_width=True) and curr_srv < 10:
            recipe["current_servings"] = curr_srv + 1
            st.rerun()

    ratio = curr_srv / base_srv

    # 재료 체크리스트
    ings = recipe.get("ingredients", [])
    checked_count = sum(1 for i in range(len(ings)) if st.session_state.get(f"chk_{idx}_{i}", False))
    st.markdown(
        f"#### {t['ing_title']} <span class='badge-prog'>{checked_count}/{len(ings)} {t['done']}</span>",
        unsafe_allow_html=True,
    )
    for i, ing in enumerate(ings):
        c_chk, c_amt = st.columns([3, 1.2])
        with c_chk:
            st.checkbox(ing["name"][lang], key=f"chk_{idx}_{i}")
        with c_amt:
            scaled = format_amount(ing["amount"] * ratio)
            unit = ing["unit"][lang] if isinstance(ing["unit"], dict) else ing["unit"]
            note = f" {ing.get('note', '')}" if ing.get("note") else ""
            st.markdown(f"<div class='ing-amt'>{scaled}{unit}{note}</div>", unsafe_allow_html=True)

    # 조리 순서
    st.markdown(f"#### {t['steps_title']}")
    for n, step_text in enumerate(recipe["steps"][lang], start=1):
        st.markdown(
            f"<div class='step-row'><span class='step-num'>{n}</span>{step_text}</div>",
            unsafe_allow_html=True,
        )

    if recipe.get("tips", {}).get(lang):
        st.info(f"**{t['tip']}:** {recipe['tips'][lang]}")

else:
    # 유튜브 링크 변환 카드
    with st.container(border=True):
        tc1, tc2 = st.columns([2.4, 1.2], vertical_alignment="center")
        with tc1:
            st.markdown(f"**{t['convert_title']}**")
        with tc2:
            if st.button(t["sample_btn"], use_container_width=True):
                st.session_state.url_input = "https://www.youtube.com/watch?v=mDBxzPS_6HQ"
                st.rerun()

        url_val = st.text_input(
            "YouTube URL",
            value=st.session_state.url_input,
            placeholder=t["url_ph"],
            label_visibility="collapsed",
        )
        st.session_state.url_input = url_val

        if st.button(t["make_btn"], type="primary", use_container_width=True):
            vid = extract_video_id(url_val)
            if not vid:
                st.error(t["bad_url"])
            elif not GEMINI_API_KEY:
                st.warning(t["no_key"])
            else:
                with st.spinner(t["spinner"]):
                    try:
                        new_recipe = generate_recipe_from_youtube(url_val.strip(), vid)
                        st.session_state.recipes.insert(0, new_recipe)
                        st.session_state.view_idx = 0
                        st.session_state.url_input = ""
                        st.rerun()
                    except Exception as e:
                        st.error(f"변환 중 오류가 발생했습니다: {e}")

        st.caption(t["caption"])

    # 검색 & 카테고리 필터
    search_q = st.text_input("Search", placeholder=t["search_ph"], label_visibility="collapsed").strip().lower()
    cat_cols = st.columns(len(t["cats"]))
    for col, (ckey, clabel) in zip(cat_cols, t["cats"]):
        with col:
            if st.button(clabel, type="primary" if st.session_state.cat_key == ckey else "secondary", use_container_width=True):
                st.session_state.cat_key = ckey
                st.rerun()

    filtered = []
    for real_i, r in enumerate(st.session_state.recipes):
        if st.session_state.cat_key != "all" and r.get("category_key") != st.session_state.cat_key:
            continue
        haystack = " ".join([
            r["title"]["KR"], r["title"]["EN"],
            r["summary"]["KR"], r["summary"]["EN"],
            " ".join(ing["name"]["KR"] + " " + ing["name"]["EN"] for ing in r.get("ingredients", [])),
        ]).lower()
        if search_q and search_q not in haystack:
            continue
        filtered.append((real_i, r))

    st.markdown(f"**{t['my_recipes']}** · {len(filtered)}{t['saved']}")
    if not filtered:
        st.caption(t["empty_search"])
    else:
        for real_i, r in filtered:
            with st.container(border=True):
                st.markdown(f"<img class='recipe-thumb' src='{r['thumb']}' />", unsafe_allow_html=True)
                st.markdown(
                    f"<span class='badge-cat'>{r['cat_label'][lang]}</span>"
                    f"<span class='badge-live'>{t['sample_badge'] if r.get('is_sample') else t['live_badge']}</span>"
                    f"<p class='recipe-title'>{r['title'][lang]}</p>"
                    f"<p class='recipe-summary'>{r['summary'][lang]}</p>"
                    f"<p class='recipe-meta'>⏱ {r['total_time'][lang]} · {r['difficulty'][lang]} · {r['base_servings']}{t['serving_unit']}</p>",
                    unsafe_allow_html=True,
                )
                if st.button(t["open_btn"], key=f"open_{real_i}", use_container_width=True):
                    st.session_state.view_idx = real_i
                    st.rerun()
