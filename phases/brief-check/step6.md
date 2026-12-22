# Step 6: baseline-check

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-9 · AC-32 · AC-33
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-11 · 「코드 지도」의 `baseline_check.py` · `gate.py` · 「상세 설계」의 「기준선 검사」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-103 사람의 기준을 설계서 맨 앞에 먼저 받는다
- plugins/claude-harness/skills/sdd/scripts/gate.py (통째로)
- plugins/claude-harness/skills/sdd/scripts/design_doc_check.py (제목과 코드 울타리를 읽는 함수를 다시 쓴다)
- docs/plans/pmt-handoff-2026-12-23/DESIGN-DOC.md: 맨 앞 「기준선」 · 「추정 모음」 두 칸만(실제 꼴의 본보기)

## 의도

- 채우는 수용 조건: AC-8 · AC-9 · AC-32 · AC-33 — 기준선 칸이 비었거나 사용자만 아는 뜻이 열려 있으면 설계가 확정되지 않게 한다

## 작업

- 새 파일 `plugins/claude-harness/skills/sdd/scripts/baseline_check.py`. 부르는 꼴: `baseline_check.py <설계서.md> [--brief <지시문.md>]`
- 설계서에 `## 기준선` 제목이 없으면 검사하지 않는다: 「기준선 칸 없음: 검사하지 않는다」 · 종료 0
- 보는 것
  - 기준선 칸의 본문이 비었다 → 실패. 본문이 「없음: <이유>」면 통과
  - 기준선 칸의 「이것이 할 일」로 시작하는 목록 줄의 첫 괄호 안에 셋이 다 있어야 한다: 누가 썼는지(「쓰고」나 「씀」이 든 구절) · 「사용자가 동의」 · 날짜(`YYYY-MM-DD`). 하나라도 없으면 실패(R-11). 「(사용자, 날짜)」만 있는 꼴은 실패다. 「동의 기다림」처럼 「사용자가 동의」 글자가 없는 표시도 실패다. 그 줄이 정돈한 글인지 사용자가 친 글인지는 이 검사가 가리지 않는다
  - `## 추정 모음` 칸에서 「사용자만 아는 뜻」으로 시작하는 줄부터 다음 빈 줄 뒤 목록이 끝날 때까지의 `- [ ]` 줄 수가 0이 아니다 → 열린 줄 수를 내고 실패. 「추정 모음」 칸이 없으면 이 항목은 건너뛴다
  - `--brief`를 받았으면: 지시문 표의 「의도」 줄 값에서 `기준:` 뒤의 글과, 설계서 기준선의 「이것이 할 일」 줄에서 괄호와 콜론 뒤의 글이 글자가 같은지 본다. 다르면 두 줄을 나란히 내고 실패. 지시문에 기준 줄이 없거나 「없음」이면 견주지 않는다
- 종료 코드: 0 통과 · 1 실패(까닭을 한 줄씩 표준 출력) · 2 설계서를 못 읽음
- `gate.py`: `main`에서 설계 폴더에 `DESIGN-DOC.md`가 있으면 `baseline_check`의 판정 함수를 불러(지시문 없이) 실패 줄을 `errors`와 같은 자리에 「기준선: <줄>」로 더한다. 실패가 있으면 지금처럼 종료 2이고 첫 줄 까닭에 「기준선」을 더한다. 설계서가 없거나 기준선 칸이 없으면 지금과 글자가 같은 출력이어야 한다
- 가린 샘플(설계서 앞부분)

  ```
  ## 기준선

  - 이것이 할 일(지휘가 쓰고 사용자가 동의, 2026-01-02): 가나다를 한다

  ## 추정 모음

  사용자만 아는 뜻

  - [x] 가는 어디까지인가 → 나까지다 (사용자, 2026-01-02)
  - [ ] 다는 누가 정하나 → 모름
  ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- 검증 세션이 임시 폴더의 설계서로 AC-8 · 9 · 32 · 33을 돌린다
- `python3 plugins/claude-harness/skills/sdd/scripts/gate.py docs/plans/pmt-handoff-2026-12-23` 종료 0. 이 작업의 설계서 기준선이 「동의 기다림」 표시면 종료 2가 맞다. 그때는 검증 세션이 지휘의 동의 알림을 받아 표시를 고친 뒤 다시 돌린다

## 검증 절차

1. 검증 세션이 위 명령과 「의도」의 수용 조건을 임시 폴더에서 돌린다. 구현 세션은 문법 검사만 돌려도 된다
2. `docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md`의 「경계 · 의존 방향」과 적힌 불변 규칙에 대조한다
3. 결과는 검증 세션이 `phases/brief-check/index.json`의 이 step에 적는다(`completed` + `summary` · `error` + `error_message` · `blocked` + `blocked_reason`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- `.claude/rules/` · `CLAUDE.md` · `plugins/claude-harness/templates/.claude/rules/`는 고치지 않는다
- 이 레포는 공개다. 사람 이름 · 홈 경로 · 지시문의 글을 코드 · 글 · 커밋에 쓰지 않는다
