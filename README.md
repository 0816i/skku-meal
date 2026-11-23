# 성균관대학교 학식 알리미 (SKKU Meal)

성균관대학교 인문사회과학캠퍼스(명륜) 및 자연과학캠퍼스(율전)의 학생식당 메뉴를 매일 자동으로 수집하여 웹으로 보여주는 프로젝트입니다.

- **GitHub Pages 배포**: 서버 비용 0원으로 운영되는 완전 정적 웹사이트
- **GitHub Actions 자동 갱신**: 매일 아침 06:00 KST (한국 표준시)에 최신 주간 식단을 자동 크롤링하여 커밋

---

## 🍽 대상 식당 목록 (총 7개)

- **인문사회과학캠퍼스 (명륜)**
  - 패컬티식당 (600주년기념관 6층)
  - 은행골식당 (600주년기념관 B1층)
  - 법고을식당 (법학관 B2층)
  - 금잔디식당 (경영관 B2층)
- **자연과학캠퍼스 (율전)**
  - 행단골식당 (학생회관 1층)
  - 구시재식당 (복지회관 3층)
  - 해오름식당 (제2공학관 26동 B1층)
  *(THE S Lounge는 고정 메뉴 매장이므로 제외)*

---

## 🛠 프로젝트 구조

```
skku-meal/
├── .github/
│   └── workflows/
│       └── crawl.yml        # 매일 아침 6시 자동 크롤링 워크플로
├── scripts/
│   └── crawl.py             # 주간 식단 파싱 스크립트 (순수 Python 표준 라이브러리)
├── data/
│   └── meals.json           # 크롤링된 정적 식단 데이터
├── index.html               # 모바일 최적화 웹 UI (Tailwind CSS, Vanilla JS)
└── README.md
```

---

## 🚀 배포 및 설정 방법 (GitHub)

### 1. GitHub Actions 쓰기 권한 설정 (필수!)
크롤러가 실행된 후 갱신된 `data/meals.json` 파일을 레포지토리에 자동 커밋하려면 쓰기 권한이 필요합니다.

1. GitHub 레포지토리의 **Settings** 탭으로 이동합니다.
2. 좌측 메뉴에서 **Actions** > **General**을 클릭합니다.
3. 맨 아래 **Workflow permissions** 섹션에서:
   - ✅ **Read and write permissions**를 선택합니다.
4. **Save**를 클릭합니다.

### 2. GitHub Pages 활성화
1. GitHub 레포지토리의 **Settings** 탭으로 이동합니다.
2. 좌측 메뉴에서 **Pages**를 클릭합니다.
3. **Build and deployment** 항목의 **Source**를 `Deploy from a branch`로 설정합니다.
4. **Branch**를 `main` 브랜치, 폴더는 `/ (root)`로 선택한 후 **Save**를 누릅니다.
5. 약 1~2분 후 상단에 생성된 배포 URL(`https://<username>.github.io/skku-meal/`)로 접속할 수 있습니다.

### 3. 수동 실행 테스트 (GitHub Actions)
매일 아침 6시까지 기다리지 않고 지금 바로 정상 동작하는지 테스트할 수 있습니다:
1. 레포지토리 상단의 **Actions** 탭으로 이동합니다.
2. 좌측 워크플로 목록에서 **Fetch SKKU Cafeteria Meals**를 클릭합니다.
3. 우측 **Run workflow** 드롭다운 버튼을 눌러 **Run workflow**를 실행합니다.

---

## 💻 로컬에서 실행해보기

외부 라이브러리 설치(pip) 없이 Python 3 기본 내장 모듈만으로 동작합니다:

```bash
# 1. 크롤러 단독 실행 (data/meals.json 생성)
python3 scripts/crawl.py

# 2. 로컬 웹 서버 실행 (웹 화면 확인)
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000 접속
```
