# Step 6: mask-under

## 읽어야 할 파일

- CLAUDE.md, docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md — ADR-061 결정 3 · 4의 「리뷰 반영 2회차」 문장이 이 step의 계약
- docs/idc-2026-12-16/DESIGN-DOC.md 「8. 상황별 동작」 리뷰 반영 2회차 두 줄
- `plugins/claude-harness/hooks/lib/identifier_check.py` — `_heredoc_delim` · `mask_quotes` · `segments` · `scan_command`의 `cd` 처리 · `resolve`
- 이 step 테스트: `hooks/tests/identifier-check.sh` 끝 「step 6」 묶음(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1(push할 커밋을 본다) · AC-14(한 명령 안 커밋 + push는 멈춘다). 2회차 새 맥락 리뷰(d2fd341)가 재현한 새는 길 둘을 막는다. 새 수용 조건은 없다

## 작업

`plugins/claude-harness/hooks/lib/identifier_check.py`만 바꾼다.

1. 가림은 덜 가리는 쪽으로 틀린다(결정 3). 명령 고르기 · 조각 나누기에 쓰는 가린 글이 뒤 조각의 `git push`를 지우면 안 된다.
   - 끝 표시를 명령 끝까지 못 찾은 heredoc은 그 heredoc 본문을 가리지 않는다(되돌린다)
   - `$(…)` 안 heredoc은 줄이 `<끝표시>)`로 시작해도 끝 표시로 본다(bash 동작)
   - `((` · `$((` 안 `<<`는 heredoc으로 읽지 않는다
2. 풀 수 없는 `cd` 값(결정 4): `cd` 값 원문에 `$` 또는 백틱이 있으면 현재 폴더를 바꾸지 않는다
- 고정할 규칙: 검사는 지금처럼 원문으로 한다. 가린 글은 고르기 · VALUE_OPT 찾기에만 쓴다. step 4의 heredoc 본문 안 따옴표 경로 검사(`idc-gh-quoted-path-in-heredoc`)와 pr-write 꼴(`EOF` 단독 줄 뒤 `)"`)은 그대로 통과해야 한다. 표준 라이브러리만 쓴다. 명령 안 우회 접두어를 만들지 않는다
- 가린 샘플(값은 가짜):

  ```text
  git commit -m "$(cat <<'EOF'
  feat: clean
  EOF)" && git push
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `idc-arith-shift-push-seen`
  - 비정상 입력: `idc-heredoc-eof-paren-push-seen`
  - 실패 경로: `idc-cd-subst-push-seen`
  - 상태 전이: `idc-push-then-commit-pass`
  - 동시성: 해당 없음: 훅은 상태를 쓰지 않는다
- step 1 · 2 · 4 · 5 테스트가 그대로 통과한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다(`python3 -m py_compile`은 돌려도 된다).
2. 아키텍처 체크리스트 대조 — `docs/idc-2026-12-16/ARCHITECTURE.md` 경계 · 불변 규칙.
3. 결과는 검증 세션이 `phases/idc/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 실제 목록 파일)를 읽지 않는다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
