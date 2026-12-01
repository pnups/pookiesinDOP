# ☘️ 철학과 칭구들

> 당신의 아름다운 이름은!?

부산대학교 철학과 친구들을 이름으로 찾아보는 비공식 웹사이트입니다. 이름을 입력하면 그 사람의 소개 글과 사진이 나와요. 움직이는 GIF와 반복 무늬 배경, 켜고 끌 수 있는 배경음악으로 2000년대 개인 홈페이지의 분위기를 담았습니다.

**[사이트 열기](https://pookiesindop.onrender.com/)** · [카카오톡 공유용 링크](https://pnups.github.io/pookiesinDOP/share/)

## 사이트에서 할 수 있는 것

- **이름 검색:** 이름을 입력하고 Enter를 누르면 소개 글과 사진을 볼 수 있어요. 등록되지 않은 이름에는 `아직 없음 ㅠㅠ`가 표시됩니다.
- **배경음악 켜기:** 검색창 위의 `🎵 bgm을 들어보셔요🎵`를 누르면 음악이 재생됩니다.
- **모바일에서 보기:** 좁은 화면에서는 배경 GIF 수를 줄이고 검색창을 화면 너비에 맞춥니다.

## 어떻게 만들었나요?

검색 화면과 결과는 **Python · Streamlit**으로 만들었습니다. **pandas**로 Google Sheets의 CSV를 읽고, 이름 앞뒤 공백과 유니코드 표기를 정리한 뒤 일치하는 항목을 찾습니다. 웹앱은 **Render**에서 실행되고, 카카오톡에 붙여 넣을 미리보기 페이지는 **GitHub Pages**에서 따로 제공됩니다.

| 경로 | 역할 |
| --- | --- |
| [`pookiesindop.py`](pookiesindop.py) | 이름 검색, 결과 표시, 배경 GIF와 BGM |
| [`bggifs/`](bggifs/) | 움직이는 배경 GIF와 반복 무늬 BMP |
| [`images/`](images/) | 검색 결과에 쓰는 로컬 이미지와 공유 미리보기 이미지 |
| [`share/index.html`](share/index.html) | 링크 미리보기와 사이트로 이동하는 버튼 |
| [`requirements.txt`](requirements.txt) | 실행에 필요한 Python 패키지 |

## 로컬에서 실행하기

```bash
git clone https://github.com/pnups/pookiesinDOP.git
cd pookiesinDOP
python -m pip install -r requirements.txt
python -m streamlit run pookiesindop.py
```

자체 데이터를 쓰려면 `pookiesindop.py`의 `SHEET_ID`를 바꾸고, 서버가 CSV를 읽을 수 있는 시트에 아래 열을 만드세요.

| 열 | 입력 내용 |
| --- | --- |
| `name` | 검색할 이름 |
| `text` | 결과에 표시할 소개 글 |
| `image` | `images/` 안의 파일명 또는 `https://` 이미지 주소. 여러 장이면 쉼표로 구분 |
