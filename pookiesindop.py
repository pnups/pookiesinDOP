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
