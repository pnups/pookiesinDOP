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

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# BMP 배경 이미지
background_path = Path(__file__).resolve().parent / "bggifs" / "BCG_223.bmp"

if background_path.is_file():
    img_base64 = base64.b64encode(background_path.read_bytes()).decode("ascii")
    background = f"""
    <style>
    .stApp {{
        background-image: url("data:image/bmp;base64,{img_base64}") !important;
        background-repeat: repeat !important;
        background-size: auto !important;
    }}
    </style>
    """
    st.markdown(background, unsafe_allow_html=True)
else:
    st.warning(f"배경 이미지를 찾을 수 없습니다: {background_path}")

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
