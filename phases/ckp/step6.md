# Step 6: fix-name-list-wording

## 읽어야 할 파일

- CLAUDE.md, docs/ckp-2026-12-17/ADR.md 결정 1 · 3
- `plugins/claude-harness/docs/learning-level.md` 「이름 고르기」

## 의도

- 채우는 수용 조건: AC-5 — 새 맥락 리뷰 1회차 🟢 둘. 하나는 개인정보(공개 PR에 저장소의 이름 목록이 통째로 실릴 수 있다), 하나는 종료 2에서 할 일이 비어 있다
- `tdd: false` 이유: 글 두 구절만 바뀐다

## 작업

- `plugins/claude-harness/docs/learning-level.md` 「이름 고르기」만 고친다
  - 3번의 「종료 1이면」을 「종료 0이 아니면」으로 바꾼다. 이유: 옛 설치본에는 `names`가 없어 종료 2가 난다
  - 「목록을 레포에 쓰지 않는다」를 「목록을 레포 · PR에 쓰지 않는다. 남길 때는 종료 코드와 줄 수만 쓴다」로 바꾼다
- 다른 줄은 고치지 않는다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- `git diff --numstat`에서 이 파일의 더한 줄 2 · 지운 줄 2
- 엣지 5축: `tdd: false` step이라 두지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ckp/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- `~/.claude` 아래와 실제 지식 저장소를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
