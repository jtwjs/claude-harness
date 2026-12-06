# Step 4: guard-direct-post-narrow

수정 step — step 3 구현 세션이 찾은 넘치는 차단을 고친다. 지금은 명령 어디에든 끝 훅 파일 이름(`review_status.py`)이 있으면 막아서, 그 파일을 `git add` · `cat` · `grep`하는 평범한 명령도 막힌다. 설치한 레포에서 끝 훅 파일을 읽거나 커밋하지 못하게 된다.

## 읽어야 할 파일

- CLAUDE.md, docs/rvg-2026-12-06/ADR.md (ADR-044 결정 7)
- `plugins/claude-harness/hooks/block-dangerous-bash.sh` — `# 리뷰 체크 직접 올리기` 검사(step 3에서 더한 9줄)
- 테스트(검증 세션이 이미 커밋): 하네스 레포 `hooks/test.sh`의 「리뷰 체크 직접 올리기」 케이스

## 의도

- 채우는 수용 조건: AC-9 — 손으로 올리기는 막고, 끝 훅 파일을 다루는 평범한 명령은 막지 않는다

## 작업

- `review_status.py` 조건을 「그 파일을 실행하는 명령」으로 좁힌다
  - 막는 꼴: 명령 조각(줄바꿈 · `;` · `&&` · `||` · `|`로 나눈 조각) 안에서 `python`(`python3` · `python3.12` 등)이 `review_status.py`보다 앞에 있다. 또는 조각 머리(앞 공백 무시)가 `review_status.py`로 끝나는 경로다(`./…/review_status.py`)
  - 막지 않는 꼴: `git add …/review_status.py` · `cat …/review_status.py` · `grep -n x …/review_status.py` 같이 다른 명령의 인자로만 나올 때
  - 판별은 `grep -Eq`로 한다. `$(...)` 안에서 `case`를 쓰지 않는다(macOS bash 3.2, 레포 `.claude/rules/non-obvious-patterns.md`)
- `gh` · `statuses` · `code-review` 조건과 문구 · 종료 코드 · `HOOK_DETAIL`은 그대로 둔다

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `리뷰 체크 직접 올리기: 끝 훅 파일을 git add · cat 하는 명령은 막지 않는다`
  - 비정상 입력: 해당 없음: 따옴표 · 조각 꼴은 step 3 케이스가 덮는다
  - 실패 경로: `리뷰 체크 직접 올리기: 끝 훅 스크립트를 직접 부르면 막는다`(step 3 테스트 그대로)
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n`은 돌려도 된다.
2. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 차단 글자를 셸 명령으로 시험하지 않는다. 커밋할 때 끝 훅 파일 경로를 셸 명령에 쓰지 않는다(이 step에서는 그 파일을 고치지 않는다).
