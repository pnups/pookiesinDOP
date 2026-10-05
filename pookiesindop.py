"""부산대학교 철학과 이름 검색 페이지."""

import base64
import html
import unicodedata
from pathlib import Path
from textwrap import dedent
from urllib.parse import urlparse

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# ⭐ 카카오톡 공유 제목 / 웹 브라우저 탭 이름 변경 (무조건 최상단에 작성!)
st.set_page_config(
    page_title="철학과 칭구들",  # 카카오톡에 뜰 제목
    page_icon="☘️",           # 웹 탭에 뜰 아이콘
)

IMAGE_DIR = Path(__file__).resolve().parent / "images"
SHEET_ID = "1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"


@st.cache_data(ttl=10)
def load_data():
    return pd.read_csv(SHEET_URL, dtype=str, keep_default_na=False)


def normalize_name(value):
    return " ".join(unicodedata.normalize("NFC", str(value)).strip().split())


def image_source(value):
    value = value.strip()
    if not value:
        return None
    parsed = urlparse(value)
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return value
    if parsed.scheme or value.startswith("//"):
        return None
    path = (IMAGE_DIR / value).resolve()
    if path.is_relative_to(IMAGE_DIR.resolve()) and path.is_file():
        return str(path)
    return None


try:
    df = load_data()
except Exception:
    st.error("구글 시트를 불러오지 못했습니다.")
    st.stop()

if not {"name", "text", "image"}.issubset(df.columns):
    st.error("구글 시트에 name, text, image 열이 필요합니다.")
    st.stop()

df = df.copy()
df["_name"] = df["name"].map(normalize_name)


background = """
    background-color: #00ffff !important;
    background-image: 
        repeating-linear-gradient(45deg, #ff00ff 25%, transparent 25%, transparent 75%, #ff00ff 75%, #ff00ff), 
        repeating-linear-gradient(45deg, #ff00ff 25%, #00ffff 25%, #00ffff 75%, #ff00ff 75%, #ff00ff) !important;
    background-position: 0 0, 15px 15px !important;
    background-size: 30px 30px !important;
"""

st.markdown(
    dedent("""
    <style>
    :root { color-scheme: light; }
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        color: #292d30 !important;
        background-color: #f4efe8 !important;
    }
    [data-testid="stAppViewContainer"] {
        __BACKGROUND__
        background-size: cover !important;
        background-position: center center !important;
        background-repeat: no-repeat !important;
        background-attachment: fixed !important;
    }
    #MainMenu, footer, header, [data-testid="stHeader"] { display: none !important; }
    .block-container {
        max-width: 580px !important;
        margin: 64px auto 40px;
        padding: 36px 38px 40px !important;
        border-radius: 18px;
        background: rgba(255, 255, 255, .72);
        box-shadow: 0 12px 36px rgba(24, 32, 37, .16);
    }
    .site-name { color: #3d5554; font-size: 13px; font-weight: 600; }
    .page-title { color: #222c2d; font-size: 31px; font-weight: 750;
        line-height: 1.3; letter-spacing: -.04em; margin: 6px 0 27px; }
    [data-testid="stTextInput"] label,
    [data-testid="stCheckbox"] p,
    [data-testid="stToggle"] p,
    [data-testid="stWidgetLabel"] p {
        color: #292d30 !important;
        font-weight: 600;
    }
    [data-testid="stTextInput"] input {
        min-height: 49px;
        color: #202729 !important;
        -webkit-text-fill-color: #202729 !important;
        background: #fff !important;
        border: 1px solid #849797 !important;
        border-radius: 9px !important;
        font-size: 16px !important;
    }
    [data-testid="stTextInput"] input::placeholder {
        color: #687675 !important;
        -webkit-text-fill-color: #687675 !important;
        opacity: 1;
    }
    [data-testid="stTextInput"] input:focus {
        border-color: #315e60 !important;
        box-shadow: 0 0 0 3px rgba(49, 94, 96, .16) !important;
    }
    .result { margin-top: 24px; }
    .result p { color: #293538; font-size: 17px; line-height: 1.75;
        margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
    .no-result { color: #405153; font-size: 15px; margin-top: 23px; }
    [data-testid="stImage"] { margin: 18px auto 0; max-width: 460px; }
    [data-testid="stImage"] img {
        display: block; width: 100%; max-height: 440px;
        object-fit: contain; border-radius: 9px; background: rgba(255, 255, 255, .25);;
    }
    @media (max-width: 640px) {
        [data-testid="stAppViewContainer"] {
            background-attachment: scroll !important;
            background-position: center top !important;
        }
        .block-container {
            width: calc(100% - 28px);
            margin: 14px auto 30px;
            padding: 25px 22px 30px !important;
            border-radius: 15px;
        }
        .page-title { font-size: 27px; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important; width: 100% !important; min-width: 0 !important;
        }
    }
    </style>
    """).replace("__BACKGROUND__", background),
    unsafe_allow_html=True,
)

# 1. 페이지 제목 렌더링
st.markdown('<div class="page-title">철학과 칭구들</div>', unsafe_allow_html=True)

# 2. 브라우저 자체적으로 즉시 작동하는 BGM 스위치 (모바일 크롬 정책 우회용)
audio_path = Path(__file__).resolve().parent / "bgm_trialforest.mp3"
if audio_path.is_file():
    audio_base64 = base64.b64encode(audio_path.read_bytes()).decode("ascii")
    
    # HTML, CSS, JS를 이용해 직접 만든 체크박스 스위치
    custom_player_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ margin: 0; padding: 0; background: transparent; font-family: sans-serif; }}
            .toggle-container {{ 
                display: flex; align-items: center; 
                font-size: 16px; font-weight: 600; color: #292d30; cursor: pointer; 
            }}
            input[type="checkbox"] {{ 
                width: 18px; height: 18px; margin-right: 8px; cursor: pointer; 
            }}
        </style>
    </head>
    <body>
        <audio id="bgm" loop>
            <source src="data:audio/mpeg;base64,{audio_base64}" type="audio/mpeg">
        </audio>
        <label class="toggle-container">
            <input type="checkbox" id="bgm-toggle">
            🎵 bgm을 들어보셔요🎵
        </label>

        <script>
            const audio = document.getElementById('bgm');
            const toggle = document.getElementById('bgm-toggle');
            
            toggle.addEventListener('change', function() {{
                if(this.checked) {{
                    audio.play(); // 터치 즉시 재생
                }} else {{
                    audio.pause(); // 끄기
                }}
            }});
        </script>
    </body>
    </html>
    """
    
    # iframe 컴포넌트로 삽입하여 파이썬 서버 통신 없이 즉시 JS 실행
    components.html(custom_player_html, height=45)
input_name = st.text_input("이름", placeholder="이름을 입력하세요").strip()
if input_name:
    matched = df[df["_name"] == normalize_name(input_name)]
    if matched.empty:
        st.markdown('<div class="no-result">아직 없음 ㅠㅠ</div>', unsafe_allow_html=True)
    else:
        row = matched.iloc[0]
        description = html.escape(row["text"].strip())
        st.markdown(
            f'<div class="result"><p>{description}</p></div>',
            unsafe_allow_html=True,
        )
        images = [image_source(item) for item in row["image"].split(",")]
        images = [item for item in images if item]
        for start in range(0, len(images), 2):
            pair = images[start:start + 2]
            if len(pair) == 1:
                st.image(pair[0], use_container_width=True)
            else:
                columns = st.columns(2, gap="small")
                for column, source in zip(columns, pair):
                    with column:
                        st.image(source, use_container_width=True)
