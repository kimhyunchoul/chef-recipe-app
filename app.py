import os
import streamlit as st
from google import genai
from google.genai import types

# 핸드폰 화면에 맞춘 기본 설정
st.set_page_config(page_title="셰프 유튜브 레시피", page_icon="🍳", layout="centered")
st.title("🍳 유튜브 레시피 변환기")

# 1. 클라우드 금고(Secrets)에서 비밀번호와 API 키 가져오기
APP_PASSWORD = os.getenv("APP_PASSWORD") or st.secrets.get("APP_PASSWORD", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

# 2. 비밀번호 확인
pw = st.text_input("입장 비밀번호를 입력하세요", type="password")
if not pw:
    st.info("요리사 전용 비밀번호를 입력해 주세요.")
    st.stop()
if pw != APP_PASSWORD:
    st.error("비밀번호가 틀렸습니다.")
    st.stop()

# 상태 저장소 초기화 (인분 버튼을 눌러도 결과가 유지·갱신되도록)
if "servings" not in st.session_state:
    st.session_state.servings = "영상 원본"
if "last_url" not in st.session_state:
    st.session_state.last_url = ""
if "recipe_result" not in st.session_state:
    st.session_state.recipe_result = ""

# 3. 깔끔한 1줄 세로 배치 입력 화면
youtube_url = st.text_input(
    "유튜브 요리 영상 링크",
    placeholder="https://www.youtube.com/watch?v=...",
)

language = st.radio(
    "출력 언어",
    ["한국어", "English (영어)", "한국어 + English"],
    horizontal=True,
)

# Gemini 호출 함수 (503 혼잡 시 예비 모델 자동 전환)
def fetch_recipe(url, target_servings, lang):
    client = genai.Client(api_key=GEMINI_API_KEY)

    if target_servings == "영상 원본":
        scale_instruction = "영상에 나온 원래 인분 수와 재료 계량을 그대로 표로 정리해줘."
    else:
        scale_instruction = (
            f"영상의 원래 인분 수를 파악한 뒤, 모든 재료의 계량을 "
            f"**{target_servings} 기준**으로 정확히 비율 계산(환산)해서 표로 정리해줘. "
            f"(표에 '재료 / 원본 계량 / {target_servings} 환산 계량' 컬럼을 넣어줘)"
        )

    if lang == "English (영어)":
        lang_instruction = "Write the entire response in clear, natural English suitable for a professional kitchen."
    elif lang == "한국어 + English":
        lang_instruction = "모든 항목(요리 이름, 재료명, 조리 순서, 팁)을 한국어와 영어(English)로 나란히 병기해줘."
    else:
        lang_instruction = "전체 내용을 자연스럽고 명확한 한국어로 정리해줘."

    prompt = f"""
이 유튜브 요리 영상을 보고 아래 형식에 맞춰 깔끔하게 정리해줘.

[언어 지시]
{lang_instruction}

[계량 지시]
{scale_instruction}

[출력 형식]
1. 요리 이름
2. 기준 인분 수 및 재료/계량 (표 형식)
3. 조리 순서 (단계별)
4. 요리 팁 및 주의사항
"""
    last_error = None
    for model_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=types.Content(
                    parts=[
                        types.Part(file_data=types.FileData(file_uri=url)),
                        types.Part(text=prompt),
                    ]
                ),
            )
            return response.text, None
        except Exception as err:
            last_error = err
            continue
    return None, last_error

# 메인 실행 버튼 (1줄 꽉 차게)
if st.button("레시피 뽑기", type="primary", use_container_width=True):
    if not youtube_url.startswith("http"):
        st.warning("올바른 유튜브 링크를 입력해 주세요.")
    else:
        st.session_state.last_url = youtube_url
        with st.spinner(f"'{st.session_state.servings}' 기준으로 레시피를 분석하는 중..."):
            text, err = fetch_recipe(youtube_url, st.session_state.servings, language)
            if text:
                st.session_state.recipe_result = text
            else:
                st.error(f"분석 중 오류가 발생했습니다: {err}")

# 4. 인분 수 버튼 (누르면 즉시 해당 인분 수로 레시피 다시 계산!)
if st.session_state.last_url:
    st.markdown("---")
    st.write("**인분 수 변경 (버튼을 누르면 바로 다시 계산됩니다):**")
    
    serving_options = ["영상 원본", "1인분", "4인분", "10인분", "20인분", "50인분"]
    cols = st.columns(3)  # 핸드폰에서 누르기 좋게 3개씩 2줄로 큼직하게 배치
    for idx, opt in enumerate(serving_options):
        with cols[idx % 3]:
            btn_type = "primary" if st.session_state.servings == opt else "secondary"
            if st.button(opt, key=f"srv_{opt}", type=btn_type, use_container_width=True):
                st.session_state.servings = opt
                with st.spinner(f"{opt} 기준으로 계량을 다시 계산하는 중..."):
                    text, err = fetch_recipe(st.session_state.last_url, opt, language)
                    if text:
                        st.session_state.recipe_result = text
                        st.rerun()
                    else:
                        st.error(f"오류가 발생했습니다: {err}")

# 결과 출력
if st.session_state.recipe_result:
    st.success(f"완료! (현재 기준: {st.session_state.servings})")
    st.markdown(st.session_state.recipe_result)
