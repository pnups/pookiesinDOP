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
    [data-testid="stToolbar"] {display: none !important;}
    [data-testid="stDecoration"] {display: none !important;}
    [data-testid="stStatusWidget"] {display: none !important;}
    [data-testid="stAppViewerToolbar"] {display: none !important;}
    
    /* 깃허브 프로필 및 관련 앵커 링크 강제 숨김 */
    a[href*="github.com"] {display: none !important;}
    button[title*="GitHub"] {display: none !important;}
    </style>
    """,
    unsafe_allow_html=True,
)
IMAGE_DIR = "images"
CHIIKAWA_PATH = os.path.join(IMAGE_DIR, "chiikawa.png")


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

# 2. 이름별 텍스트 및 개별 사진 매칭 (images 폴더 내 파일명)
profiles = {
    "제효령": {
        "text": (
            "당신은 천탁을 좋아하는 사람입니다. 구구향에서 꼭 유육돤 덮밥을"
            " 시켜보셔요. 술이 술술 넘어갑니다"
        ),
        "image": "person_jehyoryeong.jpg",
    },
    "윤지원": {
        "text": "롱샷 그만 보고 이제 공부하세요",
        "image": "윤지원.jpg",
    },
    "조성우": {
        "text": "서영이 남편이자 gpt와 가장 많은 대화를 한 철학도",
        "image": "조성우.png",
    },
    "권순엽": {
        "text": (
            "노동을 통한 자아실현이 안 되는 곳에서도 자아실현을 하는 것이"
            " 인간승리"
        ),
        "image": "권순엽.jpg",
    },
    "이정원": {
        "text": "배드민턴은 즐거워~~ 윤리학은 ~즐거워~~",
        "image": "이정원.png",
    },
    "김은혜": {
        "text": "KB의 역사는 기므네 이전과 이후로 나뉜다.",
        "image": "김은혜.jpg",
    },
    "권준원": {
        "text": "공소청장 중수청장 동시에 맡자",
        "image": "권준원.png",
    },
    "김세현": {
        "text": "세비나스, 재림 레비나스!",
        "image": "김세현.jpg",
    },
    "최민우": {
        "text": "즐거운 군 생활~",
        "image": "최민우.png",
    },
    "한리린": {
        "text": "그저 자랑스럽다. 전문직을 하는게 어떤지...?",
        "image": "한리린.jpg",
    },
    "이은우": {
        "text": "은우 이번에 옷 가방 신발 아예 새로 샀던데, 아주 잘 샀음!!",
        "image": "이은우.png",
    },
    "김태영": {
        "text": "사랑니는 잘 발치되었는지..?",
        "image": "김태영.jpg",
    },
    "유승현": {
        "text": (
            "가방에 붙인 은혼 뱃지 효령이가 자기 나노바나나 인형이랑 바꾸고"
            " 싶어하던데, 어떠실까요!!?"
        ),
        "image": "유승현.png",
    },
}

name = st.text_input("당신의 이름은?").strip()

if name:
  if name in profiles:
    # 텍스트 설명 출력
    st.info(profiles[name]["text"])

    # 개별 사진 출력 (없거나 아직 안 올린 사진이면 치이카와 띄우기)
    img_file = profiles[name].get("image")
    person_img_path = (
        os.path.join(IMAGE_DIR, img_file) if img_file else None
    )

    if person_img_path and os.path.exists(person_img_path):
      st.image(person_img_path, use_container_width=True)
  else:
    st.info("모르는 사람입니당")
    if os.path.exists(CHIIKAWA_PATH):
      st.image(CHIIKAWA_PATH, use_container_width=True)
