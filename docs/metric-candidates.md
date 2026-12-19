# 지표 후보

재는 일이 본체라 아직 만들지 않고 세기만 하는 후보다.
`BACKLOG.md` 7행과 `.claude/observations.md` 2행을 옮겼다(ADR-074, 2026-12-19).

| 후보 | 무엇을 세나 | 지금 값 | 옮겨 온 곳 |
|---|---|---|---|
| `improve-token-efficiency` | 월 비용. 신경 쓰일 때 올린다 | 미측정 | `BACKLOG.md` |
| `evals/` (공식 `claude plugin eval` 러너). 스킬이 불리나를 본다 | 스킬이 실제로 안 불리는 사례. 3건이면 올린다(`harness-gaps`·불발). 트리거 회귀는 그때부터 값이 생긴다 | 미측정 | `BACKLOG.md` |
| 품질 골든셋 + LLM-as-judge 채점. 산출물이 좋아졌나를 본다 | `.claude/observations.md`의 `닫힌 것` 행. 5개 누적이면 올린다(`harness-gaps`). 그 5개가 곧 첫 골든셋이다. 새로 만들지 않는다 | 1개(2026-12-19) | `BACKLOG.md` |
| `InstructionsLoaded` 훅 계측 | 실린 지침의 크기. `harness-doctor` 검사 5의 바이트 계측으로 부족해진 뒤 올린다 | 미측정 | `BACKLOG.md` |
| `harness-gaps` 상시 관찰 훅 | REFLECT 「하네스 되돌림」이 놓쳐 나중에 뒤늦게 발견된 반복. 3건이면 올린다(`.claude/observations.md`의 `마지막` 날짜가 실제 발생일보다 늦은 경우) | 미측정 | `BACKLOG.md` |
| `harness-doctor` 안 쓰는 스킬·MCP 검사 | 30일 호출 0인 스킬을 손으로 지운 일. 3회면 올린다(`git log --grep='삭제'` 중 스킬 삭제 커밋) | 미측정 | `BACKLOG.md` |
| 차단·허용 audit log (강의 Detect 층) | 차단된 명령을 사람이 「왜 막혔지」로 다시 찾은 일. 3회면 올린다(`harness-gaps`·재지시) | 미측정 | `BACKLOG.md` |
| 세션 간 메시지 보류 · 만료 | 메시지가 권한 모드 차이로 보류 · 만료돼 사람이 터미널로 옮기거나 다른 길(이슈 코멘트)로 다시 보낸 일(반복 절차, 전역 후보). 근거: #35 ADR 번호 요청(만료) · 계획 확정 보고(보류 → 코멘트 대체) · harness-doctor 결과 보고(보류 → 사람 승인 뒤 전달) | 3회(마지막 2026-11-29) | `.claude/observations.md` |
| 위험 명령 훅(`block-dangerous-bash`) 오탐 | 훅이 셸 명령 안 글(heredoc으로 쓴 지휘 질문)의 `.env` 글자를 「비밀 파일 내용 출력」으로 막아, 글을 파일로 쓰고 다시 보낸 일(도구 오탐, 전역 후보). 근거: secret-scan 검증 세션 Readiness 질문 · PR 제목(`gh pr create --title`) | 2회(마지막 2026-11-28) | `.claude/observations.md` |
