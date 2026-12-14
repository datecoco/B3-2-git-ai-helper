import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

import truststore
truststore.inject_into_ssl()

API_URL = "https://copa.codyssey.kr/v1/chat/completions"
TITLE_MAX = 50
SAFE_MAX_LINES = 200
CALL_COUNT = 0


# ---------- 1. Git 변경 사항 수집 ----------
def run_git(args):
    result = subprocess.run(["git"] + args, capture_output=True, text=True)
    if result.returncode != 0:
        print("[ERROR] git 명령 실패: " + result.stderr.strip())
        print("        git 저장소 루트에서 실행했는지 확인하세요.")
        sys.exit(1)
    return result.stdout


def get_status():
    return [line for line in run_git(["status", "--porcelain"]).splitlines() if line.strip()]


def get_diff():
    return run_git(["diff"])


# ---------- 2. 민감정보 보호 (--safe-mode) ----------
def mask_secrets(diff):
    diff = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]", diff)
    diff = re.sub(r"(?i)(api[_-]?key|secret|token|password)(\s*[=:]\s*)\S+", r"\1\2[MASKED]", diff)
    diff = re.sub(r"\b(sk|pk)-[A-Za-z0-9_-]{10,}", "[MASKED]", diff)
    lines = diff.splitlines()
    if len(lines) > SAFE_MAX_LINES:
        lines = lines[:SAFE_MAX_LINES] + ["... (이하 생략)"]
    return "\n".join(lines)


# ---------- 3. 프롬프트 만들기 ----------
def build_prompt(mode, status, diff):
    if mode == "commit":
        rule = (
            "너는 git 커밋 메시지를 쓰는 도우미야. 아래 변경 사항을 보고 커밋 메시지를 써 줘.\n"
            f"- 첫 줄은 {TITLE_MAX}자 이내 제목 한 줄 (예: feat: ..., fix: ...)\n"
            "- 필요하면 빈 줄 다음에 - 로 시작하는 본문 1~3줄\n"
            "- 설명, 따옴표, 코드블록 없이 메시지만 출력"
        )
    else:
        rule = (
            "너는 Pull Request 설명을 쓰는 도우미야. 아래 변경 사항을 보고 PR 초안을 써 줘.\n"
            f"- 첫 줄: Title: 로 시작하는 {TITLE_MAX}자 이내 제목\n"
            "- 본문은 ## Why, ## What, ## How to Test 세 제목을 이 순서로\n"
            "- 각 제목 아래에 - 로 시작하는 항목 1개 이상\n"
            "- 다른 설명 없이 결과만 출력"
        )
    return rule + "\n\n[변경 파일]\n" + "\n".join(status) + "\n\n[git diff]\n" + diff


# ---------- 4. AI API 호출 ----------
def ask_ai(prompt, model, temperature, max_tokens):
    global CALL_COUNT
    api_key = os.environ.get("NATO_API_KEY")
    if not api_key:
        print("[ERROR] NATO_API_KEY 환경변수가 설정되지 않았습니다.")
        print('        예) export NATO_API_KEY="YOUR_KEY"')
        sys.exit(1)

    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
    )
    CALL_COUNT += 1
    try:
        response = urllib.request.urlopen(request, timeout=60)
        data = json.load(response)
    except urllib.error.HTTPError as e:
        print(f"[ERROR] AI API 오류 (HTTP {e.code}): {e.read().decode(errors='ignore')[:200]}")
        if e.code == 401:
            print("        API 키가 올바른지 확인하세요.")
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"[ERROR] 네트워크 연결 실패: {e.reason}")
        sys.exit(1)
    except TimeoutError:
        print("[ERROR] AI API 응답 시간이 초과되었습니다. 잠시 후 다시 시도하세요.")
        sys.exit(1)
    return data["choices"][0]["message"]["content"].strip()


# ---------- 5. 결과 검사·다듬기 (후처리) ----------
def clean(text):
    text = text.replace("```", "").strip()
    return text.strip('"').strip()


def cut_title(title):
    return title if len(title) <= TITLE_MAX else title[: TITLE_MAX - 1] + "…"


def format_commit(text):
    lines = clean(text).splitlines()
    lines[0] = cut_title(lines[0].strip())
    return "\n".join(lines)


def format_pr(text):
    lines = clean(text).splitlines()
    title = lines[0].replace("Title:", "").strip()
    body = "\n".join(lines[1:]).strip()
    problems = []
    for section in ["## Why", "## What", "## How to Test"]:
        if section not in body:
            problems.append(section + " 섹션 없음")
            continue
        part = body.split(section, 1)[1].split("##", 1)[0]
        if not any(l.strip().startswith("-") for l in part.splitlines()):
            problems.append(section + " 불릿 없음")
    return cut_title(title), body, problems


# ---------- 6. 실행 ----------
def main():
    parser = argparse.ArgumentParser(description="git 변경 내용으로 커밋 메시지·PR 초안 만들기")
    parser.add_argument("mode", choices=["commit", "pr"], help="commit 또는 pr")
    parser.add_argument("--model", default="gpt-5.4-mini")
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--max-tokens", type=int, default=500)
    parser.add_argument("--safe-mode", action="store_true", help="이메일·키 마스킹, diff 최대 200줄")
    args = parser.parse_args()

    status = get_status()
    print(f"[INFO] Git status 수집 완료: {len(status)}개 파일 변경 감지")
    diff = get_diff()
    if not diff.strip():
        print("[INFO] 변경 사항이 없습니다. 생성하지 않고 종료합니다.")
        sys.exit(0)
    print(f"[INFO] Git diff 수집 완료: {len(diff.splitlines())}줄")

    if args.safe_mode:
        diff = mask_secrets(diff)
        print("[INFO] safe-mode: 민감정보 마스킹, 최대 200줄 적용")

    prompt = build_prompt(args.mode, status, diff)
    print("[INFO] AI API 요청 중...")
    answer = ask_ai(prompt, args.model, args.temperature, args.max_tokens)

    if args.mode == "commit":
        print("[DONE] 커밋 메시지 생성 완료\n")
        print("--- Commit Message ---")
        print(format_commit(answer))
    else:
        title, body, problems = format_pr(answer)
        print("[DONE] PR 초안 생성 완료\n")
        print("--- PR Title ---")
        print(title)
        print("\n--- PR Body ---")
        print(body)
        for p in problems:
            print("[WARN] 형식 확인 필요: " + p)
    print("----------------------")
    print(f"[INFO] AI API 호출 횟수: {CALL_COUNT}회")


main()
