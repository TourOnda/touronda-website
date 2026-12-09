# Tour Onda 홈페이지 (touronda.com)

영어/스페인어 정적 홈페이지입니다. 서버 프로그램이나 데이터베이스 없이 **HTML·CSS·JavaScript 파일만으로** 동작합니다.
문의는 기존과 같은 Formspree(`https://formspree.io/f/mvznyppp`)로 전송됩니다.

---

> 대표님용 사진 추가 안내: `program-photos/README.md` · 작업 문서(`docs/`)는 개발자가 따로 보관합니다 (공개 저장소에 올리지 않음)

## 1. 폴더 구조

```
touronda-site/
├─ site/                 ← 실제로 배포되는 홈페이지 (Cloudflare Pages 출력 폴더)
│  ├─ index.html         영어 메인        /es/index.html  스페인어 메인
│  ├─ about/ private-tour/ b2b/ programs/ work-with-us/ terms/ privacy/ payment-cancellation/
│  ├─ es/…               스페인어 페이지 (스페인어 주소: /es/tour-privado/…, /es/b2b/viajes-educativos/ 등)
│  ├─ company-profile.html 등 5개   기존 브로슈어 웹페이지 (기존 주소 그대로 유지)
│  ├─ assets/css/site.css   디자인 전체 (색상은 파일 맨 위 :root 에서 변경)
│  ├─ assets/js/site.js     메뉴, 문의 폼 동작
│  ├─ assets/img/        로고, 사진(WebP), 공유 이미지(og-en.jpg, og-es.jpg)
│  ├─ assets/fonts/      글꼴 (Playfair Display, Inter — 무료 OFL 라이선스, 자체 호스팅)
│  ├─ sitemap.xml robots.txt llms.txt site.webmanifest _headers _redirects 404.html
├─ tools/
│  ├─ content.py         ★ 모든 페이지 문구 (영어/스페인어)
│  ├─ site_config.py     ★ 이메일, 전화, 회사정보(푸터), 페이지 주소, Formspree 주소, GA4 ID
│  ├─ build.py           content.py + site_config.py → site/ 의 HTML 생성
│  ├─ legacy_docs.py     legacy-src/ 브로슈어 → site/ 로 복사 (지금은 꺼져 있음: BROCHURES = False)
│  ├─ make_pdfs.js       브로슈어 웹페이지 → PDF 생성
│  ├─ prepare_assets.py  로고·사진 변환 (assets-src → site/assets/img)
│  ├─ serve.py           내 컴퓨터에서 미리보기
│  └─ qa.js / form_test.js / screenshots.js   자동 검수
├─ legacy-src/           브로슈어 5종 원본 HTML
├─ assets-src/           원본 자산: CI 로고(.ai, PNG), 원본 사진
└─ program-photos/       대표님이 Programs 사진을 직접 올리는 폴더
```

## 2. 내 컴퓨터에서 미리보기

Python 3만 있으면 됩니다.

```bash
python3 tools/serve.py
```

브라우저에서 http://localhost:8000 을 엽니다. (`/es/` 는 스페인어)

## 3. 내용 수정하는 방법

### 문구의 출처
대표님 지시("내용은 그대로, 구성과 기능만 개선")에 따라 영어 문구는 **현재 홈페이지와 브로슈어 5종의 원문**을 그대로 사용합니다.
`tools/content.py` 에서 `# NEW` 표시가 붙은 줄만 원문이 없어 새로 작성한 부분입니다. 스페인어는 원문 번역입니다.

### 방법 A — 문구·연락처 수정 (권장)
1. 문구는 `tools/content.py`, 이메일·전화·회사정보는 `tools/site_config.py` 를 엽니다.
2. 원하는 영어/스페인어 문장을 고칩니다. (따옴표 `"` 안의 글자만 수정)
3. 아래 명령으로 페이지를 다시 만듭니다.

```bash
python3 tools/build.py
```

4. 미리보기로 확인한 뒤 GitHub에 올리면(아래 5번) 자동으로 배포됩니다.

예) 푸터 회사정보 입력 — `tools/site_config.py` 의 `COMPANY` 에서 `"TODO"` 를 실제 값으로 바꾸고 `build.py` 실행.

### 방법 B — HTML 직접 수정
`site/` 안의 HTML 을 직접 고쳐도 됩니다. 단, 이후 `build.py` 를 실행하면 직접 고친 내용이 덮어써지므로
**한 가지 방법만** 계속 사용하세요. (Claude 등 AI 도구에 “tools/content.py 에서 ○○ 문구를 바꾸고 build.py 실행해줘”라고 요청하면 편합니다.)

### 약관 페이지 수정
약관 본문은 `tools/policies/` 의 텍스트 파일입니다 (`privacy.*.md`, `terms.*.md`, `payment.*.md`).
파일 첫 줄의 `# 제목` 은 페이지의 큰 제목이 됩니다 (예: Terms & Conditions 페이지 → "General Service Policy").
`## 제목`, `### 소제목`, `- 목록`, `1. 번호 목록`, `| 표 |`, `**굵게**`, `[링크](https://...)` 형식을 쓸 수 있습니다.
`[To be confirmed]` 같은 빈칸이 하나라도 남아 있으면 그 페이지는 자동으로 검색 노출에서 제외(noindex)되고, 빈칸이 모두 채워지면 자동으로 노출됩니다.
스페인어 파일(`.es.md`)은 참고용 번역이며, 영어 원문을 고치면 스페인어 파일도 같이 고쳐야 합니다.

### 사진 바꾸기
1. 새 사진을 `assets-src/photos/` 에 넣고 `tools/prepare_assets.py` 의 `PHOTOS` 목록에서 파일명을 바꿉니다.
2. `python3 tools/prepare_assets.py` → `python3 tools/build.py`
   (`assets-src/photos-ai/` 는 작은 원본을 AI로 2~4배 키운 사진입니다. 더 좋은 원본이 오면 `PHOTOS` 에서 원본 경로로 바꾸세요.)
   (가로 2000px 이상 원본을 권장합니다. 자동으로 800·1200·1600·2400px WebP 로 변환되고, 화면에 맞는 크기를 브라우저가 고릅니다.)

### 브로슈어(PDF) — 현재 사용 안 함
대표님 요청(2026-12-01)으로 브로슈어 5종(HTML·PDF)과 Resources 페이지를 사이트에서 뺐습니다.
`tools/site_config.py` 의 `BROCHURES = False` 로 꺼져 있고, 옛 주소는 `site/_redirects` 에서 관련 페이지로 301 이동합니다.
다시 쓰려면 `BROCHURES = True` 로 바꾸고, git 기록에서 PDF를 되살린 뒤(`git checkout a503ef5 -- site/files`) 아래 순서대로 만듭니다.

예전 `site/files/` 의 PDF 5종은 **대표님이 만든 최종본 PDF**(Drive "투어온다 HTML 흔적들")입니다.
브로슈어 내용을 바꿔 PDF 를 새로 만들어야 할 때만 아래 순서를 사용합니다.

1. `legacy-src/*.html` 수정 → `python3 tools/legacy_docs.py`
2. PDF 다시 만들기 (Node.js 필요, 최초 1회 `npm install` 후 `npx playwright install chromium`):
```bash
python3 tools/serve.py
```
다른 터미널에서:
```bash
node tools/make_pdfs.js
```

## 4. 문의 폼 (Formspree)

- 주소: `tools/site_config.py` 의 `FORMSPREE_ENDPOINT` (기존과 동일한 `mvznyppp`)
- 입력 항목 이름은 기존 사이트와 동일하게 유지했습니다. 추가된 숨김 항목:
  `language`(EN/ES), `page_url`(문의한 페이지), 메일 제목에 문의 유형과 언어 표시
  예) `New Tour Onda Website Inquiry — Group Tour Quotation [ES]`
- URL 로 문의 유형 자동 선택: `/?inquiry=fit#contact` (`fit`, `group`, `b2b`, `program`, `other`)
  프로그램 이름 자동 입력: `/?inquiry=program&program=K-pop#contact`
  (Programs 페이지의 "Ask about this program" 버튼이 이 주소를 자동으로 만듭니다. `&` 같은 특수문자도 인코딩됨)

### Programs 페이지 사진 바꾸기
- 프로그램별 사진 목록: `tools/content.py` → `PROGRAMS["gallery"]` (예: `"busan": ["busan-blueline-park", "busan-yonggungsa", ...]`)
- 목록에 이름을 넣거나 빼면 슬라이드가 자동으로 바뀝니다. 1장이면 화살표·점이 자동으로 숨겨집니다.
- 새 사진은 먼저 `tools/prepare_assets.py` 의 `PHOTOS` 에 추가하고 `python3 tools/prepare_assets.py` 실행 → 
  `PROGRAMS["photo_alt"]` 에 영어/스페인어 설명(alt) 추가 → `python3 tools/build.py`
- 짧은 설명: `PROGRAMS["en"]["short"]`, `PROGRAMS["es"]["short"]` / 해시태그: `PROGRAMS["tags"]`
- 승인 필요 문구를 붙일 프로그램: `PROGRAMS["approval"]`
- 스팸 방지: `_gotcha` 숨김 칸 유지
- **공개 전 필수:** 실제 테스트 문의를 영어/스페인어 각 1건 보내고 founder@touronda.com 수신 확인
  (Formspree 대시보드 → 해당 폼 → Submissions 에서도 확인 가능)

## 5. 배포 (Cloudflare Pages)

현재 touronda.com 은 Cloudflare 를 거쳐 서비스되지만, 초대받은 계정(Founder@touronda.com's Account)에는 기존 Pages 프로젝트가 없었습니다. 실제 업로드 위치는 대표님 확인 필요.

**미리보기 프로젝트 (2026-11-24 생성)**
- Cloudflare 계정: Founder@touronda.com's Account → Workers & Pages → **`touronda`**
- 주소: https://touronda.pages.dev (검색 노출 차단: `_headers` 의 `*.pages.dev` 규칙)
- 지금 올리는 방법 (직접 업로드): `site` 폴더 안의 파일을 zip 으로 묶어 → 프로젝트 `touronda` → **Create deployment** → zip 끌어다 놓기 → Deploy

**GitHub 연결 후 (자동 배포)** — 저장소: `TourOnda/touronda-website`

1. 이 폴더 전체를 **Tour Onda 소유 GitHub 저장소**에 올립니다.
2. Cloudflare 대시보드 → Workers & Pages → (기존 프로젝트 또는 새로 만들기) → GitHub 저장소 연결
3. 빌드 설정
   - Framework preset: **None**
   - Build command: **`python3 tools/legacy_docs.py && python3 tools/build.py`**
     (대표님이 GitHub 웹에서 `tools/content.py`, `tools/site_config.py`, `tools/policies/*.md` 를 고치면 자동으로 다시 만들어짐. 비워 두면 커밋된 `site/` 를 그대로 배포)
   - Build output directory: **`site`**
4. 저장소에 변경을 올릴 때마다 자동 배포됩니다. 배포 전 미리보기 주소(`*.pages.dev`)에서 먼저 확인할 수 있습니다.
5. 기존 프로젝트를 교체하는 경우: 새 프로젝트에서 확인 후 Custom domains 에 `touronda.com` 을 연결합니다.

`site/_headers`(보안·캐시 헤더)와 `site/_redirects`(주소 이동)는 Cloudflare Pages 가 자동 적용합니다.

### 보안 헤더 (`site/_headers`)
- **HTTPS 고정(HSTS 1년)**, **클릭재킹 방지**, **브라우저 기능 제한**(카메라·마이크·위치·결제)
- **Content-Security-Policy**: 이 사이트의 파일만 실행·표시하고, 외부는 아래만 허용합니다.
  - `formspree.io` (문의 폼), Google Analytics 4 (`GA4_ID` 를 넣었을 때), Cloudflare Web Analytics
- 페이지 안에 직접 쓴 `<script>` 는 차단됩니다. 스크립트는 `site/assets/js/` 에 파일로 두세요.
  (브로슈어 5종의 스크립트는 `tools/legacy_docs.py` 가 자동으로 파일로 분리합니다.)
- **새 외부 서비스**(예: 채팅 위젯, 지도, 유튜브)를 붙이면 그 주소를 `_headers` 의 Content-Security-Policy 에 추가해야 동작합니다.

## 6. SEO / 검색

- 페이지별 title·description·canonical, 영어↔스페인어 `hreflang`, Open Graph 공유 이미지
- 구조화 데이터(Schema.org): TravelAgency, WebSite, Service, FAQPage, BreadcrumbList, ItemList
- `sitemap.xml`(언어별 대응 주소 포함), `robots.txt`, AI 검색용 요약 `llms.txt`
- 약관 3종 페이지는 본문이 들어올 때까지 `noindex` (본문 입력 후 `build.py` 의 `build_policy` 에서 `noindex=True` 를 `False` 로)

### Google Search Console
Search Console → 속성 추가 → **도메인** `touronda.com` → Cloudflare DNS 에 TXT 레코드 추가로 인증 →
Sitemaps 에 `https://touronda.com/sitemap.xml` 제출.

### Google Analytics 4
GA4 측정 ID(`G-XXXXXXXXXX`)를 `tools/site_config.py` 의 `GA4_ID` 에 넣고 `build.py` 실행.
문의 전송 성공 시 `generate_lead` 이벤트가 자동 기록됩니다.
※ 유럽(EU) 방문자 대상이므로, GA4 사용 시 쿠키 동의 배너 도입을 검토하세요.

## 7. 검수 (자동)

```bash
npm install
npx playwright install chromium
python3 tools/serve.py &
node tools/qa.js
node tools/form_test.js
node tools/brief_audit.js
```

- `brief_audit.js`: 대표님 인수인계서 기준 46개 항목 검사 (메인 순서, 메뉴 이름, 푸터, WhatsApp 위치, 스페인어 번역, 검색어, 모바일·태블릿)

- `qa.js`: 모든 페이지·링크·앵커·이미지 alt·콘솔 오류·title/description 길이 검사
- `form_test.js`: 문의 폼 37개 항목 검사 (Formspree 는 가짜 응답으로 대체 — 실제 메일 발송 없음)

## 8. 사용한 외부 서비스

| 서비스 | 용도 | 비용 |
|---|---|---|
| Gabia | 도메인 등록 (touronda.com) | 연간 도메인 비용 |
| Cloudflare Pages | 호스팅·DNS·HTTPS | 무료 플랜으로 충분 |
| Formspree | 문의 폼 → 이메일 | 무료 플랜은 월 제출 수 제한 있음 (Formspree 요금제 확인) |
| Google Workspace | founder@touronda.com 메일 | 기존 계약 |
| GitHub | 소스 보관·배포 연결 | 무료 |
| (선택) Google Analytics 4 / Search Console | 방문 분석·검색 노출 | 무료 |

글꼴(Playfair Display, Inter)은 사이트 안에 포함되어 있어 Google Fonts 등 외부 서비스에 의존하지 않습니다.
이 홈페이지는 특정 개발자 계정이나 AI 서비스에 의존하지 않습니다.
