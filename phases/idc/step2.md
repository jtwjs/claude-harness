# Step 2: gh-write-check

## 읽어야 할 파일

- CLAUDE.md, docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md (ADR-061 결정 3 · 5 · 6 · 7이 이 step의 계약)
- docs/idc-2026-12-16/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」 gh 쓰기 줄
- step 1이 만든 `plugins/claude-harness/hooks/lib/identifier_check.py` · `plugins/claude-harness/hooks/identifier-check.sh`
- `plugins/claude-harness/skills/pr-write/SKILL.md` 100-111행(본문을 `--body "$(cat <<'EOF' … EOF)"` 꼴로 명령 글자에 넣는다)
- 이 step 테스트: `hooks/tests/identifier-check.sh`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-11 · AC-12(gh 알림) — `gh pr/issue create · edit · comment` 출구

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`만 바꾼다
  - 나가는 명령 고르기에 gh 쓰기 조각을 더한다: `gh` 다음 `pr` 또는 `issue`, 그다음 `create` · `edit` · `comment`(ADR-061 결정 3). 따옴표 안 글자는 고르기에서 뺀다(본문 안 `gh pr create` 글자가 고르기를 켜지 않게)
  - gh 쓰기 글 읽기: ADR-061 결정 5. 명령 글자 전체에서 `--body-file` · `-F` · `cd` · `-C` · `-R` · `--repo` 다음 값 글자(따옴표로 싼 값 포함)를 지운 뒤 줄마다 본다. 자리는 `명령 <N>째 줄`(명령 글자의 실제 줄 번호, 1부터)
  - `--body-file <파일>` · `-F <파일>`(값이 `-`가 아니면): 파일을 UTF-8로 읽어 줄마다 본다. 자리는 `본문 파일 <N>째 줄`. 상대 경로는 레포 폴더(push와 같은 규칙: `git -C` → 앞 `cd` → 입력 `cwd`) 기준. 파일을 못 읽으면 걸린 곳 한 줄 `본문 파일을 읽지 못했다`로 멈춘다(내보낼 글을 못 본 채 통과시키지 않는다)
  - 한 명령에 push 조각과 gh 쓰기 조각이 같이 있으면 둘 다 보고 걸린 곳을 합친다
  - 알림 · 종료 코드 · 20개 상한 · 낱말 원문 금지는 step 1과 같다
- 가린 샘플(pr-write가 실제로 내는 꼴, 값은 가짜):

  ```json
  {"cwd":"/tmp/fake/repo","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"gh pr create \\\n  --base main \\\n  --title \"feat: 예시\" \\\n  --assignee \"someone\" \\\n  --body \"$(cat <<'EOF'\n## 요약\n본문 줄\nEOF\n)\""}}
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `idc-gh-body-file-path-home-pass`
  - 비정상 입력: `idc-gh-quoted-command-not-selected`
  - 실패 경로: `idc-gh-heredoc-body-upper` · `idc-gh-body-file-word` · `idc-gh-no-word-in-stderr`
  - 상태 전이: 해당 없음: gh 쓰기는 커밋 기록을 보지 않는다
  - 동시성: 해당 없음: 훅은 상태를 쓰지 않는다
- step 1 테스트가 그대로 통과한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다(`python3 -m py_compile`은 돌려도 된다).
2. 아키텍처 체크리스트 대조 — `docs/idc-2026-12-16/ARCHITECTURE.md` 경계 · 불변 규칙.
3. 결과는 검증 세션이 `phases/idc/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 실제 목록 파일)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- `gh api` · `gh pr review` · `gh release`는 고르지 않는다(ADR-061 결정 3, 비목표).
