# Step 1: syntax-check-replaces-tests

## 읽어야 할 파일

- CLAUDE.md, docs/tsw-2026-12-19/{PRD,ARCHITECTURE,ADR}.md, docs/tsw-2026-12-19/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- `.claude/harness.json` — 검증 세션이 이 step 넘김 커밋에서 `verify.test`를 `bash scripts/syntax-check.sh`로 바꿨다(고치지 않는다)
- `scripts/release.sh:53-72` — 전체 테스트 단계
- `README.md:44,160-171` — 테스트 명령 줄
- `scripts/local-verify.sh` — 껍데기 꼴(머리 주석 · `set -euo pipefail` · 레포 루트로 cd)을 따른다

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-6 · AC-7 — 테스트를 지운 레포에서 판정 · 로컬 검증 · 릴리스가 몇 초짜리 문법 검사로 돈다(ADR-072 결정 3)
- AC-1(지움)은 검증 세션이 넘김 커밋에서 끝냈다

## 작업

- `scripts/syntax-check.sh` 새로(실행 권한)
  - 레포 루트로 cd. 대상 = `git ls-files -z`의 추적 파일 중 `kits/`로 시작하지 않는 `*.sh` · `*.py` · `*.json`
  - `*.sh`: `bash -n <파일>`. `*.py`: `python3 -c 'import ast,sys; ast.parse(open(sys.argv[1],encoding="utf-8").read(), sys.argv[1])' <파일>`(`.pyc`를 만들지 않는다). `*.json`: `python3 -c 'import json,sys; json.load(open(sys.argv[1],encoding="utf-8"))' <파일>`
  - 실패한 파일마다 `✗ <경로>` 한 줄 + 오류 첫 줄. 끝에 `문법 검사: 파일 N개 · 실패 M` 한 줄. 실패가 하나라도 있으면 종료 1, 아니면 0
  - 비ASCII · 공백 경로도 맞게 `-z`로 받아 NUL로 나눈다(`.claude/rules/non-obvious-patterns.md`)
  - 머리 주석: 무엇 · 왜(ADR-072 결정 3, 테스트가 없는 동안 「파일이 아예 안 읽히는」 고장만 본다) · 쓰는 법 · 종료 코드
- `scripts/release.sh` 전체 테스트 단계(`bash hooks/test.sh`)를 `bash scripts/syntax-check.sh`로 바꾼다. dry-run 문구 · 실패 문구 · 요약 줄의 「전체 테스트」를 「문법 검사」로. 근거 주석은 ADR-072
- `README.md`: 44줄 표의 `hooks/test.sh` → `scripts/syntax-check.sh`. 163-165줄 테스트 · full.yml 줄을 `bash scripts/syntax-check.sh   # 셸 · 파이썬 · JSON 문법 검사(테스트 없음, ADR-072)` 한 줄로. 171줄 사전 확인의 「로컬 전체 테스트」 → 「문법 검사」
- CRITICAL(`.claude/rules/non-obvious-patterns.md` 인용): 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.」
- CRITICAL(같은 파일 인용): 「커밋하기 전에 더한 줄을 확인하고, 사람 이름 · 개인 컴퓨터의 실제 경로 · 실제 지휘 자리나 세컨드브레인의 내용을 뺀다.」

## Acceptance Criteria

- `verify.test`(= 새 문법 검사) 통과 — 검증 세션이 판정한다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 테스트 무변경 판정(넘김 커밋 sha) · 테스트 통과 판정을 돈다. 구현 세션은 `bash -n scripts/syntax-check.sh`까지만 돌려도 된다(린트)
2. ARCHITECTURE 「코드 지도」 대조
3. 결과는 검증 세션이 `phases/tsw/index.json`에 적는다

## 금지사항

- `.claude/` · `CLAUDE.md` · `docs/` · `phases/`를 고치지 않는다(검증 세션 몫)
- `kits/`를 건드리지 않는다
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
