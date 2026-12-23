import json
import os
import re
from google import genai
from google.genai import types
import streamlit as st

st.set_page_config(page_title="한끼노트", page_icon="🍲", layout="centered")

# ---------------------------------------------------------
# 1. 한끼노트 스타일 CSS (사진 2장 디자인 반영)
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
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

/* 헤더 */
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

/* 버튼 공통 */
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

/* 입력창 */
div[data-baseweb="input"] {
    border-radius: 12px !important;
    border-color: #E5DCD0 !important;
    background-color: #FFFFFF !important;
}

/* 뱃지 */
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
