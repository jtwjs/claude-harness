# Step 4: request-map-text

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-8) · `DESIGN-DOC.md` 「10. 상세 설계」의 request-map 줄
- `plugins/claude-harness/skills/request-map/SKILL.md` 「틀과 저장」 · 재시도 상한
- `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`의 그림 id(`fig-ch-1` · `fig-ch-4` 등, 고치지 않음)

## 의도

- 채우는 수용 조건: AC-8 — 페이지 지도 몫을 지운 뒤 그림 id도 같이 당기고, 지운 결과를 검사한다

## 작업

1. 「틀과 저장」 2번 마지막 문장(당기는 목록)에 그림 id `fig-ch-N`을 더한다.
2. 「틀과 저장」에 저장 뒤 번호를 더한다: `python3 "${CLAUDE_PLUGIN_ROOT}/skills/tutorial/scripts/part_check.py" <경로> --drop page-map`. 종료 1이면 틀에서 다시 한 번 쓰고 다시 부른다. 그래도 종료 1이면 파일은 두고 결과 첫 줄에 「고정 표시 수 다름: <출력 줄>」.
3. 재시도 상한 줄에 고정 표시 검사(다시 쓰기 1회)를 더한다.

## Acceptance Criteria

- tdd false: 스킬 글만 바뀐다. 검증 세션이 grep으로 본다: `fig-ch-N` ≥ 1 · `part_check.py` ≥ 1 · `--drop page-map` ≥ 1 · 「고정 표시 수 다름」 ≥ 1
- `bash hooks/test.sh --since <step 4 시작 sha>` 통과

## 검증 절차

1. 검증 세션이 grep과 AC 명령, 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 4에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- request-map 글의 다른 절과 튜토리얼 틀은 고치지 않는다.
