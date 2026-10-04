"""부산대학교 철학과의 작은 이름 아카이브.

기존 Google Sheet의 name / text / image 열을 그대로 사용합니다.
선택 사항: images/chiikawa.png (배경), images/mascot.gif (움직이는 스티커).
image 열에는 images/ 안의 파일명 또는 https:// 주소를 쉼표로 구분해 적습니다.
"""

import base64
import html
import mimetypes
import os
import secrets
import unicodedata
from pathlib import Path
from textwrap import dedent
from urllib.parse import urlparse

import pandas as pd
import streamlit as st


st.set_page_config(page_title="너는 누구인가? | PNU 철학과", page_icon="✳", layout="centered")

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
SHEET_ID = "1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"


@st.cache_data(ttl=10)
def load_data():
    # 시트의 빈 셀은 빈 문자열로 받습니다. 기존 열 이름은 변경하지 않습니다.
    return pd.read_csv(SHEET_URL, dtype=str, keep_default_na=False)


def normalized_name(value):
    return " ".join(unicodedata.normalize("NFC", str(value)).strip().split())


def as_data_uri(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def valid_image_source(value):
    """시트의 URL 또는 images 폴더 안 파일만 이미지로 표시합니다."""
    value = value.strip()
    if not value:
        return None
    parsed = urlparse(value)
    if parsed.scheme in ("https", "http") and parsed.netloc:
        return value
    if parsed.scheme or value.startswith("//"):
        return None
    path = (IMAGE_DIR / value).resolve()
    if path.is_file() and path.is_relative_to(IMAGE_DIR.resolve()):
        return str(path)
    return None


def pick_random_name(names):
    st.session_state["search_name"] = secrets.choice(names)


try:
    df = load_data()
except Exception:
    st.error("학적부를 펼치지 못했어요. 구글 시트 공개 설정과 인터넷 연결을 확인해주세요.")
    st.stop()

if not {"name", "text", "image"}.issubset(df.columns):
    st.error("구글 시트 첫 줄에 name, text, image 열이 있어야 해요.")
    st.stop()

df = df.copy()
df["lookup_name"] = df["name"].map(normalized_name)
df = df[df["lookup_name"] != ""]
names = df["name"].tolist()

wallpaper = IMAGE_DIR / "chiikawa.png"
wallpaper_css = ""
if wallpaper.is_file():
    wallpaper_css = (
        "background-image: linear-gradient(rgba(247, 246, 240, .94), "
        f"rgba(247, 246, 240, .94)), url('{as_data_uri(wallpaper)}');"
        "background-size: cover; background-position: center; background-attachment: fixed;"
    )

st.markdown(
    dedent("""
    <style>
    :root { color-scheme: light; }
    html, body, [data-testid="stAppViewContainer"], .stApp {
        color: #182a32 !important;
        background-color: #f7f6f0 !important;
    }
    [data-testid="stAppViewContainer"] { __WALLPAPER__ }
    #MainMenu, footer, header, [data-testid="stHeader"] { display: none !important; }
    .block-container {
        max-width: 760px !important;
        padding: clamp(24px, 5vw, 54px) clamp(18px, 5vw, 42px) 72px !important;
        margin: 24px auto 34px;
        border: 1px solid #d8ded9;
        border-radius: 24px;
        background: rgba(255, 254, 250, .98);
        box-shadow: 0 18px 65px rgba(21, 44, 55, .09);
    }
    .masthead { display: flex; justify-content: space-between; align-items: center;
        gap: 12px; border-bottom: 1px solid #d8ded9; padding-bottom: 15px; }
    .brand { font-size: 12px; font-weight: 800; letter-spacing: .12em; color: #184f63; }
    .edition { font-size: 11px; font-weight: 700; letter-spacing: .06em; color: #61737a; }
    .hero { padding: 48px 0 20px; position: relative; }
    .eyebrow { color: #bd553c; font-size: 12px; letter-spacing: .2em; font-weight: 800; }
    .hero h1 { color: #172e38 !important; font-family: Georgia, 'Apple SD Gothic Neo', serif;
        font-size: clamp(40px, 9vw, 76px); line-height: 1.12; letter-spacing: -.055em;
        margin: 12px 0 15px; word-break: keep-all; }
    .hero p { color: #566b73; font-size: 15px; line-height: 1.8; margin: 0; word-break: keep-all; }
    .hero .asterisk { color: #ea8f57; font-size: .76em; vertical-align: 8%; }
    .small-label { margin: 23px 0 9px; color: #184f63; font-size: 12px;
        font-weight: 800; letter-spacing: .08em; }
    [data-testid="stTextInput"] input {
        color: #172e38 !important; background: #ffffff !important;
        border: 1.5px solid #9aadaf !important; border-radius: 13px !important;
        min-height: 54px !important; font-size: 16px !important; padding: 0 16px !important;
        -webkit-text-fill-color: #172e38 !important;
    }
    [data-testid="stTextInput"] input::placeholder { color: #697d82 !important;
        -webkit-text-fill-color: #697d82 !important; opacity: 1; }
    [data-testid="stTextInput"] input:focus { border-color: #146681 !important;
        box-shadow: 0 0 0 3px rgba(20, 102, 129, .16) !important; }
    [data-testid="stButton"] button {
        min-height: 46px; width: 100%; color: #fffaf2 !important;
        background: #184f63 !important; border: 1px solid #184f63 !important;
        border-radius: 13px !important; font-weight: 700 !important; font-size: 15px !important;
    }
    [data-testid="stButton"] button:hover { background: #103a4a !important; border-color: #103a4a !important; }
    [data-testid="stButton"] button:focus-visible { outline: 3px solid #ec9e6b !important; outline-offset: 2px; }
    .microcopy { color: #61737a; font-size: 12px; line-height: 1.6; margin: 8px 0 28px; }
    .result { position: relative; border: 1px solid #d4dfe0; border-radius: 20px;
        padding: clamp(22px, 5vw, 34px); background: #eaf2f0;
        box-shadow: 5px 5px 0 #d9e5e2; margin: 12px 6px 22px 0; }
    .result::after { content: '✳'; position: absolute; top: 18px; right: 23px;
        color: #bd553c; font-size: 31px; }
    .result-label { color: #246579; font-size: 11px; letter-spacing: .15em; font-weight: 800; }
    .result h2 { color: #172e38 !important; margin: 13px 0 18px; font-size: clamp(28px, 6vw, 42px);
        line-height: 1.25; font-weight: 800; }
    .result p { color: #213a43; font-size: clamp(16px, 3.7vw, 20px);
        line-height: 1.8; margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
    .result-note { color: #597077; font-size: 12px; margin-top: 23px;
        border-top: 1px solid #cbdcda; padding-top: 12px; }
    .empty { border: 1px dashed #91abae; border-radius: 20px; padding: 25px;
        color: #234653; background: #f0f5f3; line-height: 1.8; margin: 10px 0 22px; }
    .empty strong { color: #172e38; }
    .gallery-label { margin: 10px 0 12px; color: #184f63;
        font-size: 12px; font-weight: 800; letter-spacing: .1em; }
    [data-testid="stImage"] { margin: 0 auto 14px; max-width: 500px; }
    [data-testid="stImage"] img { display: block; width: 100%; aspect-ratio: 1 / 1;
        object-fit: contain; border-radius: 16px; border: 1px solid #e2e6df;
        background: #f4f3ec; }
         .sticker { display: flex; align-items: center; justify-content: center;
        width: 76px; height: 76px; border-radius: 21px; background: #ffe5cf;
        transform: rotate(8deg); box-shadow: 4px 4px 0 #ebc2a9;
        overflow: hidden; font: 56px/1 Georgia, serif; color: #9a4534;
        animation: float-sticker 3.6s ease-in-out infinite; }
    .sticker img { width: 100%; height: 100%; object-fit: contain; }
    @keyframes float-sticker { 50% { transform: translateY(-5px) rotate(-5deg); } }
    .footerline { border-top: 1px solid #d8ded9; padding-top: 17px;
        margin-top: 33px; display: flex; justify-content: space-between;
        gap: 12px; flex-wrap: wrap; font-size: 11px; color: #64747a; }
    @media (max-width: 640px) {
        [data-testid="stAppViewContainer"] { background: #f7f6f0 !important; }
        .block-container { margin: 0 !important; padding: 20px 19px 38px !important;
            width: 100%; min-height: 100dvh; border: 0; border-radius: 0; box-shadow: none; }
        .hero { padding: 43px 0 13px; }
        .sticker { width: 58px; height: 58px; font-size: 43px; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important; width: 100% !important; min-width: 0 !important;
        }
    }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after {
        animation-duration: .01ms !important; transition-duration: .01ms !important; } }
    </style>
    """).replace("__WALLPAPER__", wallpaper_css),
    unsafe_allow_html=True,
)

mascot = IMAGE_DIR / "mascot.gif"
sticker = (
    f'<img src="{as_data_uri(mascot)}" alt="움직이는 철학과 스티커">'
    if mascot.is_file() else "?"
)
st.markdown(
    dedent(f"""
    <div class="masthead"><span class="brand">PNU · PHILOSOPHY</span>
    <span class="edition">비공식 철학과 인물 아카이브</span></div>
    <div class="hero"><span class="eyebrow">WHO ARE YOU, REALLY?</span>
    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px">
    <h1>너는 누구인가<span class="asterisk">✳</span></h1>
    <div class="sticker">{sticker}</div></div>
    <p>소크라테스도 답을 못 했을 질문.<br>이름을 적으면 철학과가 대신 답해드립니다.</p></div>
    <div class="small-label">01 / 이름을 입력하세요</div>
    """),
    unsafe_allow_html=True,
)

input_name = st.text_input(
    "이름", placeholder="예: 제효령", label_visibility="collapsed", key="search_name"
)
st.button(
    "🎲 오늘의 존재자 뽑기", on_click=pick_random_name,
    args=(names,), disabled=not names, use_container_width=True,
)
st.markdown(
    '<div class="microcopy">동명이인이 있다면 먼저 등록된 문장이 나타나요. '
    '이름은 정확히 입력하되 앞뒤 공백은 괜찮습니다.</div>',
    unsafe_allow_html=True,
)

query = normalized_name(input_name)
if query:
    match = df[df["lookup_name"] == query]
    if match.empty:
        st.markdown(
            '<div class="empty"><strong>검색 결과 0건.</strong><br>'
            '하지만 데이터베이스에 없다고 해서 존재하지 않는 건 아니죠. '
            '이름의 철자와 띄어쓰기를 다시 확인해보세요. 🧐</div>',
            unsafe_allow_html=True,
        )
    else:
        row = match.iloc[0]
        name = html.escape(row["name"].strip())
        description = html.escape(row["text"].strip() or "아직 기록되지 않은 사유입니다.")
        st.markdown(
            f'<div class="result"><div class="result-label">EXISTENCE CONFIRMED · 존재 확인 완료</div>'
            f'<h2>{name}</h2><p>{description}</p>'
            '<div class="result-note">※ 본 내용은 학문적 판정이 아닌 철학과의 애정 어린 기록입니다.</div></div>',
            unsafe_allow_html=True,
        )
        images = [valid_image_source(part) for part in row["image"].split(",")]
        images = [source for source in images if source]
        if images:
            st.markdown('<div class="gallery-label">02 / 발견된 장면</div>', unsafe_allow_html=True)
            # 한 장은 중앙, 여러 장은 두 칸씩. 모바일에서는 CSS로 한 칸씩 쌓입니다.
            if len(images) == 1:
                st.image(images[0], use_container_width=True)
            else:
                for start in range(0, len(images), 2):
                    pair = images[start:start + 2]
                    if len(pair) == 1:
                        st.image(pair[0], use_container_width=True)
                    else:
                        cols = st.columns(2, gap="small")
                        for col, source in zip(cols, pair):
                            with col:
                                st.image(source, use_container_width=True)
        else:
            st.markdown(
                '<div class="microcopy">📷 사진은 아직 없어요. 이 사람의 본질은 문장으로만 남아 있습니다.</div>',
                unsafe_allow_html=True,
            )
else:
    st.markdown(
        '<div class="empty">✳ <strong>철학은 질문에서 시작합니다.</strong><br>'
        '이름 하나를 적어보세요. 오늘의 작은 답을 건네드릴게요.</div>',
        unsafe_allow_html=True,
    )

st.markdown(
    f'<div class="footerline"><span>부산대학교 철학과 · unofficial archive</span>'
    f'<span>{len(df)}명의 존재자 기록 중 · 확실성은 보장하지 않음</span></div>',
    unsafe_allow_html=True,
)
