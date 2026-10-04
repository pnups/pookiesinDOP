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
SHEET_URL = f"https://docs.google.com/spreadsheets/d/1pJjFiQIXqgd0Kldhuk1fN29Mhr9W_DN2GV22sk8d-JI/export?format=csv"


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
