# Step 2: learn-template

## 읽어야 할 파일

- CLAUDE.md, `docs/efg-2026-12-10/PRD.md`(AC-1) · `ARCHITECTURE.md`(불변 규칙) · `ADR.md`(ADR-054 결정 4) · `DESIGN-DOC.md` 「10. 상세 설계」의 「학습용 틀」 절(첫 `<style>`에 더할 것 · 본문 장 뼈대)
- 고칠 파일: `plugins/claude-harness/skills/explain/assets/learn-template.html`
- 이름 규칙의 바탕: `docs/elq-2026-12-10/ADR.md`(ADR-051 결정 3 — 공용 부분 기존 이름은 바꾸거나 지우지 않는다)
- 지금 모양 규칙: `plugins/claude-harness/skills/explain/references/learn-look.md`(색은 CSS 변수로만) · `references/figure-kinds.md`(부품 꼴)
- 끼워 쓰는 쪽(읽기만): `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html` — 새 클래스가 여기 클래스와 겹치면 안 된다
- 검증 세션이 넘긴 테스트 `hooks/tests/explain-learn-check.sh`의 `learn_check_template_ok`

## 의도

- 채우는 수용 조건: AC-1 — 틀을 복사해 채운 결과가 검사 구조를 그대로 갖게 한다(배역표 · 비유 그림 · 목적지 앵커 · 층 첫 장 앵커 콜백 · 그림 콜백 · 주장형 제목 · 면접 두 장 · 회수 장 · 「~같다」 칸)

## 작업

1. 첫 `<style>`에 `DESIGN-DOC.md` 「10. 상세 설계」 「학습용 틀」 절의 CSS를 더한다. 색 값은 두 번째 `:root` 블록 안에서만 쓴다(배역 색 넷). 다른 규칙은 변수만 쓴다.
2. 기존 선택자는 바꾸지 않는다. 예외 하나: 도착 표 `.arrive tr.filled td:last-child`를 `td:nth-of-type(3)`으로 바꾸고, 폰 폭 블록에 `td:nth-of-type(4)::before { content: "~같다"; }`를 더한다.
3. 새 클래스 이름은 `fg-` 부품이거나 `cast` · `who` · `lb` · `slide-claim` · `map-like` · `fg-yes` · `fg-no`다. tutorial 틀에 있는 클래스 이름(`claim` 포함)을 새로 쓰지 않는다.
4. 본문에 「학습용 틀」 절의 장 뼈대를 넣는다. 칸 id와 순서는 그대로다. 채울 자리는 지금 틀처럼 `<!-- 채움: … -->` 주석으로 둔다. 새 그림 id는 `fig-analogy` · `fig-anchor` · `fig-concept-anchor` · `fig-principle-anchor` · `fig-application-anchor` · `fig-principle-callback` · `fig-application-callback` · `fig-final-anchor-1` · `-2` · `-3`이다.
5. 틀에서 글 비유 단락 `p.analogy`(주석 안 예시 포함)를 뺀다. `.analogy` CSS는 남긴다.
6. 문항 수 · `data-n` 번호 · `data-layer` · 결과 줄 · 도착 표 `tr[data-row]` 값은 그대로다(문항은 11개 그대로).
7. 틀 `<script>`는 한 글자도 바꾸지 않는다.
8. 끝내기 전에 `div` · `section` · `figure` 태그의 여는 수와 닫는 수가 같은지 센다(짧은 `python3 -c`로 된다). 틀 크기 전후(바이트)를 끝 메시지에 쓴다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 2 시작 sha>` 통과 — 검증 세션이 판정한다(`tests_unchanged.py` · `tests_pass.py`)
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 틀 하나를 통째로 넘기는 정상 경우만 있다
  - 비정상 입력: 해당 없음: 같다
  - 실패 경로: 해당 없음: 갈래별 실패는 step 1 테스트가 덮는다
  - 상태 전이: 해당 없음: 정적 파일이다
  - 동시성: 해당 없음
- 그 밖 테스트 이름: `learn_check_template_ok`(AC-1)
- 검증 세션이 따로 본다: `<script>` 블록이 974d440과 글자 그대로 같다 · 문항 `.q[data-n]` 11개 · 기존 클래스 · id 지운 것 0 · tutorial 틀 클래스와 새 클래스 겹침 0

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. `ARCHITECTURE.md` 불변 규칙 대조(기존 이름 · 칸 id · 결과 줄 · 도착 표 하나).
3. 결과는 검증 세션이 `phases/efg/index.json` step 2에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- tutorial · request-map 파일과 스킬 글은 고치지 않는다(스킬 글은 step 3 몫, tutorial · request-map은 소유 경로 밖). `learn_check.py`도 고치지 않는다(틀이 검사에 안 맞으면 멈추고 이유를 검증 세션에 보낸다).
