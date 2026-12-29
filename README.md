# millionaireuncle.github.io

앱들의 개인정보 처리방침, 계정 삭제 안내, `app-ads.txt`를 두는 GitHub Pages 사이트. 주소는 `https://millionaireuncle.github.io/`.

## 구조

```
index.html                     앱 목록 (스토어의 개발자 웹사이트)
app-ads.txt                    AdMob 판매자 확인. 모든 앱 공용 (AdMob 계정 하나)
sitemap.xml                    검색엔진용 주소 목록 (Search Console에 제출). 페이지를 추가하거나 고치면 여기도 고친다
assets/site.css                공용 스타일 (라이트·다크)
<앱>/privacy/index.html        ko/로 넘기는 페이지 (예전 주소가 스토어와 앱에 들어가 있다)
<앱>/privacy/ko/index.html     개인정보 처리방침 (한국어)
<앱>/privacy/en/index.html     Privacy Policy (English)
<앱>/privacy/ja/index.html     プライバシーポリシー (日本語)
<앱>/delete-account/...        계정 삭제 안내 (Google Play가 요구, 계정이 있는 앱만). 언어별 폴더는 privacy와 같다
<앱>/licenses/...              오픈소스 라이선스. 언어별 폴더는 privacy와 같다. 언어마다 같은 목록은 _includes/에 두고 include로 넣는다
<앱>/terms/...                 이용약관 (점점처럼 약관이 있는 앱만). 언어별 폴더는 privacy와 같다
<앱>/support/...               고객 지원: 문의 방법과 자주 묻는 질문 (App Store의 지원 URL, 점점만). 언어별 폴더는 privacy와 같다
_includes/<앱>-licenses.html    라이선스 목록 (앱 저장소의 스크립트가 만든다. 두 앱 모두 pnpm licenses:page)
dotbydot/<문서>/index.html      점점의 문서(privacy · terms · licenses · delete-account · support) 입구. 스토어에 적는 언어 없는 주소라, 브라우저 언어로 ko/ en/ ja/ zh-Hant/ 중 하나로 보낸다 (그 밖은 en)
dotbydot/version.json          점점의 OS별 최신 버전 {"ios","android"}. 앱 설정의 '버전 정보' 줄이 읽어 '1.0.0 · 최신 버전' · '1.0.0 · 업데이트 가능'을 보인다. 새 버전 출시가 승인되면 고친다
stayvoca/index.html            소개 페이지 입구. 브라우저 언어로 ko/ en/ ja/ zh-Hant/ 중 하나로 보낸다 (그 밖은 en)
stayvoca/<언어>/index.html     Stay Voca 소개 페이지. 스크롤하면 장면이 바뀐다. 언어마다 구성이 같다
stayvoca/landing.css, .js      소개 페이지 스타일과 스크롤 장면
stayvoca/img/                  소개 페이지 그림 (콩이, 아이콘, 언어별 Google Play 배지·공유 이미지)
stayvoca/fonts/                앱 글꼴에서 페이지에 나오는 글자만 뽑은 woff2. 문구를 고치면 python3 stayvoca/_fonts.py
dotbydot/index.html            점점 소개 페이지 입구. stayvoca/index.html과 같다
dotbydot/<언어>/index.html     점점 소개 페이지. dotbydot/_landing.py가 만드니 직접 고치지 않는다
dotbydot/_landing.py           소개 페이지의 문구 · 장면 · 바닥글(사업자 정보는 약관에서 읽는다)과 글꼴을 만든다. 고친 뒤 python3 dotbydot/_landing.py (fonttools · brotli 필요)
dotbydot/landing.css, .js      점점 소개 페이지 스타일과 스크롤 장면
dotbydot/img/, fonts/          점점 소개 페이지 그림(로고, 도토, 테마, 언어별 위젯 · 공유 이미지)과 글자만 뽑은 글꼴
```

앱 폴더 이름은 짧은 영문 소문자로 한다(`stayvoca`). 주소가 스토어 등록 정보와 앱 설정 화면에 들어가므로 정한 뒤에는 바꾸지 않는다.

## 새 앱 추가

1. `stayvoca/`를 복사해 새 앱 폴더를 만들고 내용(수집 항목, 처리 위탁, 시행일)을 고친다.
2. `index.html` 앱 목록에 앱 이름(소개 페이지 링크)과 한 줄 설명을 추가한다. 처리방침 같은 링크는 소개 페이지 바닥글에 둔다.
3. 다른 광고 네트워크나 AdMob 계정을 쓰면 `app-ads.txt`에 줄을 더한다.

`main`에 push하면 1분쯤 뒤 반영된다. Jekyll로 빌드하지만, 맨 위에 front matter(`---`)가 없는 파일은 그대로 내보낸다. include를 쓰는 페이지만 front matter에 `layout: null`을 둔다.
