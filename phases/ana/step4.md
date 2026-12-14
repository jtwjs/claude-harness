# Step 4: real-env-compare

## 읽어야 할 파일

- CLAUDE.md, docs/ana-2026-12-14/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/skills/explain/SKILL.md` 학습용 절(step 3 뒤의 것) · `references/figure-kinds.md` · `assets/learn-template.html`

## 의도

- 채우는 수용 조건: AC-14 — 새 규칙으로 실제 학습용 한 장을 만들어, 검사 · 렌더 점검을 실제 도구로 돌리고 사람이 볼 비교 장을 둔다

## 작업

- 검증 세션이 돈다(구현 세션에 넘기지 않는다)
- 주제 「서버 상태와 클라 상태 나누기」(TanStack Query `useQuery` 캐시 · `useState` · staleTime · 낙관적 업데이트), 대상 종류 개념, 갈래 `FE`
- 저장: `python3 plugins/claude-harness/skills/explain/scripts/learn_path.py new fe-server-client-state-trace`가 낸 경로(옛 장과 다른 새 이름). 옛 장 `2026-12-14-fe-server-client-state-split.html`은 열어 읽기만 한다
- 재고 summary에 남길 것: `learn_check.py <경로>` 출력 끝 · `learn_shot.py <경로>` 종료 코드와 그림 수 · 렌더 뒤 점검 결과 · 세 자리 실물 그림 수(목표 3/3) · 비유 그림 수와 이유 · 깨지는 곳이 핵심 목록과 반대되는 비유 수(비포 2, 목표 0) · 검사 한 번 걸린 시간
- Aside로 새 장을 열어 실물 그림 하나의 단계를 넘겨, 값 조각이 상자 사이를 옮겨 가는지 본다(가정 확인)

## Acceptance Criteria

- `learn_check.py` 종료 0 「학습용 검사 통과」
- 렌더 점검 종료 0과 렌더 뒤 점검 남음 0건, 또는 남은 건수를 summary에 그대로

## 검증 절차

1. 검증 세션이 위 명령을 실행하고 출력을 summary에 적는다.
2. 결과는 `phases/ana/index.json`의 해당 step에 적는다.

## 금지사항

- 저장 폴더에서 14일이 안 된 파일을 지우거나 덮어쓰지 않는다. 비교 장은 레포에 넣지 않는다.
- 사람 이름 · 개인 기록 내용을 레포에 쓰지 않는다.
