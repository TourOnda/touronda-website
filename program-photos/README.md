# Programs 사진 직접 추가하기 (대표님용 안내)

이 폴더 안의 **프로그램별 폴더에 사진을 올리면**, 2~3분 뒤 홈페이지 Programs 페이지의 해당 프로그램 슬라이드 **맨 뒤에 자동으로 추가**됩니다.
영어·스페인어 페이지 모두 같이 바뀝니다. 사진 크기 줄이기, 휴대폰용 사진 만들기는 자동으로 됩니다.

## 폴더 = 프로그램 (번호는 Programs 페이지의 번호와 같습니다)

| 폴더 | 프로그램 |
|---|---|
| `01-seoul-city-tour` | Seoul City Tour & Seoul Sky |
| `02-busan-tour` | Busan Tour & Night Yacht |
| `03-jeju-discovery` | Jeju Discovery |
| `04-dmz-tour` | DMZ Tour |
| `05-palace-tour-hanbok` | Palace Tour & Hanbok |
| `06-local-culture` | Local Culture Experience |
| `07-cooking-class` | Korean Cooking Class |
| `08-taekwondo` | Taekwondo Experience |
| `09-temple-stay` | Temple Stay |
| `10-kpop-dance` | K-pop Dance & Trainee Meet |
| `11-k-beauty-wellness` | K-Beauty & Wellness |
| `12-university-visit` | University Visit |
| `13-industrial-visit` | Industrial Visit |
| `14-corporate-meeting` | Corporate Meeting Program |

## 사진 올리기

1. GitHub에서 이 저장소(`TourOnda/touronda-website`)를 엽니다.
2. `program-photos` → 사진을 넣을 프로그램 폴더(예: `02-busan-tour`)를 누릅니다.
3. 오른쪽 위 **Add file → Upload files** 를 누르고, 사진을 끌어다 놓습니다. (여러 장 한 번에 가능)
4. 아래 초록색 **Commit changes** 버튼을 누릅니다.
5. 2~3분 뒤 홈페이지 Programs 페이지에서 확인합니다. (안 보이면 새로고침)

## 사진 빼기

1. 해당 폴더에서 뺄 사진 파일을 누릅니다.
2. 오른쪽 위 **…** (점 3개) → **Delete file** → **Commit changes**.
3. 2~3분 뒤 홈페이지에서도 빠집니다.

## 순서

- 올린 사진은 **기존 사진 뒤에, 파일 이름 순서대로** 붙습니다.
- 순서를 정하고 싶으면 파일 이름 앞에 번호를 붙여 주세요. 예: `1-yacht.jpg`, `2-night-view.jpg`
- 기존 사진(개발자가 넣은 사진)을 빼거나, 올린 사진을 **첫 번째(대표 사진)** 로 바꾸고 싶으면 개발자에게 요청해 주세요.

## 좋은 사진 조건

- **가로 사진** — 슬라이드가 가로형이라 세로 사진은 위아래가 많이 잘립니다.
- **가로 1600px 이상** 원본 파일 — 카톡으로 받은 사진은 작아져서 흐릴 수 있습니다. 휴대폰 원본이나 드라이브 원본을 써 주세요.
- 파일 형식: **JPG, PNG, WebP** (아이폰 HEIC 사진은 안 됩니다 → 아이폰 설정 > 카메라 > 포맷 > "높은 호환성", 또는 JPG로 저장해서 올려 주세요)
- 한 장에 25MB 이하 (GitHub 업로드 한도)
- 고객 얼굴이 나오면 홈페이지 사용 동의를 받은 사진만 올려 주세요.
- 다른 회사 로고·워터마크가 있는 사진, 출처를 모르는 인터넷 사진은 올리지 말아 주세요.
- 사진 속 위치정보(GPS) 등 카메라 정보는 홈페이지에 올라갈 때 자동으로 지워집니다.

## 잘 안 될 때

- 5분이 지나도 안 보이면: Cloudflare → Workers & Pages → 홈페이지 프로젝트 → **Deployments** 에서 맨 위 항목이 "Success"인지 확인해 주세요. "Failed"면 개발자에게 알려 주세요.
- 사진이 이상하게 잘리거나 흐리면: 더 큰 가로 원본으로 다시 올리거나 개발자에게 알려 주세요.
- 이 폴더의 `README.md` 파일들은 안내문이라 지우지 말아 주세요. (지워도 사이트에는 문제없습니다)
