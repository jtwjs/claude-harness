# Step 2: seat-template

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/design-flow-2026-12-02/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」 step 2 행)
- `plugins/claude-harness/templates/seat/.claude/settings.json` · `plugins/claude-harness/templates/seat/CLAUDE.md.tmpl` (고칠 파일)
- `hooks/tests/test_seat_setup.py` (검증 세션이 고친 테스트. 고치지 않는다)
- `plugins/claude-harness/skills/harness-init/scripts/seat_setup.py` (템플릿을 까는 법. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-9, AC-7(지휘 자리 `CLAUDE.md` 부분)
- 이유: 새 지휘 자리가 ADR-031의 지휘 effort로 시작하고, 지휘 자리 `docs/`에 설계서를 두지 않는다는 것을 설치되는 안내문이 말해야 한다.

## 작업

평범한 문장으로 쓴다. 특정 터미널 도구 이름 · 개인 경로를 쓰지 않는다.

1. `plugins/claude-harness/templates/seat/.claude/settings.json`: `effortLevel` 값을 ADR-031 「결정」 7의 지휘 값으로 바꾼다. 다른 키는 건드리지 않는다.
2. `plugins/claude-harness/templates/seat/CLAUDE.md.tmpl`:
   - 「설계서와 보고서 같은 임시 문서는 이 폴더의 `docs/`에 둔다 …」 줄을 「보고서 · 진행판 같은 오케스트레이션 임시 문서만 이 폴더의 `docs/`에 둔다. 설계서는 그 레포의 기능 폴더에 있고, 창구 세션이 쓴다. 작업이 끝나면 `conductor` 스킬의 「끝난 문서는 치운다」를 따른다」로 바꾼다.
   - 「절차를 찾는 표」의 「설계서를 쓴다」 행을 「설계서를 화면에 연다 · 창구 세션의 설계서 보고를 받는다 | `claude-harness:conductor` 스킬 「상황 → 절」 표의 §1」로 바꾼다.
   - `{{IMPORTS}}` 자리 표시와 다른 줄은 그대로 둔다.

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과(`seat-setup` 포함)
- `grep -n '설계서와 보고서' plugins/claude-harness/templates/seat/CLAUDE.md.tmpl` 0건
- 엣지 5축:
  - 빈 값·경계: 새 지휘 자리 기대값을 바꾼 기존 테스트 둘(`test_seat_setup.py` 175 · 193줄의 `effortLevel` 단언)
  - 비정상 입력: 해당 없음: 설치 스크립트를 바꾸지 않는다
  - 실패 경로: 해당 없음: 같은 이유
  - 상태 전이: 사용자가 바꾼 값이 남는 기존 테스트(`test_seat_setup.py` 405~433줄, 그대로)
  - 동시성: 해당 없음: 동시 실행이 없다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. `docs/design-flow-2026-12-02/ARCHITECTURE.md` 「불변 규칙」(effort 값이 박히는 곳은 템플릿 설정 하나)과 대조한다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/design-flow/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `seat_setup.py`도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래 · 실제 지휘 폴더 · 세컨드브레인을 읽거나 쓰지 않는다. 직접 돌려 볼 때는 임시 `HOME`을 쓴다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
