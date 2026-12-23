import os
import streamlit as st
from google import genai
from google.genai import types

# 페이지 기본 설정
st.set_page_config(page_title="셰프 유튜브 레시피", page_icon="🍳")
st.title("🍳 유튜브 레시피 변환기")

# 1. 클라우드 금고(Secrets)에서 비밀번호와 API 키 가져오기 (코드에 키가 안 보임!)
APP_PASSWORD = os.getenv("APP_PASSWORD") or st.secrets.get("APP_PASSWORD", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get(
    "GEMINI_API_KEY", ""
)

# 2. 비밀번호 확인 (다른 사람이 링크를 알아도 못 쓰게 막음)
pw = st.text_input("입장 비밀번호를 입력하세요", type="password")
if not pw:
  st.info("요리사 전용 비밀번호를 입력해 주세요.")
  st.stop()
if pw != APP_PASSWORD:
  st.error("비밀번호가 틀렸습니다.")
  st.stop()

# 3. 유튜브 링크 입력받기
youtube_url = st.text_input(
    "유튜브 요리 영상 링크를 붙여넣으세요",
    placeholder="https://www.youtube.com/watch?v=...",
)

if st.button("레시피 뽑기", type="primary"):
  if not youtube_url.startswith("http"):
    st.warning("올바른 유튜브 링크를 입력해 주세요.")
  else:
    with st.spinner("영상을 분석해 레시피를 정리하는 중입니다..."):
      try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        prompt = """
                이 유튜브 요리 영상을 보고 아래 형식에 맞춰 한국어로 깔끔하게 정리해줘.
                1. 요리 이름
                2. 필요한 재료 및 계량 (표나 목록으로)
                3. 조리 순서 (단계별로 쉽고 명확하게)
                4. 요리 팁 / 주의사항
                """
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=types.Content(
                parts=[
                    types.Part(
                        file_data=types.FileData(file_uri=youtube_url)
                    ),
                    types.Part(text=prompt),
                ]
            ),
        )
        st.success("레시피 정리가 완료되었습니다!")
        st.markdown(response.text)
      except Exception as e:
        st.error(f"분석 중 오류가 발생했습니다: {e}")
