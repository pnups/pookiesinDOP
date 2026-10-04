import base64
import os
import streamlit as st
import pandas as pd

# Streamlit 상단 헤더, 메뉴 숨기기 및 사진 비율 고정 CSS
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stHeader"] {display: none !important;}
    
    /* 사진이 잘리지 않게 틀 안에 쏙 넣기 */
    [data-testid="stImage"] img {
        aspect-ratio: 1 / 1;
        object-fit: contain;
        border-radius: 12px;
        background-color: transparent;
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
            background-color: rgba(255, 255, 255, 0.90);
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

# 검색 및 출력 로직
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
            img_list = [img.strip() for img in str(img_val).split(",")]
            
            # ⭐ [핵심] 사진 개수에 따라 배치를 완전히 다르게 설정!
            if len(img_list) == 1:
                # 사진이 1장일 때는 양옆에 여백(기둥)을 1 비율로, 가운데를 1.5 비율로 세워서 중앙 고정!
                col1, col2, col3 = st.columns([1, 1.5, 1])
                with col2:
                    img_str = img_list[0]
                    if img_str.startswith("http"):
                        st.image(img_str, use_container_width=True)
                    else:
                        img_path = os.path.join(IMAGE_DIR, img_str)
                        if os.path.exists(img_path):
                            st.image(img_path, use_container_width=True)
            else:
                # 사진이 2장 이상일 때는 개수만큼 등분합니다.
                cols = st.columns(len(img_list))
                for i, img_str in enumerate(img_list):
                    with cols[i]:
                        if img_str.startswith("http"):
                            st.image(img_str, use_container_width=True)
                        else:
                            img_path = os.path.join(IMAGE_DIR, img_str)
                            if os.path.exists(img_path):
                                st.image(img_path, use_container_width=True)
    else:
        st.info("모르는 사람입니당")
