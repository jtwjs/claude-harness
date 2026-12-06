# Step 1: entry-split

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」, `.claude/rules/non-obvious-patterns.md`
- docs/slim-2026-12-06/PRD.md · ARCHITECTURE.md · ADR.md(ADR-046)
- docs/slim-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」의 「옮길 줄 지도」 · 「단계 표 칸」 (이 step의 정본)
- plugins/claude-harness/skills/sdd/SKILL.md · references/design.md · references/reflect.md (옮기는 원본)
- plugins/claude-harness/skills/sdd/scripts/design_doc_check.py 22 · 38~41줄 (design.md 「**설계서 틀**」 블록을 경로로 읽는다 — 그 블록을 옮기지 않는다)
- hooks/tests/sdd-entry-size.sh (검증 세션이 테스트 커밋에 넣는다 — 고치지 않는다)
- evals/README.md 15 · 79줄

## 의도

- 채우는 수용 조건: AC-1 · AC-2(크기 시험이 판정) · AC-3 · AC-4 · AC-5 · AC-6 · AC-7(검증 세션이 판정 때 확인) — 첫 판단에 쓰지 않는 글을 단계 참고 문서로 옮겨 첫 진입 묶음을 줄인다
- 사용자 지시 먼저 문단 · 질문지 순서 줄 · 세 장 저장 경로 칸은 step 2다. 이 step에서 쓰지 않는다

## 작업

- 새 파일 넷: `plugins/claude-harness/skills/sdd/references/interview.md` · `implement.md` · `review.md` · `ship.md`. 설계서 「옮길 줄 지도」 표대로 줄을 옮긴다. 글자는 바꾸지 않는다. 바꾸는 것은 표 「바꾸는 것」 칸의 파일 사이 가리킴뿐이다
- 옮긴 절의 제목 글자를 바꾸지 않는다: 「구현 세션 열기 (나눔 모드)」 · 「병렬 갈래 (나눔 모드)」 · 「② IMPLEMENT」 · 「③ REVIEW」 · 「④ REFLECT — 출구 조건」 · 「⑤ 마무리(SHIP)」. 새 파일 안의 제목 급(`#` 수)은 그 파일에 맞게 정해도 된다
- `implement.md`에는 SKILL.md 37 · 39줄을 새 제목 「나눔 모드 차례와 테스트 실행」 아래에 두고, 그 뒤에 병렬 갈래 · 구현 세션 열기 · ② IMPLEMENT 순서로 둔다
- 각 새 파일 맨 위에 제목 한 줄과 「`sdd` <단계>에 들어갈 때 읽는다」 한 줄을 둔다
- `references/design.md`: 1~38줄을 빼고, 맨 위에 제목과 머리 두 줄(무엇이 남았나: 설계서 · 세 장 · Readiness / 인터뷰의 크기 · 순서 · 렌즈는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md`)을 둔다. 「**설계서 틀**」 줄과 그 뒤 첫 ` ```markdown ` 블록은 한 글자도 바꾸지 않는다
- `references/reflect.md`: 끝에 SKILL.md 132~134줄(「④ REFLECT — 출구 조건」)을 붙인다. 29줄의 `sdd` 「② IMPLEMENT」 5 → `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「② IMPLEMENT」 5
- `SKILL.md`: 옮긴 줄을 뺀다. 남는 것: 1~27 · 28 · 30~35 · 41 · 58~71 · 73~77 · 146~150줄. 14줄 한 줄 흐름의 DESIGN 경로를 interview(인터뷰) → design(설계서)로 바꾼다. 35줄 표 뒤에 한 줄(나눔 모드의 차례 · 테스트 실행 경계 · 병렬 갈래 · 구현 세션 열기는 implement.md). 단계 표 칸은 설계서 「단계 표 칸」대로(이 step은 「세 장 저장 경로」 칸을 바꾸지 않는다). 148줄 「「② IMPLEMENT」의 그 자리부터」 → implement.md
- SKILL.md가 단계 참고 문서를 가리킬 때는 늘 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/<이름>.md` 꼴로 쓴다(크기 시험이 이 꼴만 찾는다)
- `evals/README.md` 15 · 79줄: `skills/sdd/references/design.md` → `skills/sdd/references/interview.md`. 다른 줄은 건드리지 않는다(트랙 예외, 지휘 판정 2026-12-06)
- 첫 진입 묶음 상한 값은 ADR-046 참조. 묶음이 상한을 넘으면 글을 더 옮기지 말고 멈추고 이유를 검증 세션에 보낸다(어느 줄을 더 옮길지는 설계 결정이다)

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋>` 통과(`.claude/harness.json` `verify.$step.test`) — 검증 세션이 판정한다
- `python3 plugins/claude-harness/skills/sdd/scripts/design_doc_check.py docs/slim-2026-12-06/DESIGN-DOC.md` → `칸 순서 통과: 19칸`
- 엣지 5축:
  - 빈 값·경계: `sdd 첫 진입 묶음 글자 합 ≤ 13000`
  - 비정상 입력: 해당 없음: 입력은 레포 안 고정 파일 네 개뿐이다
  - 실패 경로: `sdd references 연결: 가리킨 파일이 다 있고 폴더의 .md가 다 가리켜졌다`
  - 상태 전이: 해당 없음: 상태가 없는 글 검사다
  - 동시성: 해당 없음: 한 프로세스가 파일을 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 검증 세션이 판정 때 더 본다: 옮긴 줄 대조(AC-3, 옛 커밋 줄 → 새 파일 줄, 가리킴 고친 줄 말고 글자 같음 · 빠진 줄 0) · 단계 표 칸(AC-4) · 이름 인용 7가지가 SKILL.md에 있음(AC-5) · 🙋 칸 항목 수와 「애매하면」 문장 수가 옮기기 전과 같음(AC-7)
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/slim/index.json`의 step 1에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 다른 스킬 · 원칙 · 템플릿 · 판정 스크립트 · 훅의 글을 고치지 않는다(이름 인용은 SKILL.md 단계 표가 받는다). `evals/README.md`는 15 · 79줄만
- 옮기는 글의 뜻 · 문장을 다듬지 않는다(외과적 수정). 사용자 지시 먼저 문단은 step 2다
