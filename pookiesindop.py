"""부산대학교 철학과 이름 검색 페이지."""

import base64
import html
import random
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(page_title="철학과 칭구들", page_icon="☘️")

ROOT_DIR = Path(__file__).resolve().parent
IMAGE_DIR = ROOT_DIR / "images"
SHEET_ID = "1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

# 장식 GIF는 저장소의 gifs/ 또는 bggifs/ 폴더에 넣습니다.
GIF_DIRS = (ROOT_DIR / "gifs", ROOT_DIR / "bggifs", IMAGE_DIR)
MAX_GIFS = 28
MAX_GIF_BYTES = 1_500_000
MAX_TOTAL_GIF_BYTES = 8_000_000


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


def read_base64(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def build_gif_layer():
    """Build a stable, deliberately messy full-screen GIF collage."""
    paths = sorted(
        {path for folder in GIF_DIRS if folder.is_dir() for path in folder.glob("*.gif")},
        key=lambda path: str(path).lower(),
    )
    # Seeded shuffle keeps the layout playful but prevents it changing on each rerun.
    random.Random(20261005).shuffle(paths)

    items = []
    total_bytes = 0
    rng = random.Random(20051005)
    for path in paths:
        if len(items) >= MAX_GIFS:
            break
        size = path.stat().st_size
        if size > MAX_GIF_BYTES or total_bytes + size > MAX_TOTAL_GIF_BYTES:
            continue

        encoded = read_base64(path)
        left = rng.randint(0, 92)
        top = rng.randint(0, 91)
        width = rng.randint(54, 178)
        rotation = rng.randint(-24, 24)
        opacity = rng.uniform(0.76, 1.0)
        items.append(
            f'<img src="data:image/gif;base64,{encoded}" alt="" '
            f'style="left:{left}%;top:{top}%;width:{width}px;'
            f'transform:rotate({rotation}deg);opacity:{opacity:.2f}">'
        )
        total_bytes += size

    if not items:
        return ""
    return '<div id="gif-collage" aria-hidden="true">' + "".join(items) + "</div>"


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

# BMP 타일 배경. 파일은 bggifs/BCG_223.bmp에 둡니다.
background_path = ROOT_DIR / "bggifs" / "BCG_223.bmp"
background_rule = "background-color: #171124 !important;"
if background_path.is_file():
    background_b64 = read_base64(background_path)
    background_rule = (
        f'background-color: #171124 !important; '
        f'background-image: url("data:image/bmp;base64,{background_b64}") !important;'
    )

st.markdown(
    f"""
    <style>
    .stApp {{
        {background_rule}
        background-repeat: repeat !important;
        background-size: auto !important;
    }}
    [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        background: transparent !important;
    }}
    [data-testid="stMain"] {{ position: relative; z-index: 1; }}
    [data-testid="stHeader"], #MainMenu, footer {{ background: transparent !important; }}

    #gif-collage {{
        position: fixed; inset: 0; overflow: hidden; z-index: 1;
        pointer-events: none;
    }}
    #gif-collage img {{
        position: absolute; height: auto; max-height: 30vh;
        object-fit: contain; image-rendering: auto;
        filter: drop-shadow(2px 3px 0 rgba(20, 12, 39, .45));
    }}

    [class*="st-key-center-panel"] {{
        position: fixed !important; left: 50% !important; top: 50% !important;
        transform: translate(-50%, -50%) !important;
        z-index: 20 !important;
        width: min(560px, calc(100vw - 28px)) !important;
        max-height: 88vh; overflow-y: auto;
        padding: 24px 28px 26px !important;
        border: 2px ridge #f8dcff;
        border-radius: 8px;
        background: rgba(255, 248, 255, .88) !important;
        box-shadow: 7px 8px 0 rgba(29, 17, 49, .55);
        color: #21172b !important;
        backdrop-filter: blur(2px);
    }}
    .page-title {{
        margin: 0 0 16px; text-align: center;
        color: #471477; font-size: clamp(23px, 5vw, 32px);
        font-weight: 900; letter-spacing: .02em;
        text-shadow: 2px 2px #ffb6f2, -1px -1px #fff;
    }}
    [class*="st-key-center-panel"] [data-testid="stTextInput"] label {{
        color: #24162d !important; font-weight: 800;
    }}
    [class*="st-key-center-panel"] [data-testid="stTextInput"] input {{
        min-height: 48px; color: #21172b !important;
        -webkit-text-fill-color: #21172b !important;
        background: #fff !important; border: 2px inset #9c77ad !important;
        border-radius: 3px !important; font-size: 16px !important;
    }}
    .result, .no-result {{
        margin-top: 14px; padding: 12px 14px;
        border: 1px dotted #79568f; background: rgba(255,255,255,.82);
    }}
    .result p {{ color: #29202e; font-size: 16px; line-height: 1.7;
        margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }}
    .no-result {{ color: #402b50; text-align: center; }}
    [class*="st-key-center-panel"] [data-testid="stImage"] img {{
        object-fit: contain; border: 1px solid #c7afd2;
    }}

    @media (max-width: 640px) {{
        #gif-collage img:nth-of-type(n+15) {{ display: none; }}
        [class*="st-key-center-panel"] {{
            width: calc(100vw - 24px) !important;
            max-height: 84vh; padding: 18px 16px 20px !important;
        }}
    }}
    @media (prefers-color-scheme: dark) {{
        [class*="st-key-center-panel"] {{
            background: rgba(255, 248, 255, .91) !important;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# 이미지 레이어를 먼저 출력하고 검색 패널을 그 위에 고정합니다.
st.markdown(build_gif_layer(), unsafe_allow_html=True)

with st.container(key="center-panel"):
    st.markdown('<div class="page-title">철학과 칭구들</div>', unsafe_allow_html=True)

    # 사용자 동작으로 재생하는 BGM 스위치
    audio_path = ROOT_DIR / "bgm_trialforest.mp3"
    if audio_path.is_file():
        audio_base64 = read_base64(audio_path)
        custom_player_html = f"""
        <!DOCTYPE html><html><head><style>
        body {{ margin:0; background:transparent; font-family:sans-serif; color:#292d30; }}
        label {{ display:flex; align-items:center; justify-content:center; font-weight:700; }}
        input {{ width:18px; height:18px; margin-right:8px; }}
        </style></head><body>
        <audio id="bgm" loop>
          <source src="data:audio/mpeg;base64,{audio_base64}" type="audio/mpeg">
        </audio>
        <label><input type="checkbox" id="bgm-toggle">🎵 BGM을 들어보셔요 🎵</label>
        <script>
        const audio=document.getElementById('bgm');
        document.getElementById('bgm-toggle').addEventListener('change', function() {{
          if (this.checked) audio.play(); else audio.pause();
        }});
        </script></body></html>
        """
        components.html(custom_player_html, height=34)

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
            result_images = [image_source(item) for item in row["image"].split(",")]
            result_images = [item for item in result_images if item]
            for start in range(0, len(result_images), 2):
                pair = result_images[start:start + 2]
                if len(pair) == 1:
                    st.image(pair[0], use_container_width=True)
                else:
                    columns = st.columns(2, gap="small")
                    for column, source in zip(columns, pair):
                        with column:
                            st.image(source, use_container_width=True)
