# Step 1: learn-check-script

## 읽어야 할 파일

- CLAUDE.md, `docs/efg-2026-12-10/PRD.md`(AC-2~8) · `ARCHITECTURE.md` · `ADR.md`(ADR-054) · `DESIGN-DOC.md` 「10. 상세 설계」의 「검사 스크립트」 절(부르는 꼴 · 종료 · 층 · 장 제목 · 갈래 표)
- 따라야 할 꼴: `plugins/claude-harness/skills/explain/scripts/learn_path.py`(독스트링에 Usage · Exit, stderr 한 줄 이유, 표준 라이브러리만) · `plugins/claude-harness/skills/tutorial/scripts/part_check.py`(HTML을 읽어 세는 작은 검사)
- 검증 세션이 넘긴 테스트 `hooks/tests/explain-learn-check.sh`(안의 정상 견본 HTML이 모든 갈래를 지나는 최소 꼴이다)

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-7 · AC-8 — 학습용 결과의 셀 수 있는 규칙(장 설명 글 400자 · 주장형 제목 · 배역표 · 그림 콜백 · 목적지 앵커 · 비유 그림 · 띠 합 · 「~같다」 칸)을 저장 뒤 한 번에 잡는다

## 작업

1. `plugins/claude-harness/skills/explain/scripts/learn_check.py`를 새로 만든다. 파이썬 3 표준 라이브러리(`html.parser` 등)만 쓴다. 실행 비트를 준다.
2. 부르는 꼴 · 종료 코드 · 출력 줄 꼴 · 갈래 여덟(`chars` · `claim` · `cast` · `callback` · `anchor` · `analogy` · `stack` · `like`)이 무엇을 세는지는 `DESIGN-DOC.md` 「10. 상세 설계」 갈래 표 그대로다. 독스트링 첫머리에 Usage · 갈래 · Exit를 적는다. 셈 규칙의 정본은 ADR-054 결정 1 · 2다(값을 여기 복사하지 않는다).
3. 파서: `html.parser`로 가벼운 나무(태그 · 속성 · 자식 · 글 · 문서 순서)를 만든다. 빈 요소(`br` `img` `input` `meta` `link` `hr` `wbr` `source` 등)와 SVG 자기 닫힘 요소(`<path .../>` 등)가 나무 깊이를 어긋내지 않게 한다. 주석은 무시한다. 클래스는 공백으로 나눈 낱말로 맞춘다(`class="slide narrow"`는 `slide`다).
4. `chars` 셈: 장(`.slide`) 안 글 가운데 조상에 `figure.fig`가 있는 글 · `<script>` · `<style>` 안 글은 빼고, 글 덩어리마다 `strip()` 한 길이를 더한다. 문자 참조(`&lt;` 등)는 풀어서 한 글자로 센다(`convert_charrefs=True`). 장 안에 `.q` 또는 `.pre-reveal` 요소가 있거나 장이 `#sources` · `#result` 안이면 세지 않는다.
5. 걸린 줄은 갈래 표 순서(`chars` → `like`)로, 갈래 안에서는 문서 순서로 낸다.
6. 바꾸지 않는 규칙:
   - 인자로 받은 파일 하나만 읽는다. 어떤 파일도 쓰지 않는다.
   - stderr 오류 줄에는 파일 이름(경로 마지막 조각)만 쓴다. 절대 경로를 내지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 1 시작 sha>` 통과 — 검증 세션이 판정한다(`tests_unchanged.py` · `tests_pass.py`)
- 엣지 5축:
  - 빈 값·경계: `learn_check_chars_401_fails`(400 경계 바로 위) · `learn_check_anchor_11_lines_fails`(10줄 경계 바로 위) · `learn_check_cast_one_item_fails`(2개 경계 바로 아래)
  - 비정상 입력: `learn_check_callback_dangling_fails`(문서에 없는 id)
  - 실패 경로: `learn_check_callback_missing_fails` · `learn_check_anchor_layer_missing_fails` · `learn_check_anchor_final_missing_fails` · `learn_check_cast_layer_missing_fails` · `learn_check_stack_sum_fails` · `learn_check_like_map_missing_fails` · `learn_check_like_arrive_missing_fails` · `learn_check_claim_missing_fails` · `learn_check_analogy_missing_fails`
  - 상태 전이: 해당 없음: 상태를 남기지 않는다
  - 동시성: 해당 없음: 한 번 실행하고 끝난다
- 그 밖 테스트 이름(통과시킬 입력, 「필요한 테스트」 (바) 실제로 겪은 문제 = 장 글자 1,118 · 1,280자의 짝): `learn_check_fixture_ok` · `learn_check_figure_text_not_counted` · `learn_check_quiz_slide_not_counted`

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. `ARCHITECTURE.md` 경계 대조: 개발 쪽 파일을 불러오지 않음 · 쓰는 파일 0 · 읽는 파일은 인자 하나.
3. 결과는 검증 세션이 `phases/efg/index.json` step 1에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 학습용 틀 · 스킬 글은 고치지 않는다(step 2 · 3 몫). 저장 폴더의 실제 학습용 결과를 열지 않는다.
