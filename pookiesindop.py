import base64
import os
import streamlit as st

import streamlit as st

# Streamlit 상단 헤더, 메뉴, 깃허브 연동 툴바 및 푸터 전체 숨기기
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stHeader"] {display: none !important;}
    </style>
    """,
    unsafe_allow_html=True,
)
IMAGE_DIR = "images"
CHIIKAWA_PATH = os.path.join(IMAGE_DIR, "chiikawa.png")

# 구글 시트 데이터 불러오기 (실시간 반영)
SHEET_ID = "1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI" 
SHEET_URL = f"https://docs.google.com/spreadsheets/d/1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI/export?format=csv"

# 10초마다 구글 시트 변경사항을 새로고침하여 반영합니다.
@st.cache_data(ttl=10)
def load_data():
    return pd.read_csv(SHEET_URL)

try:
    df = load_data()
except Exception as e:
    st.error("데이터베이스(구글 시트)를 불러오지 못했습니다. 시트 주소와 공유 설정(링크가 있는 모든 사용자)을 확인해주세요.")
    st.stop()

# 1. chiikawa.png를 배경화면(base64)으로 설정
def get_base64_image(image_path):
  with open(image_path, "rb") as f:
    return base64.b64encode(f.read()).decode()


if os.path.exists(CHIIKAWA_PATH):
  img_base64 = get_base64_image(CHIIKAWA_PATH)
  st.markdown(
      f"""
        <style>
        /* 전체 배경에 chiikawa.png 적용 */
        [data-testid="stAppViewContainer"] {{
            background-image: url("data:image/png;base64,{img_base64}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(0, 0, 0, 0);
        }}
        /* 중앙 가독성 상자 */
        .block-container {{
            background-color: rgba(255, 255, 255, 0.88);
            padding: 2.5rem;
            border-radius: 18px;
            margin-top: 2rem;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
        }}
        </style>
        """,
      unsafe_allow_html=True,
  )

st.title("당신의 이름은!?")

# 2. 검색 및 출력 로직
input_name = st.text_input("당신의 이름은?").strip()

if input_name:
    # 데이터프레임에서 'name' 컬럼이 입력한 이름과 일치하는 행 찾기
    matched_row = df[df['name'] == input_name]

    if not matched_row.empty:
        # 'text' 컬럼의 설명 출력
        description = matched_row['text'].values[0]
        st.info(description)

        # 'image' 컬럼의 이미지 경로/주소 가져오기
        img_val = matched_row['image'].values[0]
        
        if pd.notna(img_val): # 이미지가 시트에 등록되어 있다면
            img_str = str(img_val).strip()
            # 웹 이미지 링크(http)를 직접 넣은 경우
            if img_str.startswith("http"):
                st.image(img_str, use_container_width=True)
            # 깃허브 images 폴더 안의 파일명(예: 제효령.png)인 경우
            else:
                img_path = os.path.join("images", img_str)
                if os.path.exists(img_path):
                    st.image(img_path, use_container_width=True)
                else:
                    st.warning("사진 파일을 찾을 수 없습니다.")
    else:
        st.info("모르는 사람입니당")
    if os.path.exists(CHIIKAWA_PATH):
      st.image(CHIIKAWA_PATH, use_container_width=True)
