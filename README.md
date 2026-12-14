# 🤖 Git AI 도우미

> 내가 고친 코드(`git diff`)를 AI가 읽고, **커밋 메시지**와 **PR(Pull Request) 설명 초안**을 대신 써 주는 터미널 도구예요.

🔗 **저장소:** https://github.com/datecoco/B3-2-git-ai-helper

---

## 📌 소개

- 코디세이 미션 **B3-2 · 내가 고친 코드 설명을 AI가 대신 써주는 도우미 만들기**의 결과물이에요.
- `git status`와 `git diff`로 바뀐 내용을 모아서 코디세이 AI API(`gpt-5.4-mini`)에 보내고, 받은 답을 규칙(제목 50자, PR 섹션 구조)에 맞게 다듬어 터미널에 출력해요.
- 출력만 하는 도구예요. 실제 `git commit`, `git push`, PR 생성은 하지 않아요.

---

## ✨ 기능 목록

| 기능 | 명령 / 옵션 | 설명 |
|------|------------|------|
| 📝 커밋 메시지 생성 | `python3 main.py commit` | 변경 내용으로 커밋 메시지를 출력 |
| 🔀 PR 초안 생성 | `python3 main.py pr` | PR 제목 + Why / What / How to Test 본문을 출력 |
| 🌡️ 창의성 조절 | `--temperature 0.3` | 낮으면 일관되게, 높으면 다양하게 (기본 0.3) |
| 📏 답변 길이 제한 | `--max-tokens 500` | 답변 최대 길이 (기본 500) |
| 🧠 모델 선택 | `--model gpt-5.4-mini` | 사용할 AI 모델 (기본 gpt-5.4-mini) |
| 🔒 민감정보 보호 | `--safe-mode` | 이메일·키처럼 보이는 값을 가리고 diff를 최대 200줄만 전송 |
| ✂️ 형식 다듬기 | 자동 | 제목 50자 초과 시 자르기, PR 섹션·불릿 누락 시 `[WARN]` |
| 🚨 오류 안내 | 자동 | 키 없음, 변경 없음, 키 오류(401), 네트워크 오류, 시간 초과, git 저장소 아님 |
| 📊 진행 로그 | 자동 | `[INFO]`, `[DONE]`, `[WARN]`, `[ERROR]` 와 AI 호출 횟수 출력 |

---

## 🛠️ 사용 기술

- 🐍 Python 3 (표준 라이브러리: `argparse`, `subprocess`, `urllib`, `json`, `re`)
- 🔐 `truststore` (맥에서 SSL 인증서 오류를 피하기 위해 사용)
- 🌐 코디세이 AI API (OpenAI 호환 `/v1/chat/completions`)
- 🌿 Git

---

## 📁 파일 구조

```
B3-2-git-ai-helper/
├── main.py              # 프로그램 전체
├── requirements.txt     # 필요한 패키지 (truststore)
├── .gitignore
├── README.md
└── docs/
    └── screenshots/     # 실행 화면
        ├── 01-commit-pr.png
        ├── 02-options.png
        ├── 03-no-key.png
        ├── 04-no-change.png
        └── 05-final.png
```

---

## 📚 주요 학습 내용

- 🔧 **역할별 함수 분리:** 변경 수집(`run_git`, `get_status`, `get_diff`), 민감정보 가리기(`mask_secrets`), 프롬프트 만들기(`build_prompt`), API 호출(`ask_ai`), 결과 다듬기(`format_commit`, `format_pr`)
- 🎛️ **API 파라미터를 CLI 옵션으로:** 코드를 고치지 않고 `temperature`, `max-tokens` 값만 바꿔 결과를 비교
- 🌡️ **temperature:** 값이 높을수록 표현이 다양하고 길어질 수 있어요 (아래 결과 예시 참고)
- 📏 **max-tokens:** 답변 길이의 상한이에요. 이번 실험에서는 80으로 줄여도 눈에 띄는 차이가 없었고, 서버가 값을 적용하는지는 확인하지 못했어요.
- ✂️ **재생성 대신 후처리:** 규칙을 어긴 답을 다시 받으면 API 호출이 늘어나서, 받은 답을 바로 고치는 방식을 선택했어요.
- 🚨 **오류 처리:** 에러 로그 대신 원인과 해결 방법을 안내하고 종료
- 🔒 **민감정보:** diff에 키·이메일이 섞이면 외부 AI 서버로 전송될 수 있어서 `--safe-mode`를 만들었어요.

---

## 🔄 처리 흐름

```
git status / git diff 수집
        ↓
(--safe-mode면) 이메일·키 가리기, 200줄로 제한
        ↓
프롬프트 만들기 (역할 + 변경 파일 + diff + 형식 규칙)
        ↓
AI API 호출 (model / temperature / max-tokens)
        ↓
결과 다듬기 (제목 50자 자르기, PR 섹션·불릿 검사)
        ↓
터미널 출력 + AI 호출 횟수 표시
```

---

## 🚀 실행 방법

### 1️⃣ 설치

```bash
git clone https://github.com/datecoco/B3-2-git-ai-helper.git
cd B3-2-git-ai-helper
pip3 install -r requirements.txt   # 또는 pip3 install truststore
```

### 2️⃣ API 키 설정

`~/.zshrc` 맨 아래에 한 줄을 추가하고 터미널을 새로 열어요.

```bash
export NATO_API_KEY="YOUR_KEY"
```

> ⚠️ 키는 코드나 README에 적지 말고 환경변수로만 관리해요.

### 3️⃣ 실행

이 도구를 쓰려는 프로젝트의 **git 저장소 루트**에서 `main.py` 경로를 지정해 실행해요.

```bash
python3 main.py commit                                 # 커밋 메시지
python3 main.py pr                                     # PR 제목 + 본문
python3 main.py pr --safe-mode                         # 민감정보 가리고 실행
python3 main.py pr --temperature 0                     # 일관된 결과
python3 main.py pr --temperature 1.5                   # 다양한 결과
python3 main.py commit --max-tokens 50                 # 답변 길이 제한
python3 main.py commit --model gpt-5.4-mini            # 모델 지정
```

> 💡 `git diff`를 읽기 때문에 파일을 수정한 상태에서 실행해야 해요. 바뀐 게 없으면 "변경 사항이 없습니다"가 나와요.

---

## 🧪 수동 테스트

**준비**

1. 이 저장소(git 저장소 루트)에서 테스트해요.
2. `NATO_API_KEY`가 설정돼 있어야 해요 (`echo ${NATO_API_KEY:+설정됨}`로 확인, 키 값은 출력하지 않아요).
3. 테스트용 파일을 하나 만들어 커밋한 뒤, 그 파일을 조금 고쳐서 변경 사항을 만들어요. (`git diff`는 커밋된 적 있는 파일의 수정만 보여 줘요.)

```bash
echo "hello" > sample.txt
git add sample.txt && git commit -m "test: 수동 테스트용 파일 추가"
echo "hello world" > sample.txt
```

### 1️⃣ 커밋 메시지 생성

```bash
python3 main.py commit
```

✅ **기대 결과:** `[INFO]` 로그 후 `--- Commit Message ---` 아래에 커밋 메시지 출력

### 2️⃣ PR 초안 생성

```bash
python3 main.py pr
```

✅ **기대 결과:** `--- PR Title ---`과 `--- PR Body ---` 출력, 본문에 `## Why` · `## What` · `## How to Test`가 있고 각 섹션에 `-` 불릿 1개 이상, `[WARN]` 없음

### 3️⃣ API 키 없음

```bash
NATO_API_KEY= python3 main.py commit
```

✅ **기대 결과:** `[ERROR] NATO_API_KEY 환경변수가 설정되지 않았습니다.`와 설정 예시 출력 후 종료

### 4️⃣ 변경 사항 없음

변경을 잠시 치워 두고 실행한 뒤, 다시 되돌려요.

```bash
git stash
python3 main.py commit
git stash pop
```

✅ **기대 결과:** `[INFO] 변경 사항이 없습니다. 생성하지 않고 종료합니다.` 출력, AI 호출 안 함

### 5️⃣ temperature 비교

temperature 0

```bash
python3 main.py pr --temperature 0
```

temperature 1.5

```bash
python3 main.py pr --temperature 1.5
```

✅ **기대 결과:** 0은 간결하게, 1.5는 제목이 길어지거나 불릿이 늘어나는 등 차이 (AI 답은 실행마다 조금씩 달라짐)

### 6️⃣ 길이·형식 규칙

1️⃣, 2️⃣ 결과를 보고 확인해요. (실행할 명령 없음)

✅ **기대 결과:** 커밋 제목·PR 제목이 50자 이하, PR은 Why / What / How to Test 순서와 섹션별 불릿 유지. 규칙을 어기면 제목은 잘리고, PR은 `[WARN] 형식 확인 필요: ...` 출력

### 7️⃣ 잘못된 API 키

```bash
NATO_API_KEY=wrong python3 main.py commit
```

✅ **기대 결과:** `[ERROR] AI API 오류 (HTTP 401): ...`와 `API 키가 올바른지 확인하세요.` 출력 후 종료

### 8️⃣ git 저장소 밖에서 실행

git 저장소가 아닌 `/tmp` 폴더로 잠깐 이동해서 실행한 뒤, 원래 폴더로 돌아와요.

```bash
P=$(pwd)
cd /tmp
python3 "$P/main.py" commit
cd "$P"
```

✅ **기대 결과:** `[ERROR] git 명령 실패: ...`와 `git 저장소 루트에서 실행했는지 확인하세요.` 출력 후 종료

### 9️⃣ safe-mode 민감정보 가리기

테스트용 가짜 이메일과 가짜 키를 `sample.txt`에 넣고 실행해요.

```bash
echo 'contact: fake@example.com' >> sample.txt
echo 'api_key = sk-test1234567890' >> sample.txt
python3 main.py commit --safe-mode
```

✅ **기대 결과:** `[INFO] safe-mode: 민감정보 마스킹, 최대 200줄 적용` 출력, 결과 메시지에 `fake@example.com`이나 `sk-test1234567890`이 그대로 나오지 않음

### 🔟 AI 호출 횟수 로그

1️⃣, 2️⃣ 결과의 마지막 줄을 확인해요. (실행할 명령 없음)

✅ **기대 결과:** `[INFO] AI API 호출 횟수: 1회` 출력

> ✅ **체크 방법:** 결과가 기대 결과와 같으면 ✅로 표시해요.
> ⚠️ 9번에서 쓰는 값은 테스트용 가짜 값이에요. 실제 키는 절대 넣지 않아요.
> 🧹 테스트가 끝나면 `git checkout -- sample.txt` 후 `git rm sample.txt`로 테스트 파일을 정리할 수 있어요.

---

## 🖥️ 결과 예시

### 📝 커밋 메시지 (`python3 main.py commit`)

```
[INFO] Git status 수집 완료: 4개 파일 변경 감지
[INFO] Git diff 수집 완료: 7줄
[INFO] AI API 요청 중...
[DONE] 커밋 메시지 생성 완료

--- Commit Message ---
fix: test.txt 문구 수정
----------------------
[INFO] AI API 호출 횟수: 1회
```

### 🔀 PR 초안 (`python3 main.py pr --safe-mode`)

```
[INFO] Git status 수집 완료: 4개 파일 변경 감지
[INFO] Git diff 수집 완료: 7줄
[INFO] safe-mode: 민감정보 마스킹, 최대 200줄 적용
[INFO] AI API 요청 중...
[DONE] PR 초안 생성 완료

--- PR Title ---
test.txt 내용 업데이트

--- PR Body ---
## Why
- 테스트 파일의 내용을 더 명확한 문구로 변경해 변경 사항을 반영했습니다.

## What
- `test.txt`의 `hello`를 `hello world`로 수정했습니다.

## How to Test
- `test.txt`를 열어 내용이 `hello world`로 변경되었는지 확인합니다.
----------------------
[INFO] AI API 호출 횟수: 1회
```

### 🌡️ temperature 비교 (`pr`)

| 옵션 | 관찰한 결과 |
|------|------------|
| `--temperature 0` | Why / What / How to Test 항목마다 불릿 1개씩, 짧음 |
| `--temperature 1.5` | 제목이 길어지고 What, How to Test에 불릿이 2개씩 생김 |

> AI 답은 실행할 때마다 조금씩 달라서 같은 명령도 결과가 똑같지는 않아요.

### 📷 화면 모음

- 📷 [커밋·PR 생성 화면 보기](docs/screenshots/01-commit-pr.png) · [최종 버전 화면 보기](docs/screenshots/05-final.png)
- 📷 [temperature 옵션 비교 화면 보기](docs/screenshots/02-options.png)
- 📷 [API 키 없음 오류 화면 보기](docs/screenshots/03-no-key.png)
- 📷 [변경 사항 없음 화면 보기](docs/screenshots/04-no-change.png)

> 01~04번 화면은 개발 중간 버전에서 캡처해서 `[INFO]` 로그와 오류 문구가 최종 버전과 조금 달라요. 05번이 최종 버전이에요.

---

## ⚠️ 주의사항

- 🔒 **민감정보:** `git diff`에 API 키, 비밀번호, 개인정보가 있으면 AI 서버로 그대로 전송돼요. `.env` 같은 파일은 `.gitignore`에 넣고, 의심되면 `--safe-mode`를 쓰세요. `--safe-mode`는 정규식으로 가리기 때문에 모든 형태를 잡지는 못해요.
- 👀 **AI 결과는 검토 후 사용:** AI는 변경 이유(Why)를 추측하거나 틀리게 쓸 수 있어요. 직접 읽어 보고 고친 뒤 커밋·PR에 써요.
- 🚫 **범위 밖:** 이 도구는 초안을 출력할 뿐이에요. `git commit`, `git push`, PR 자동 생성은 하지 않아요.
- 📄 `git diff`만 읽어요. `git add`로 올려 둔(staged) 변경과 새로 만든 파일 내용은 아직 반영하지 않아요.
