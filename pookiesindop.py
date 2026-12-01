import base64
import html
import os
import random
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote, urlparse
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from google.auth.transport.requests import AuthorizedSession
from google.oauth2.service_account import Credentials

# ⭐ 카카오톡 공유 제목 / 웹 브라우저 탭 이름 변경 (무조건 최상단에 작성!)
st.set_page_config(
    page_title="철학과 칭구들",  # 카카오톡에 뜰 제목
    page_icon="☘️",           # 웹 탭에 뜰 아이콘
)

ROOT_DIR = Path(__file__).resolve().parent
IMAGE_DIR = ROOT_DIR / "images"

# GIF를 gifs/, bggifs/, 또는 images/ 폴더에 넣으면 콜라주에 포함됩니다.
GIF_DIRS = (ROOT_DIR / "gifs", ROOT_DIR / "bggifs", IMAGE_DIR)
MAX_GIFS = 32
MAX_GIF_BYTES = 1_500_000
MAX_TOTAL_GIF_BYTES = 8_000_000


@st.cache_data(ttl=10)
def load_data():
    spreadsheet_id = os.environ["GOOGLE_SHEET_ID"].strip()
    tab = os.environ["GOOGLE_SHEET_TAB"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", spreadsheet_id) or not tab.strip():
        raise ValueError("Invalid spreadsheet configuration")

    credentials = Credentials.from_service_account_file(
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"],
        scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"],
    )
    a1_range = "'" + tab.replace("'", "''") + "'"
    url = (
        f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
        f"/values/{quote(a1_range, safe='')}"
    )
    with AuthorizedSession(credentials) as session:
        response = session.get(
            url, params={"valueRenderOption": "FORMATTED_VALUE"}, timeout=15
        )
        response.raise_for_status()
        rows = response.json().get("values", [])

    if not rows:
        return pd.DataFrame()

    required_columns = ("name", "text", "image")
    header = rows[0]
    if not all(column in header for column in required_columns):
        return pd.DataFrame(columns=header)

    indices = [header.index(column) for column in required_columns]
    return pd.DataFrame(
        [
            [str(row[index]) if index < len(row) else "" for index in indices]
            for row in rows[1:]
        ],
        columns=required_columns,
    )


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

def get_base64_of_bin_file(bin_file):
    return base64.b64encode(Path(bin_file).read_bytes()).decode("ascii")

def build_gif_layer():
    """GIF를 전체 화면에 고정된 무작위 느낌의 콜라주로 배치합니다."""
    # 1. 누락되었던 앞부분 (GIF 파일 경로 수집 및 랜덤 시드 설정)
    gif_paths = sorted(
        {path for folder in GIF_DIRS if folder.is_dir() for path in folder.glob("*.gif")},
        key=lambda path: str(path).lower(),
    )
    # 실행할 때마다 위치가 바뀌지 않도록 랜덤 시드를 고정합니다.
    random.Random(20261005).shuffle(gif_paths)
    position_rng = random.Random(20051005)

    image_tags = []
    total_size = 0
    
    # 2. 둥둥 떠다니는 애니메이션이 적용된 GIF 배치 부분
    for gif_path in gif_paths:
        if len(image_tags) >= MAX_GIFS:
            break
        file_size = gif_path.stat().st_size
        if file_size > MAX_GIF_BYTES or total_size + file_size > MAX_TOTAL_GIF_BYTES:
            continue

        encoded = get_base64_of_bin_file(gif_path)
        width = position_rng.randint(45, 76)
        rotation = position_rng.randint(-24, 24)
        opacity = position_rng.uniform(0.76, 1.0)
        horizontal = position_rng.choice(("flex-start", "center", "flex-end"))
        vertical = position_rng.choice(("flex-start", "center", "flex-end"))
        
        # 애니메이션 속도와 시작 시간을 다르게(랜덤) 설정
        anim_dur = position_rng.uniform(3.0, 7.0)
        anim_del = position_rng.uniform(0.0, 5.0)

        image_tags.append(
            f'<div class="gif-slot" style="justify-content:{horizontal};align-items:{vertical};'
            f'animation: floatY2K {anim_dur:.2f}s infinite ease-in-out {anim_del:.2f}s;">'
            f'<img src="data:image/gif;base64,{encoded}" alt="" '
            f'style="width:{width}%;transform:rotate({rotation}deg);opacity:{opacity:.2f}">'
            '</div>'
        )
        total_size += file_size

    if not image_tags:
        return ""
    return '<div id="gif-collage" aria-hidden="true">' + "".join(image_tags) + "</div>"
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

# BMP 타일 배경
background_path = ROOT_DIR / "bggifs" / "BCG_223.bmp"
background_rule = "background-color: #171124 !important;"
if background_path.is_file():
    img_base64 = get_base64_of_bin_file(background_path)
    background_rule = (
        "background-color: #171124 !important; "
        f'background-image: url("data:image/bmp;base64,{img_base64}") !important;'
    )

st.markdown(
    f"""
    <style>
    /* 어비 푸딩체 불러오기 */
        @font-face {{
            font-family: 'UhBeePudding';
            src: url('https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_five@1.0/UhBeePudding.woff') format('woff');
            font-weight: normal;
            font-style: normal;
        }}

        /* 앱 전체 폰트 적용 */
        html, body, [class*="css"], [class*="st-"], p, div, label, input {{
            font-family: 'UhBeePudding', '휴먼매직체', 'HY엽서L', 'Comic Sans MS', sans-serif !important;
        }}
    /* ⭐ 추가된 부분: 둥둥 떠다니는 애니메이션 움직임 정의 */
    @keyframes floatY2K {{
        0% {{ transform: translate(0px, 0px); }}
        33% {{ transform: translate(12px, -15px); }}
        66% {{ transform: translate(-10px, 12px); }}
        100% {{ transform: translate(0px, 0px); }}
    }}

    .stApp {{
        {background_rule}
        background-repeat: repeat !important;
        background-size: auto !important;
    }}
    [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        background: transparent !important;
    }}
    [data-testid="stMain"] {{ position: relative; z-index: 1; }}

    #gif-collage {{
        position: fixed; 
        /* ⭐ 수정된 부분: inset: 0; 대신 top에 60px을 주어 상단 배너를 피함 */
        top: 60px; left: 0; right: 0; bottom: 0; 
        overflow: hidden; z-index: 1;
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(clamp(104px, 13vw, 190px), 1fr));
        grid-auto-rows: 18vh;
        align-content: space-evenly;
        pointer-events: none;
    }}
    [class*="st-key-center-panel"] {{
        position: fixed !important; left: 50% !important; top: 82px !important;
        transform: translateX(-50%) !important;
        z-index: 20 !important;
        width: min(560px, calc(100vw - 28px)) !important;
        max-height: calc(100vh - 102px); overflow-y: auto;
        padding: 24px 28px 26px !important;
        border: 2px ridge #f8dcff; border-radius: 8px;
        background: rgba(255, 248, 255, .62) !important;
        box-shadow: 7px 8px 0 rgba(29, 17, 49, .55);
        color: #21172b !important;
        backdrop-filter: blur(2px);
    }}
    .page-title {{
        margin: 0 0 16px; text-align: center;
        color: #471477; font-size: clamp(23px, 5vw, 32px);
        font-weight: 900; letter-spacing: .02em;
        text-shadow: 2px 2px #ffb6f2, -1px -1px #fff;
        cursor: grab; user-select: none; touch-action: none;
    }}
    .page-title:active {{ cursor: grabbing; }}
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
        border: none; background: transparent;
    }}
    .result p {{ color: #29202e; font-size: 16px; line-height: 1.7;
        margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }}
    .no-result {{ color: #402b50; text-align: center; }}
    [class*="st-key-center-panel"] [data-testid="stImage"] img {{
        object-fit: contain; border: 1px solid #c7afd2;
    }}

    @media (max-width: 640px) {{
        #gif-collage .gif-slot:nth-child(n+16) {{ display: none; }}
        [class*="st-key-center-panel"] {{
            top: 66px !important;
            width: calc(100vw - 24px) !important;
            max-height: calc(100vh - 82px); padding: 18px 16px 20px !important;
        }}
    }}
    @media (prefers-color-scheme: dark) {{
        [class*="st-key-center-panel"] {{
            background: rgba(255, 248, 255, .68) !important;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# GIF 장식은 뒤에, 가운데 검색 패널은 앞에 표시합니다.
st.markdown(build_gif_layer(), unsafe_allow_html=True)

with st.container(key="center-panel"):
    # 1. 페이지 제목
    st.markdown('<div class="page-title">철학과 칭구들</div>', unsafe_allow_html=True)

    # 2. 브라우저에서 작동하는 BGM 스위치
    audio_path = ROOT_DIR / "bgm_trialforest.mp3"
    if audio_path.is_file():
        audio_base64 = get_base64_of_bin_file(audio_path)

        custom_player_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ margin: 0; padding: 0; background: transparent; font-family: sans-serif; }}
                .toggle-container {{
                    display: flex; align-items: center; justify-content: center;
                    font-size: 16px; font-weight: 600; color: #292d30; cursor: pointer;
                }}
                input[type="checkbox"] {{ width: 18px; height: 18px; margin-right: 8px; cursor: pointer; }}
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
                    if (this.checked) audio.play();
                    else audio.pause();
                }});
            </script>
        </body>
        </html>
        """
        components.html(custom_player_html, height=45)

    # 3. 이름 검색 및 결과
    input_name = st.text_input("당신의 아름다운 이름은!?", placeholder="이름을 입력하세요").strip()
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

# Streamlit 1.52+ can run this trusted inline script in the app DOM.
# Drag the title to move the panel; its position survives app reruns in this browser.
drag_script = """
<script>
(() => {
  const key = "pnu-philosophy-search-panel-position-v2";
  const selector = '[class*="st-key-center-panel"]';
  const attachDrag = () => {
    const panel = document.querySelector(selector);
    const handle = panel && panel.querySelector('.page-title');
    if (!panel || !handle || panel.dataset.dragReady === '1') return;
    panel.dataset.dragReady = '1';

    try {
      const saved = JSON.parse(localStorage.getItem(key) || 'null');
      if (saved && Number.isFinite(saved.left) && Number.isFinite(saved.top)) {
        panel.style.left = saved.left + 'px';
        panel.style.top = saved.top + 'px';
        panel.style.transform = 'none';
      }
    } catch (_) {}

    let drag = null;
    handle.addEventListener('pointerdown', (event) => {
      if (event.button !== 0) return;
      const rect = panel.getBoundingClientRect();
      drag = { x: event.clientX, y: event.clientY, left: rect.left, top: rect.top };
      panel.style.left = rect.left + 'px';
      panel.style.top = rect.top + 'px';
      panel.style.transform = 'none';
      handle.setPointerCapture(event.pointerId);
      event.preventDefault();
    });
    handle.addEventListener('pointermove', (event) => {
      if (!drag) return;
      const maxLeft = Math.max(0, window.innerWidth - panel.offsetWidth);
      const maxTop = Math.max(0, window.innerHeight - 64);
      const left = Math.min(maxLeft, Math.max(0, drag.left + event.clientX - drag.x));
      const top = Math.min(maxTop, Math.max(0, drag.top + event.clientY - drag.y));
      panel.style.left = left + 'px';
      panel.style.top = top + 'px';
    });
    const finishDrag = () => {
      if (!drag) return;
      drag = null;
      const rect = panel.getBoundingClientRect();
      try { localStorage.setItem(key, JSON.stringify({ left: rect.left, top: rect.top })); }
      catch (_) {}
    };
    handle.addEventListener('pointerup', finishDrag);
    handle.addEventListener('pointercancel', finishDrag);
  };
  attachDrag();
  new MutationObserver(attachDrag).observe(document.body, { childList: true, subtree: true });
})();
</script>
"""

try:
    st.html(drag_script, unsafe_allow_javascript=True)
except (AttributeError, TypeError):
    # Older Streamlit versions keep the panel fixed at the top but do not support dragging.
    pass
