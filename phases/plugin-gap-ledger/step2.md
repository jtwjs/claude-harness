# Step 2: ledger-done-gates

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-2, AC-3, AC-4, AC-5, AC-6, AC-7
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-2, R-3, R-4, R-5 · 「상세 설계」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py(check_track · open_criteria · cmd_done) · scripts/hook-scenes.py(장부 장면)

## 의도

- 채우는 수용 조건: AC-2, AC-3, AC-4, AC-5, AC-6, AC-7 — 빈칸을 닫는 자리에서 막는다

## 작업

- `check_track`이 지휘 자리의 `misses.md`를 읽는다. 자리에 아무것도 없을 때만 건너뛴다(끊긴 링크는 못 읽음이다)
- 빈 또 난 실수 · 못 읽음 · 못 읽은 줄은 「남은 것」이다. 채우는 법 셋을 보인다
- 빈 「끝 기준」은 `keep`이 아닐 때 본다. 자동 keep도 안 본다. 까닭 글: 끝난 줄은 체크하고, 트랙만 끝났으면 `--task keep`
- `close --dropped`와 이미 닫은 트랙의 길은 바꾸지 않는다
- 머리 docstring을 맞춘다
- 장면은 짝으로: 막음(빈칸 · 옛 꼴 · 깨진 줄 · done+빈 기준)과 안 막음(다 참 · 파일 없음 · keep · 그만둠 · 빈칸이 글로만 막은 실수뿐임). `ldg-carried-done-end`의 원장은 「고칠 것」이 찬 것으로 바꾼다
- `tdd: false` 사유: ADR-072. 이 레포에는 새 테스트 파일을 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py` 통과

## 검증 절차

1. 위 명령을 돌린다
2. ARCHITECTURE.md의 불변 규칙과 견준다
3. 결과를 `phases/plugin-gap-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 실제 원장의 글 · 사람 이름 · 실제 경로를 쓰지 않는다. 시험 자료는 지어서 쓴다
