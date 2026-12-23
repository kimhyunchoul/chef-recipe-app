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
.hero-title { font-size: 1.35rem; font-weight:

search_q = st.text_input(
    "검색",
    placeholder="🔍 요리 이름
