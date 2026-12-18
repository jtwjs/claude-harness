# Step 3: identifier-list-path

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/{PRD,ARCHITECTURE,ADR}.md, docs/mrg-2026-12-18/DESIGN-DOC.md 「8. 상황별 동작」(비공개 목록 줄) · 「11. 공통 관심사」 보안 칸
- `docs/hook-authoring.md` — 훅을 고치기 전에 읽는다(고치는 줄에 걸린 기준만 맞춘다)
- `plugins/claude-harness/hooks/identifier-check.sh` — 고칠 파일
- `plugins/claude-harness/hooks/lib/identifier_check.py:87` 근처 docstring — 목록 설명 한 줄
- `plugins/claude-harness/hooks/lib/paths.py` — step 1이 만든 `private-list`. 이 step은 부르기만 한다. 고치지 않는다
- `README.md:98` · `docs/glossary.md:48` — 목록 자리를 적은 글
- `hooks/tests/identifier-check.sh` 「기본 목록 자리」 묶음 — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-3 — 비공개 목록 자리를 계약(`paths.json` `local.*`)에서 풀고, 옛 폴더에만 있으면 그 목록으로 검사하며 옮기라는 안내 한 줄을 낸다(B8). 검사가 꺼지는 쪽으로 바뀌지 않는다

## 작업

- `plugins/claude-harness/hooks/identifier-check.sh`
  - `CLAUDE_PRIVATE_WORDS`가 있으면 지금처럼 그 경로를 쓴다
  - 없으면 `python3 "$(dirname "${BASH_SOURCE[0]}")/lib/paths.py" private-list`의 stdout 한 줄을 목록 경로로 쓴다. 출력이 비면 `HOOK_RESULT=nolist`, 종료 0(지금 「목록 없음」과 같다). 안내 한 줄(stderr)은 그대로 흘려보낸다
  - `python3`가 없으면 지금 경고 줄(`⚠️ identifier-check: python3 없음 …`)과 `HOOK_RESULT=nopython`, 종료 0. 순서가 바뀌어 목록이 없는 맥에서도 이 경고가 날 수 있다(ARCHITECTURE 「ADR 문턱을 넘지 않은 결정」 넷째 줄이 받아들인 대가)
  - `paths.py`가 0이 아닌 종료로 끝나면 `HOOK_RESULT=error`, 종료 0(fail-open, 지금 오류 처리와 같은 방향)
  - 머리 주석의 목록 파일 줄을 「없으면 플러그인 `paths.json` `local.*`의 자리(새 자리 → 옛 자리 순, 옛 자리면 안내 한 줄)」로 고친다. 옛 자리 글자(`claude-dotfiles`)를 이 파일에 두지 않는다
- `identifier_check.py` docstring · `README.md:98` · `docs/glossary.md:48`: 목록 자리를 「`~/.config/claude-harness/company-patterns`(플러그인 `paths.json` `local.*`). 옛 자리 `~/.config/claude-dotfiles/company-patterns`만 있으면 그 목록을 읽고 옮기라고 알린다」로 고친다
- CRITICAL: 표준 라이브러리만 쓴다. 알림 · 안내에 목록 낱말 원문과 홈 절대 경로를 쓰지 않는다(지금 규칙 그대로)
- 이 step은 `paths.py` · `paths.json`을 고치지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `idc-no-list-anywhere-pass`
  - 비정상 입력: 해당 없음: 목록 줄 꼴 검사는 지금 테스트(`idc-list-*`)가 그대로 덮는다
  - 실패 경로: `idc-legacy-list-path-notice`(AC-3 — 옛 자리만 있어도 막고, 안내 한 줄)
  - 상태 전이: `idc-new-list-wins-over-legacy`
  - 동시성: 해당 없음: 읽기만 한다
- 본 동작: `idc-default-list-path`(새 자리 목록으로 막는다)

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 훅은 플러그인 안 `lib/paths.py`만 부른다. 셸 파일에 비공개 목록 폴더 글자가 남지 않는다.
3. 결과는 검증 세션이 `phases/mrgi-paths/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/changes/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/` 아래 실제 목록 파일을 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
