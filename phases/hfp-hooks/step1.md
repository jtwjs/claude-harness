# Step 1: idc-redirect

## 읽어야 할 파일

- CLAUDE.md, docs/hfp-2026-12-18/{PRD,ARCHITECTURE,ADR}.md (ADR-069 결정 1 · 3이 이 step의 계약)
- docs/hfp-2026-12-18/DESIGN-DOC.md 「맥락」 재현 표 · 「8. 상황별 동작」 · 「10. 상세 설계」 식별자 검사 훅 절
- `plugins/claude-harness/hooks/lib/identifier_check.py` 전체(특히 `segments` · `scan_segments` · `push_targets` · `check_push`)
- `plugins/claude-harness/hooks/lib/worktree_session.py` 13행 근처 — 이 파일이 `identifier_check`의 `mask_quotes` · `_heredoc_delim` · `strip_prefix` · `git_sub`를 가져다 쓴다. 이 넷의 시그니처와 결과는 바꾸지 않는다
- `docs/hook-authoring.md`(훅 작성 기준)
- 이 step 테스트: `hooks/tests/identifier-check.sh` 끝의 「hfp 리다이렉트」 절(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — push 명령에 붙은 리다이렉트를 push 대상으로 읽어 `git log`가 실패하던 오탐을 없앤다. 진짜 식별자는 여전히 막고, 한 명령 안 커밋 + push는 오류 대신 「나눠 부른다」로 막는다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`만 고친다
- `segments(cmd)`: 가린 글을 자르는 정규식에서 리다이렉트 안의 `&`는 구분자가 아니다
  - 자르지 않는 `&`: 바로 앞 글자가 `>` · `<`인 것(`2>&1` · `<&3`), 바로 뒤 글자가 `>`인 것(`&>` · `&>>`)
  - 지금처럼 자르는 것: `&&` · `||` · `;` · `|` · 줄바꿈 · 그 밖의 홀로 선 `&`(`|&`의 `&` 포함)
- 새 함수 `strip_redirects(orig: str, masked: str) -> str`
  - `orig`와 `masked`는 같은 길이다(`segments`가 낸 짝). `masked`에서 리다이렉트 구간을 찾고, `orig`의 같은 구간을 같은 길이 공백으로 바꾼 글을 돌려준다
  - 복제 꼴: `[n]>&m` · `[n]<&m` · `[n]>&-` · `[n]<&-`(m은 숫자). 대상 낱말을 먹지 않는다
  - 파일 꼴: `[n]>` · `[n]>>` · `[n]>|` · `[n]<>` · `&>` · `&>>` · `<` 뒤 공백(없어도 됨) 뒤 낱말 하나. 낱말은 공백 · `;&|<>()`가 아닌 글자의 이음이다. `<<` · `<<<`(heredoc · here-string)는 리다이렉트로 보지 않는다
  - 앞 숫자 `n`은 낱말 처음(앞 글자가 공백이거나 글 처음)일 때만 리다이렉트 숫자다. 예: `v2>x`는 낱말 `v2`와 `>x`(리다이렉트) — `2`를 먹지 않는다. 연산자는 낱말 중간에 붙어도 리다이렉트다: `feat>x` → `feat`
  - 따옴표 안 `>`는 `masked`에서 `Q`라 찾지 않는다
- `scan_segments`의 push 갈래(마지막 `check_push` 부르는 곳): `tg = git_sub(toks)`의 `toks`를 `strip_prefix(words_of(strip_redirects(orig, masked)))`로 만든다. `mtoks`(가린 글 낱말)는 그대로 둔다. cd · gh 갈래는 바꾸지 않는다
- `push_targets` · `check_push` · `report`는 바꾸지 않는다
- 고정할 규칙(레포 `.claude/rules/non-obvious-patterns.md`에서 그대로): 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.」 — 이 step은 파이썬만 고치므로 셸 파일을 고치지 않는다
- 가린 샘플(실제 세션이 막힌 명령 꼴, 경로 · 브랜치 이름은 가짜):
  - `git push -u origin HEAD 2>&1 | tail -3`
  - `cd /tmp/fake/repo && git add -A ; git commit -q -F - <<'EOF'` / 본문 / `EOF` / `git push -q -u origin feature/x 2>&1 | tail -3; git rev-parse HEAD`

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 레포 `verify`에 typecheck · lint · build는 없다. 구현 세션은 `python3 -m py_compile`만 돌려도 된다
- 엣지 5축:
  - 빈 값·경계: `idc-redirect-dup-pass`(`2>&1` · `2>&1 | tail -3`)
  - 비정상 입력: `idc-redirect-glued-pass`(`feat>out.log` · `2>/dev/null` · `&> out.log` · `> out.log`)
  - 실패 경로: `idc-redirect-word-still-block`(식별자 든 커밋 + 리다이렉트 꼴 넷 → 종료 2 · 「개인 식별자」 · 「오류」 없음)
  - 상태 전이: `idc-redirect-commit-then-push-split`(커밋 heredoc 다음 줄 push + `2>&1 | tail -3` → 종료 2 · 「나눠 부른다」 · 「오류」 없음)
  - 동시성: 해당 없음: 훅은 호출마다 입력만 읽는다
- 기존 `hooks/tests/identifier-check.sh` · `hooks/tests/worktree-guard.sh` 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile` · `bash -n`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/hfp-2026-12-18/ARCHITECTURE.md` 불변 규칙(`mask_quotes` 결과 그대로 · 알림에 값 · 경로 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/hfp-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `mask_quotes` · `_heredoc_delim` · `strip_prefix` · `git_sub`의 시그니처 · 결과를 바꾸지 않는다(다른 훅이 쓴다).
- 이 step만의 멈춤 조건: 리다이렉트를 빼려면 진짜 push 대상이 빠지는 꼴이 생기면 고치지 않고 검증 세션에 보고한다.
