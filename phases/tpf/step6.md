# Step 6: learn-template-lock

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-11 · AC-12, 「결정」 tpf-pretest-lock) · `DESIGN-DOC.md` 「10. 상세 설계」의 학습용 틀 · `learn_path.py` 줄
- `plugins/claude-harness/skills/explain/assets/learn-template.html` 1210~1300줄(`deckView` · `reveal` · `lrn:slide` 처리)과 455~490줄(복습 칸 주석)
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` 독스트링과 164줄 근처 주석

## 의도

- 채우는 수용 조건: AC-11 · AC-12 — 「전체 보기」에서 가는 길에 따라 사전 시험 결과가 갈리지 않게 하고, 「원본」 이름 섞임을 없앤다

## 작업

1. `lrn:slide` 처리에서 장 안 `.pre-reveal[data-q]`를 열 때, `!deckView()`이고 `pre[n].pick === null`이면 그 문항은 잠그지도 열지도 않는다(건너뛴다). 그 밖 동작은 그대로다. 한 장씩 보기에서 안 푼 문항의 정답 장에 가면 지금처럼 잠그고 「안 풀었음」을 연다.
2. 그 처리 위 주석을 바뀐 동작에 맞춘다(한 줄).
3. 복습 칸 주석(461 · 468 · 484줄 근처)의 「원본 HTML」 · 「원본 파일 이름」을 「문항을 처음 낸 HTML」 · 「그 HTML 파일 이름」으로 바꾼다. 해설 안 링크 글 안내(「<원본 파일 이름>의 그림」)도 같은 이름으로 바꾼다.
4. `learn_path.py` 주석의 「짝 원본」 두 곳을 「짝 HTML」로 바꾼다. 코드는 고치지 않는다.

## Acceptance Criteria

- tdd false: 레포에 브라우저 테스트 장치가 없다. 검증 세션이 헤드리스 Chrome으로 AC-11을 본다(학습용 HTML 하나: 사전 시험 1문항 + 정답 장 + 페이지 안 링크). 전체 보기에서 링크로 정답 장 → 보기 버튼 눌림 · 안내 글 그대로 → 고름 → 판정 1 · 한 장씩 보기에서 안 푼 채 정답 장 → 「안 풀었음」 · 콘솔 오류 0
- grep: 틀과 `learn_path.py`에 「짝 원본」 0 · 틀 복습 칸 주석에 「원본 HTML」 0 · `<script>` 블록 수 그대로 · `lrn:slide` · `deckView` 이름 그대로
- `bash hooks/test.sh --since <step 6 시작 sha>` 통과(`explain-learn-path.sh` 포함)

## 검증 절차

1. 검증 세션이 헤드리스 확인 · grep · AC 명령, 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 6에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 학습용 틀 첫 `<style>` · `<script>`의 함수 · 이벤트 이름을 바꾸거나 지우지 않는다(계약 경로). `learn_path.py` 코드는 고치지 않는다. explain SKILL.md · learn-look.md는 고치지 않는다.
