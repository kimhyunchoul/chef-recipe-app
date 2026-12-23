import json
import os
import re
from google import genai
from google.genai import types
import streamlit as st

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
# 2. Secrets에서 API 키 및 비밀번호 불러오기
# ---------------------------------------------------------
APP_PASSWORD = os.getenv("APP_PASSWORD") or st.secrets.get("APP_PASSWORD", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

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
        "translate_btn": "🌐 영어로 번역하기 (AI)",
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
        "translate_btn": "🌐 Translate to English (AI)",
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
# 4. 세션 상태 초기화 (한/영 이중 언어 예시 데이터 포함)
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
                    "삶아 찬물에 헹군 소면과 회를 올리고 차가운 육수를 부어 완성합니다.",
                ],
                "EN": [
                    "Mix pear drink, 3 tbsp sugar, 8 tbsp vinegar, 4 tbsp gochujang, 1 tbsp tuna extract, and 1 tbsp minced garlic in a bowl.",
                    "Chill the sauce mixture in the freezer until slightly slushy.",
                    "Julienne cucumber and chili pepper into bite-sized strips and place in a bowl.",
                    "Top with boiled & rinsed somyeon noodles and sliced raw fish, then pour the icy broth over.",
                ],
            },
            "tips": {
                "KR": "예시 데이터입니다. 목록에서 실제 유튜브 링크로 변환하시면 영상 속 레시피로 자동 정리됩니다.",
                "EN": "This is sample data. Paste a real YouTube link on the main page to extract an actual recipe.",
            },
            "is_sample": True,
        }
    ]

