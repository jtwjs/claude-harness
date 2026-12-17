# Step 2: entry-card-docs

## 읽어야 할 파일

- CLAUDE.md, docs/cin-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-067 결정 1 ~ 4가 이 step의 계약)
- docs/cin-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」 · 「11. 공통 관심사」
- `plugins/claude-harness/docs/learning-level.md` 전체(카드 꼴 · 「보내기」 정본, ADR-066)
- `plugins/claude-harness/skills/sdd/references/ship.md` 「학습 카드」 줄
- `plugins/claude-harness/agents/code-reviewer.md` 「출력 형식」(1 ~ 6, 6이 결과 줄)
- `plugins/claude-harness/agents/root-cause-debugger.md` 「출력 형식 (항상 이 4단계)」
- `plugins/claude-harness/hooks/lib/review_status.py` 머리 설명(대괄호 번호 `[<7자>-<n>]`와 결과 줄만 읽는다). 고치지 않는다
- `plugins/claude-harness/skills/tutorial/SKILL.md:118`(다른 스킬이 정본을 가리키는 한 줄 꼴)

## 의도

- 채우는 수용 조건: AC-2 · AC-3 — 입구 다섯의 정본 절과, 그 절을 가리키는 글 셋
- `tdd: false` 이유: 글(스킬 · 에이전트 · 문서)만 바뀐다. 레포 「필요한 테스트」 기준(`docs/test-trim-2026-11-30/ADR.md`)의 (가) ~ (바)에 들지 않는다. 검증 세션이 ③ REVIEW에서 `grep` 출력으로 확인한다

## 작업

글을 고칠 때 두 규칙을 지킨다: (1) 범위 · 보고 형식 · 재시도 상한 · 애매할 때 기본값을 적는다 (2) 강조 낱말 대신 평이한 문장으로 쓴다.

- `plugins/claude-harness/docs/learning-level.md`
  - 머리말(3행)의 「카드를 내는 곳」 목록 뒤에 입구 다섯을 더한다(「입구 카드」 절을 가리킨다)
  - 「보내기」 절 앞에 새 절 `## 입구 카드`를 둔다. 내용:
    - 한 줄: 입구 카드는 「카드 꼴」 그대로이고, `source_kind`만 입구 이름이다. 한 입구는 한 번에 한 장, 확정된 것만 낸다(설계서 entry-when, 사용자 결정)
    - 표 한 개. 열: `source_kind` · 언제 낸다 · 안 낸다 · 누가 쓰고 보내나 · 작업 요약 · 개념 고르는 곳. 행 다섯(`review` · `design` · `adr` · `pitfall` · `root-cause`). 값은 DESIGN-DOC 「8. 상황별 동작」 표를 옮긴다
      - `review`: `sdd` ⑤ 마무리, ③ REVIEW 한 바퀴에서 고친 🔴 · 🟡가 하나 이상 / 고친 지적이 없다 · 오탐만 / 검증 세션(혼자면 그 세션) / 고친 지적 줄의 「문제」 부분 글자 그대로 1 ~ 3줄 / 그 지적들이 기대는 기술 1 ~ 3개, `code-reviewer` 「카드 재료」에서
      - `design`: `sdd` ⑤, 설계서 「고른 안과 버린 안」에 버린 안이 있는 기술 선택이 있다 / 없다 · 설계서가 없다 / 같음 / 설계서 「1. 한 줄 요약」 글자 그대로 / 고른 안 · 버린 안이 갈린 기술
      - `adr`: `sdd` ⑤, 이 작업에 ADR 블록이 있다 / 없다 / 같음 / ADR 제목 줄 글자 그대로(블록이 여럿이면 3개까지) / ADR 「대안」에서 갈린 기술
      - `pitfall`: `sdd` ⑤, ④ REFLECT에서 `non-obvious-patterns.md`에 더한 줄이 있다(나눔 모드는 PR에 실은 규칙 diff) / 후보만 보고됐다 / 같음 / 더한 줄 글자 그대로(3줄까지) / 함정이 기대는 기술
      - `root-cause`: `root-cause-debugger` 보고가 근본 원인을 확정했다, 그 자리에서(지휘 · `sdd` 밖 포함) / 가설만 냈다 / 에이전트를 부른 메인 세션 / 보고 「근본 원인」의 지목 원인 한 줄 / 「카드 재료」에서. `pr`은 지금 브랜치에 열린 PR 번호, 없으면 `-`
    - 「카드 재료」 꼴: 서브에이전트 보고 끝 칸이다. 첫 줄 `카드 재료`, 그 아래 개념 후보마다 한 줄 `- <개념 이름> — <파일:줄> — <안 쓰면 생기는 일>`, 1 ~ 3줄. 대괄호 번호(`[abc1234-1]` 꼴)를 쓰지 않는다 — 끝 훅이 대괄호 번호를 지적으로 센다. 에이전트는 카드를 쓰지도 보내지도 않는다. 열쇠 · 보내기는 부른 메인 세션 몫이다(ADR-067 결정 1 · 2)
    - 재료가 없을 때: 부른 세션이 보고 본문(지적 줄 · 근본 원인)에서 개념을 고른다
    - 순서: `sdd` ⑤는 `sdd` 카드를 보낸 뒤 `review` · `design` · `adr` · `pitfall` 순으로 낼 때인지 보고, 낼 카드마다 「보내기」를 한 번씩 돈다. 결과 줄은 카드마다 하나다(ADR-067 결정 4)
    - 겹침: 같은 개념이 `sdd` 카드와 입구 카드에 다 나와도 둘 다 보낸다. `slug`를 같게 쓴다. 보낸 `slug`를 기억해 빼지 않는다(ADR-067 결정 3)
    - 보안: 작업 요약에는 지적 줄 · 근본 원인의 글만 옮긴다. 돌린 명령의 출력은 옮기지 않는다
  - 「카드 꼴」 · 「기술 카드」 · 「보내기」 절의 내용은 바꾸지 않는다(ADR-066 계약). 바꿔야 한다고 보면 고치지 않고 이유를 검증 세션에 보내고 멈춘다
- `plugins/claude-harness/skills/sdd/references/ship.md` 「학습 카드」 줄 끝에 한 문장: `sdd` 카드를 보낸 뒤 `learning-level.md` 「입구 카드」대로 `review` · `design` · `adr` · `pitfall` 카드를 낼 때인지 보고, 낼 카드마다 같은 「보내기」를 돈다. 형식을 다시 쓰지 않는다
- `plugins/claude-harness/agents/code-reviewer.md` 「출력 형식」: 5(인계 대상)와 6(결과 줄) 사이에 항목 하나 — 「카드 재료」: 🔴 · 🟡가 있을 때만, `$(claude-harness root)/docs/learning-level.md` 「입구 카드」의 꼴로 쓴다. 대괄호 번호를 쓰지 않는다. 카드는 쓰지 않는다. 결과 줄이 보고의 마지막 줄인 것은 그대로다. 번호는 다시 매기되 6의 결과 줄 설명 글자는 바꾸지 않는다
- `plugins/claude-harness/agents/root-cause-debugger.md` 「출력 형식」: 제목은 그대로 두고 4 뒤에 항목 5 — 「카드 재료」: 근본 원인이 확정됐을 때만 쓴다(가설뿐이면 쓰지 않는다). 칸 첫 줄 바로 아래에 「부른 세션: `$(claude-harness root)/docs/learning-level.md` 「입구 카드」대로 `root-cause` 카드를 쓰고 보낸다」 한 줄. 꼴은 그 절. 카드는 쓰지 않는다
  - 제목 「(항상 이 4단계)」는 확정 · 미확정 모두에 4단계가 늘 있다는 뜻이라 둔다. 5는 조건부라고 항목 글에 쓴다
- `hooks/test-map.tsv` · 테스트 파일은 고치지 않는다(글은 `@docs` 묶음이 이미 본다)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(글 묶음 `@docs` 테스트: plugin-paths · sdd-entry-size 등)
- 확인 명령(검증 세션이 ③에서 출력을 붙인다):
  - `grep -n '^## 입구 카드' plugins/claude-harness/docs/learning-level.md` 한 줄
  - `grep -c '입구 카드' plugins/claude-harness/skills/sdd/references/ship.md plugins/claude-harness/agents/code-reviewer.md plugins/claude-harness/agents/root-cause-debugger.md` 셋 다 1 이상
  - `grep -n '카드 재료' plugins/claude-harness/agents/*.md` 두 파일
- 엣지 5축: `tdd: false` step이라 두지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/cin-2026-12-17/ARCHITECTURE.md` 불변 규칙(카드 꼴 · 보내기 그대로 · 결과 줄이 마지막 줄 · 「내 한 줄」 비움) · 경계(에이전트는 보내지 않는다 · 대괄호 번호 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/cin/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 개인 경로 · 지식 저장소 이름 · 참고 앱의 실제 이름을 쓰지 않는다.
- 에이전트 frontmatter(`tools` 등)는 고치지 않는다(ADR-067 결정 2).
