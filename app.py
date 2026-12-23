import os
import streamlit as st
from google import genai
from google.genai import types

# 페이지 기본 설정
st.set_page_config(page_title="셰프 유튜브 레시피", page_icon="🍳")
st.title("🍳 유튜브 레시피 변환기")

# 1. 클라우드 금고(Secrets)에서 비밀번호와 API 키 가져오기
APP_PASSWORD = os.getenv("APP_PASSWORD") or st.secrets.get("APP_PASSWORD", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get(
    "GEMINI_API_KEY", ""
)

# 2. 비밀번호 확인
pw = st.text_input("입장 비밀번호를 입력하세요", type="password")
if not pw:
  st.info("요리사 전용 비밀번호를 입력해 주세요.")
  st.stop()
if pw != APP_PASSWORD:
  st.error("비밀번호가 틀렸습니다.")
  st.stop()

# 3. 유튜브 링크 및 옵션(인분 수 / 언어) 입력받기
youtube_url = st.text_input(
    "유튜브 요리 영상 링크를 붙여넣으세요",
    placeholder="https://www.youtube.com/watch?v=...",
)

col1, col2 = st.columns(2)
with col1:
  scale_mode = st.selectbox(
      "계량 기준 (인분 수)",
      ["영상 기준 원본", "직접 인분 수 지정"],
  )
  servings = None
  if scale_mode == "직접 인분 수 지정":
    servings = st.number_input(
        "몇 인분으로 계산할까요?",
        min_value=1,
        max_value=200,
        value=10,
        step=1,
    )

with col2:
  language = st.selectbox(
      "출력 언어 (Language)",
      ["한국어", "English (영어)", "한국어 + English 병기"],
  )

if st.button("레시피 뽑기", type="primary"):
  if not youtube_url.startswith("http"):
    st.warning("올바른 유튜브 링크를 입력해 주세요.")
  else:
    with st.spinner("영상을 분석해 레시피를 정리하는 중입니다..."):
      try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        if servings is not None:
          scale_instruction = (
              f"영상의 원래 인분 수를 먼저 파악한 뒤, 모든 재료의 계량을 "
              f"**{servings}인분 기준**으로 정확하게 비율 계산(환산)해서 표로 정리해줘. "
              f"(예: 원래 계량 → {servings}인분 환산 계량)"
          )
        else:
          scale_instruction = (
              "영상에 나온 원래 인분 수와 재료 계량을 그대로 표나 목록으로 정리해줘."
          )

        if language == "English (영어)":
          lang_instruction = (
              "Write the entire response in clear, natural English suitable for"
              " a professional kitchen."
          )
        elif language == "한국어 + English 병기":
          lang_instruction = (
              "모든 항목(요리 이름, 재료명, 조리 순서, 팁)을 한국어와 영어(English)로 나란히 병기해서 정리해줘."
          )
        else:
          lang_instruction = "전체 내용을 자연스럽고 명확한 한국어로 정리해줘."

        prompt = f"""
이 유튜브 요리 영상을 보고 아래 형식에 맞춰 깔끔하게 정리해줘.

[언어 지시]
{lang_instruction}

[계량 지시]
{scale_instruction}

[출력 형식]
1. 요리 이름 (Dish Name)
2. 기준 인분 수 및 필요한 재료 / 계량 (표 형식)
3. 조리 순서 (단계별로 명확하게)
4. 요리 팁 및 주의사항
"""

        # 혼잡(503) 시 예비 모델로 자동 전환
        response = None
        last_error = None
        for model_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]:
          try:
            response = client.models.generate_content(
                model=model_name,
                contents=types.Content(
                    parts=[
                        types.Part(
                            file_data=types.FileData(file_uri=youtube_url)
                        ),
                        types.Part(text=prompt),
                    ]
                ),
            )
            break
          except Exception as err:
            last_error = err
            continue

        if response is not None:
          st.success("레시피 정리가 완료되었습니다!")
          st.markdown(response.text)
        else:
          st.error(f"분석 중 오류가 발생했습니다: {last_error}")

      except Exception as e:
        st.error(f"분석 중 오류가 발생했습니다: {e}")
