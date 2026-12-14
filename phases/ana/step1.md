# Step 1: check-trace

## 읽어야 할 파일

- CLAUDE.md, docs/ana-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-059 결정 3 · 5 · 7이 이 step의 정본이다. 줄 꼴은 DESIGN-DOC.md 「10. 상세 설계」의 「검사 줄 꼴」)
- `plugins/claude-harness/skills/explain/scripts/learn_check.py` (`check()` 의 `analogy` · `like` 갈래, `kid_lines()`, `BRANCHES`, docstring)
- `plugins/claude-harness/skills/explain/references/learn-look.md:110-118` (단계 범위 꼴 `3` · `2-4` · `4-` · `1,3`)
- 테스트: `hooks/tests/explain-learn-check.sh` (검증 세션이 이 step 테스트 커밋에서 견본을 새 꼴로 바꾼다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-7 · AC-8 · AC-9 · AC-10 · AC-13 — 저장 직후 검사가 세 자리 실물 그림 · 그 꼴 · 비유 이유 표시와 짝 · 「한 장면」 칸을 센다

## 작업

- `learn_check.py` 학습용 꼴 `check()`만 바꾼다. 주간 꼴(`check_weekly`) · `TreeBuilder` · `Node` · `main()` · 종료 코드는 그대로다(`learn_shot.py`가 `TreeBuilder`를 불러 쓴다)
- `BRANCHES` 차례: `title` · `chars` · `claim` · `cast` · `callback` · `anchor` · `trace` · `analogy` · `stack` · `like` · `terms`(`trace`가 새 갈래)
- 범위 꼴 읽기 함수 하나(예: `covers(spec, k) -> bool`): `,`로 나눈 조각마다 `a` · `a-b` · `a-`를 읽어 k를 덮으면 참. 공백 · 숫자 아님은 거짓
- `trace` 갈래(ADR-059 결정 3): `figure.fig[data-kind="trace"]` 중 `data-callback` 없는 것만 센다
  - 자리: `#big` 안에 하나도 없으면 `trace: 큰 그림 칸에 실물 단계 그림(data-kind=trace) 없음`. `section.layer#concept` · `#principle` 안에 없으면 `trace: <층 id> 층에 실물 단계 그림 없음`. 응용 층은 보지 않는다
  - 그림마다(줄 꼴은 DESIGN-DOC 10 그대로): 영역 상자 `.tr-zone` 2개 이상 · 이름 없는 상자 0개(이름 있음 = `data-zone`을 앞뒤 공백 떼고 비지 않음 + 그 상자 안 `.tr-zone-k` 글(공백을 하나로)이 그 값과 같음) · `.code` 안 `.ln` 2개 이상 · `data-steps` 정수 2 이상 · 단계 1~N마다 `data-hl`이 그 단계를 덮는 `.ln`가 하나 이상(없는 단계마다 한 줄) · `.tr-zone` 안 `data-on`을 단 `.tr-tok` 1개 이상
  - `data-steps`가 2 미만이거나 숫자가 아니면 단계별 줄은 내지 않고 단계 줄 하나만 낸다
- `analogy` 갈래(ADR-059 결정 5):
  - 지운다: 「큰 그림 칸에 비유 그림 없음」 · 「<층> 층에 비유 그림 없음」 두 자리 줄, `kid_lines()`의 쉬운 말 조각 줄 셋(조각 없는 단계 · 이으면 다름 · 12살 단락 없음). `ANALOGY_LAYERS`가 남은 쓸 곳이 없으면 지운다
  - 남긴다: 깨지는 곳(`p.fg-limit`) 없음 줄 · 옛 틀 · 사물 수 · 실제 이름(`data-real`) · 다리에 없는 실제 이름 · 장면 뼈대 같음 · 글 비유 단락 줄
  - 더한다(콜백 아닌 비유 그림마다): `data-why`가 `scale` · `invisible` · `asked` 중 하나가 아니면(없음 포함) 이유 줄. `data-for`가 없거나 비면 짝 없음 줄. 있으면 그 id의 `figure.fig`가 없거나 `data-kind`가 `trace`가 아니면 「실물 단계 그림이 아님」 줄, 있고 `trace`인데 문서 차례가 비유보다 뒤면 「뒤에 있음」 줄
- `like` 갈래(ADR-059 결정 7): 지도 행마다 `span.map-like`가 있고 그 글(앞뒤 공백 뗀 것)이 `장면:`으로 시작해야 한다. 아니면 `like: 지도 i번째 행에 「한 장면」(span.map-like 「장면:」) 없음`. 도착 표 `thead` 칸 중 글이 「한 장면」인 칸이 없으면 `like: 도착 표에 「한 장면」 열 없음`. 칸 4개 줄은 그대로
- docstring: 갈래 목록에 `trace`, `analogy` · `like` 설명을 새 뜻으로. 정본 줄에 「실물 단계 그림 · 비유 이유 표시 · 짝 · 한 장면은 하네스 레포 ADR-059(0.72.0)」. ADR-057 쉬운 말 조각 줄은 「ADR-059가 지웠다」로
- 가린 샘플(실물 그림 하나, 테스트 견본도 이 꼴):

  ```html
  <figure class="fig" id="fig-concept-trace" data-kind="trace" data-steps="2">
    <div class="fig-body split"><div class="code"><span class="ln" data-n="1" data-hl="1"><span class="t">a()</span></span><span class="ln" data-n="2" data-hl="2-"><span class="t">b()</span></span></div>
    <div class="tr-zones"><div class="tr-zone" data-zone="Call Stack"><p class="tr-zone-k">Call Stack</p><span class="tr-tok grow" data-on="1">a</span></div>
    <div class="tr-zone" data-zone="Web API"><p class="tr-zone-k">Web API</p><span class="tr-tok grow" data-on="2-">a</span></div></div></div>
    <ol class="cap"><li data-on="1">하나</li><li data-on="2">둘</li></ol></figure>
  ```

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_check_trace_one_zone_fails` · `learn_check_trace_zone_name_empty_fails` · `learn_check_like_old_header_fails`
  - 비정상 입력: `learn_check_analogy_why_bad_fails` · `learn_check_analogy_for_not_trace_fails`
  - 실패 경로: `learn_check_trace_slot_big_fails` · `learn_check_trace_slot_concept_fails` · `learn_check_trace_step_line_missing_fails` · `learn_check_trace_no_token_fails` · `learn_check_analogy_why_missing_fails` · `learn_check_analogy_for_missing_fails` · `learn_check_analogy_for_after_fails` · `learn_check_analogy_limit_missing_fails` · `learn_check_like_map_missing_fails`
  - 상태 전이: `learn_check_fixture_ok` · `learn_check_analogy_ok` · `learn_check_trace_callback_skipped_ok` · 주간 꼴 기존 테스트(`explain-weekly.sh`) 그대로 통과
  - 동시성: 해당 없음: 파일을 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/ana-2026-12-14/ARCHITECTURE.md` 「경계 · 의존 방향」 둘째 줄 · 「불변 규칙」 둘째 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ana/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step은 `learn_check.py`만 고친다. 틀 · 규칙 글 · `learn_shot.py`는 step 2 · 3이다. 주간 꼴 갈래를 바꿔야 한다고 보면 멈추고 검증 세션에 보낸다.
