# Step 5: bump-version

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 없음
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ARCHITECTURE.md: 「코드 지도」의 버전 파일 셋
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ADR.md: 「바뀜과 옮김을 적는 자리」

## 의도

- 채우는 수용 조건: 없음. 번호는 PR을 올리기 직전에 지휘에게 받는다. 그래서 실제 환경 step 뒤에 둔다. 동작을 바꾸지 않는다

## 작업

- `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`의 버전 줄만 검증 세션이 넘긴 번호로 바꾼다
- `tdd: false` 사유: 이 레포는 테스트 파일을 두지 않는다(ADR-072). 검증 세션이 장면을 먼저 커밋하고 그 장면으로 확인한다

## Acceptance Criteria

- 세 파일의 버전이 같다
- `bash scripts/syntax-check.sh` 통과

## 검증 절차

1. 구현 세션은 `python3 -m py_compile`과 임시 지휘 자리에서 명령을 손으로 불러 보는 것까지 한다. 장면 모음과 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `phases/ledger-links/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 검증 세션에 알리고 멈춘다.
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 고치지 않는다.
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다. 손으로 부를 때는 임시 폴더에 지어낸 장부를 만들고 `CLAUDE_CONDUCTOR_CONFIG`로 그 자리를 가리킨다. 플러그인 스킬 문서는 읽어도 된다.
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다.
