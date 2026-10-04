import base64
import os
import streamlit as st
import pandas as pd

# Streamlit 상단 헤더, 메뉴 숨기기 및 사진 비율 강제 고정 CSS
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stHeader"] {display: none !important;}
    
    /* ⭐ 1. 사진이 들어가는 상자를 가로 100%로 쫙 펴고 가운데 정렬! */
    [data-testid="stImage"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
    }
    
    /* ⭐ 2. 사진 크기 고정 및 한가운데 쐐기 박기 */
    [data-testid="stImage"] img {
        max-width: 250px !important; /* 원하는 최대 크기 (원하면 늘려도 됨) */
        aspect-ratio: 1 / 1;  /* 1:1 정사각형 틀 유지 */
        object-fit: contain;  /* 잘림 방지 */
        border-radius: 12px;  /* 모서리 둥글게 */
        margin: 0 auto !important; /* 💖 무조건 정중앙으로 밀어넣기 */
    }
    </style>
    """,
    unsafe_allow_html=True,
)

IMAGE_DIR = "images"
CHIIKAWA_PATH = os.path.join(IMAGE_DIR, "chiikawa.png")

# 구글 시트 데이터 불러오기
SHEET_ID = "1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI" 
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=10)
def load_data():
    return pd.read_csv(SHEET_URL)

try:
    df = load_data()
except Exception as e:
    st.error("데이터베이스(구글 시트)를 불러오지 못했습니다.")
    st.stop()

# 배경화면(base64) 설정
def get_base64_image(image_path):
  with open(image_path, "rb") as f:
    return base64.b64encode(f.read()).decode()

if os.path.exists(CHIIKAWA_PATH):
  img_base64 = get_base64_image(CHIIKAWA_PATH)
  st.markdown(
      f"""
        <style>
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

st.title("당신의 이름은 무엇입니까!?")

# 2. 검색 및 출력 로직
input_name = st.text_input("▼여기에 입력하세요").strip()

if input_name:
    matched_row = df[df['name'] == input_name]

    if not matched_row.empty:
        # 설명 출력
        description = matched_row['text'].values[0]
        st.info(description)

        # 이미지 출력
        img_val = matched_row['image'].values[0]
        
        if pd.notna(img_val):
            # ⭐ 여러 사진을 쉼표(,) 기준으로 리스트로 쪼갭니다
            img_list = [img.strip() for img in str(img_val).split(",")]
            
            # ⭐ 사진 개수만큼 화면을 가로로 분할합니다 (예: 2장이면 2등분)
            cols = st.columns(len(img_list))
            
            # 분할된 공간(col)마다 사진을 하나씩 넣습니다
            for i, img_str in enumerate(img_list):
                with cols[i]:
                    if img_str.startswith("http"):
                        st.image(img_str, use_container_width=True)
                    else:
                        img_path = os.path.join(IMAGE_DIR, img_str)
                        if os.path.exists(img_path):
                            st.image(img_path, use_container_width=True)
                        else:
                            st.warning("사진 없음")
    else:
        st.info("모르는 사람입니당")
  
