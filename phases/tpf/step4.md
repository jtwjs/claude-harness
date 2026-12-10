# Step 4: tutorial-text

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-6 · AC-7, 「결정」 tpf-script-failure · tpf-part-mismatch · tpf-page-map-gaps) · `DESIGN-DOC.md` 「8. 상황별 동작」 · 「10. 상세 설계」의 스킬 글 절
- `plugins/claude-harness/skills/tutorial/SKILL.md` 전체 · `plugins/claude-harness/skills/tutorial/references/page-map.md` 전체
- step 1 · 2가 만든 `plugins/claude-harness/skills/tutorial/scripts/page_api.py` · `part_check.py`의 독스트링(부르는 꼴만)

## 의도

- 채우는 수용 조건: AC-6 · AC-7 — 에이전트가 스크립트를 부르고, 빈칸 8곳에서 따로 정하지 않게 한다

## 작업

1. `SKILL.md` 「틀과 저장」에 한 번호를 더한다(저장 뒤): `python3 "${CLAUDE_PLUGIN_ROOT}/skills/tutorial/scripts/part_check.py" <경로>`를 부른다. 앱 화면이 없으면 `--drop page-map`을 붙인다. 종료 1이면 틀에서 다시 복사해 한 번 다시 쓰고 다시 부른다. 그래도 종료 1이면 파일은 두고 결과 첫 줄에 「고정 표시 수 다름: <출력 줄>」을 쓴다. 세 번째로 쓰지 않는다.
2. `SKILL.md` 재시도 상한 줄에 두 스크립트를 더한다: 연관 페이지 스크립트는 다시 부르지 않는다(0회) · 고정 표시 검사가 다르면 다시 쓰기 1회.
3. `page-map.md` 「연관 페이지 찾기」 머리에: 셈에 든 페이지 파일로 `python3 "${CLAUDE_PLUGIN_ROOT}/skills/tutorial/scripts/page_api.py" <레포 루트> <페이지 파일 …>`을 한 번 부르고 출력 JSON으로 연관 칸 · 「거의 모든 페이지(8할 이상)가 부르는 API」 줄을 채운다. 페이지 본문 안 레이아웃 이름은 `--skip`, 감싸기 요청 함수는 `--client`로 넘긴다. 손으로 따라가거나 스크립트를 새로 짜지 않는다. 0이 아닌 종료면 다시 부르지 않고 연관 칸마다 「연관 페이지 못 찾음: 스크립트 오류」, 「안 읽은 곳」에 오류 출력 한 줄. 출력 `unresolved`는 「안 읽은 곳」에 쓴다. 기존 규칙 1~10은 스크립트가 따르는 기준으로 남긴다(지우지 않는다).
   - 같은 자리에 두 줄을 더한다: ① 8할 API는 두 페이지 이상이 부르고 셈에 든 페이지의 8할 이상일 때다(규칙 8에 덧붙임) ② API 함수는 요청 클라이언트를 주소 글자(`'/…'` 등)로 부르는 정의다. 주소를 변수로만 넘기는 정의(공용 `get(url)` · 인스턴스 생성 함수)는 감싸기로 보고 안으로 따라간다(규칙 7에 덧붙임). 주소를 변수에 담아 넘기는 API 함수는 빠질 수 있다는 한계도 한 줄로 쓴다.
4. `page-map.md`에 빈칸 8줄을 넣는다(`DESIGN-DOC.md` 「8. 상황별 동작」 그대로, 자리는 해당 절):
   - 「묶기」: 페이지 하나짜리 묶음은 한 화면에 모은다(표 위 「한 쪽짜리 묶음」) · 첫 마디로 묶어도 상자가 12개를 넘으면 페이지가 많은 묶음부터 11개를 상자로, 나머지는 「그 밖」 상자 하나
   - 「페이지 세기」 6번: 「뺀 페이지」 줄 자리를 「페이지 표 아래」에서 「페이지 흐름 그림 아래」로
   - 「이동 증거」: 레이아웃 이동 줄은 보내는 페이지 「레이아웃(파일 이름)」으로 한 행씩, 받는 페이지의 들어오는 곳에 「레이아웃」과 증거
   - 「페이지 표」 연관 페이지 칸: 첫 API 줄은 스크립트 출력 `line`(이 페이지 쪽 사슬에서 API 함수를 부르는 줄) · 연관이 넷 이상이면 다른 묶음 전부일 때 묶음 이름, 그래도 넷 이상이면 셋까지와 「외 N」
   - 「정해진 빈칸 글」 표: 「들어오는 곳: 코드에서 못 찾음」 · 「나가는 곳: 코드에서 못 찾음」(한쪽만 없을 때) · 「다른 묶음에 같은 API를 부르는 페이지 없음」 · 「연관 페이지 못 찾음: 스크립트 오류」
5. 강조 단어 없이 평이한 문장으로 쓴다. 다른 절(렌즈 · 지키는 것 · 장 꼴)은 고치지 않는다.

## Acceptance Criteria

- tdd false: 스킬 글만 바뀐다(레포 「필요한 테스트」 기준 새 테스트 없음). 검증 세션이 grep으로 본다:
  - `grep -c "page_api.py" plugins/claude-harness/skills/tutorial/references/page-map.md` ≥ 1 · `grep -c "part_check.py" plugins/claude-harness/skills/tutorial/SKILL.md` ≥ 1
  - `grep -c "연관 페이지 못 찾음: 스크립트 오류" plugins/claude-harness/skills/tutorial/references/page-map.md` ≥ 1 · `grep -c "고정 표시 수 다름" plugins/claude-harness/skills/tutorial/SKILL.md` ≥ 1
  - 빈칸 8줄 글자(「한 쪽짜리 묶음」 · 「그 밖」 · 「외 N」 · 「다른 묶음에 같은 API를 부르는 페이지 없음」 · 「페이지 흐름 그림 아래」 · 「레이아웃(」 · 「들어오는 곳: 코드에서 못 찾음」 · 첫 API 줄 설명) 각 1 이상, 「페이지 표 아래 한 줄에 「뺀 페이지」 0
- `bash hooks/test.sh --since <step 4 시작 sha>` 통과(`@docs` 묶음)

## 검증 절차

1. 검증 세션이 grep과 AC 명령, 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 4에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 튜토리얼 틀 · request-map 글 · 스크립트는 고치지 않는다.
