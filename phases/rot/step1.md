# Step 1: phases-archive-script

## 읽어야 할 파일

- CLAUDE.md, docs/rot-2026-12-19/{PRD,ARCHITECTURE,ADR}.md (ADR-074), DESIGN-DOC.md 「10. 상세 설계」
- `plugins/claude-harness/skills/sdd/scripts/tests_pass.py` · `gate.py` — 설명 글 · 종료 코드 · 오류 출력 꼴

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 — 기록을 잃지 않고 복사한 것이 확인돼야 지울 수 있다

## 작업

- 새 파일 `plugins/claude-harness/skills/sdd/scripts/phases_archive.py`. 표준 라이브러리만 쓴다
- 쓰는 법: `phases_archive.py <묶음> [<묶음>…]`. 인자가 없으면 종료 2
- 원본: 레포 루트(`git rev-parse --show-toplevel`)의 `phases/<묶음>/index.json`
- 받는 곳: `<데이터 폴더>/phases/<레포>/<묶음>.json`. 데이터 폴더는 환경 변수 `CLAUDE_HARNESS_DATA`, 없거나 비면 `~/.claude/harness-data`. 레포 이름은 `git rev-parse --path-format=absolute --git-common-dir`의 부모 폴더 이름(worktree에서도 본 레포 이름)
- 묶음 이름은 `[A-Za-z0-9._-]+`이고 `.` · `..`이 아니어야 한다. 아니면 종료 2
- 먼저 전부 검사한다. 하나라도 걸리면 묶음 이름과 이유를 stderr에 내고 아무것도 쓰지 않고 종료 1
  - 원본이 없음 · UTF-8이나 JSON이 깨짐 · 최상위가 객체가 아님 · `steps`가 목록이 아님
  - 받는 곳에 파일이 있는데 깨졌거나, 그 `docs` 값이 원본과 다름
- 그다음 원본 바이트를 그대로 쓴다. 같은 폴더의 임시 파일에 쓰고 `os.replace`로 바꾼다. 쓴 뒤 다시 읽어 바이트가 같은지 본다. 다르거나 쓰기 오류면 종료 1
- 묶음마다 한 줄을 stdout에 낸다: 이름 · 끝난 step 수/전체 · 받는 곳(홈은 `~`로). 안 끝난 step이 있어도 막지 않고 그 줄 끝에 「안 끝난 step N」을 붙인다
- 지우지 않는다. 마지막 줄에 다음에 할 명령 `git rm -r -q phases/<묶음>…`을 보인다
- 종료 코드: 0 복사 끝 · 1 복사 안 함 · 2 쓰는 법이나 git 오류. 파일 머리 설명에 ADR-074와 종료 코드를 적는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 step 5에서 검증 세션이 실제로 돌린다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 판정 스크립트와 `verify.test`를 돌리지 않는다
2. ARCHITECTURE 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/rot/index.json`에 적는다

## 금지사항

- `phases/rot/` · `.claude/` · `CLAUDE.md` · `docs/rot-2026-12-19/`를 고치지 않는다. 커밋은 경로를 지정한다(`git commit -am` 금지)
- 진짜 데이터 폴더(`~/.claude/harness-data/`)를 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_HARNESS_DATA`를 임시 폴더로 준다
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. push하지 않는다
- 레포에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다
