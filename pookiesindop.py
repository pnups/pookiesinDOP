import streamlit as st

# 전체 배경화면 설정 (치이카와 원본 깃허브 이미지 링크 활용)
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("https://raw.githubusercontent.com/pnups/pookiesinDOP/main/images/chiikawa.png");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("당신의 이름은!?")

# 이름별 딕셔너리 데이터
responses = {
    "제효령": (
        "당신은 천탁을 좋아하는 사람입니다. 구구향에서 꼭 유육돤 덮밥을"
        " 시켜보셔요. 술이 술술 넘어갑니다"
    ),
    "윤지원": "롱샷 그만 보고 이제 공부하세요",
    "조성우": "서영이 남편이자 gpt와 가장 많은 대화를 한 철학도",
    "권순엽": (
        "노동을 통한 자아실현이 안 되는 곳에서도 자아실현을 하는 것이"
        " 인간승리"
    ),
    "이정원": "배드민턴은 즐거워~~ 윤리학은 ~즐거워~~",
    "김은혜": "KB의 역사는 기므네 이전과 이후로 나뉜다.",
    "권준원": "공소청장 중수청장 동시에 맡자",
    "김세현": "세비나스, 재림 레비나스!",
    "최민우": "즐거운 군 생활~",
    "한리린": "그저 자랑스럽다. 전문직을 하는게 어떤지...?",
    "이은우": "은우 이번에 옷 가방 신발 아예 새로 샀던데, 아주 잘 샀음!!",
    "김태영": "사랑니는 잘 발치되었는지..?",
    "유승현": (
        "가방에 붙인 은혼 뱃지 효령이가 자기 나노바나나 인형이랑 바꾸고"
        " 싶어하던데, 어떠실까요!!?"
    ),
}

name = st.text_input("당신의 이름은?").strip()

if name:
    result = responses.get(name, "모르는 사람입니당")
    # '입력한 이름:' 및 '결과:' 문구를 제거하고 내용만 출력합니다.
    st.info(result)
