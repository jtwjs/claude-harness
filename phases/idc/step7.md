# Step 7: safety-net

## 읽어야 할 파일

- CLAUDE.md, docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md — ADR-061 결정 11 · D8이 이 step의 계약
- docs/idc-2026-12-16/DESIGN-DOC.md 「8. 상황별 동작」 리뷰 반영 3회차 두 줄
- `plugins/claude-harness/hooks/lib/identifier_check.py` — `mask_quotes`(산술 칸) · `segments` · `scan_command` · `check_push` · `push_targets` · `check_gh_text`
- 이 step 테스트: `hooks/tests/identifier-check.sh` 끝 「step 7」 묶음(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1 · AC-4. 리뷰 3회 연속 가림의 새 꼴에서 출구를 못 골라 새었다. 가림이 어떤 꼴에서 틀려도 검사가 빠지지 않게 안전망을 둔다(사용자 결정, AI 추천 수용). 새 수용 조건은 없다

## 작업

`plugins/claude-harness/hooks/lib/identifier_check.py`만 바꾼다.

1. push 안전망: 명령 원문을 공백 · 셸 구분 글자(`;` `&` `|` `(` `)` 줄바꿈 등)로 나눈 낱말에 `git`과 `push`가 둘 다 있는데, `scan_command`가 push 조각을 하나도 고르지 못했으면 훅 입력 `cwd` 레포에 `check_push(chk, cwd, ["HEAD"])`를 한다
2. gh 안전망: 원문 낱말에 `gh`가 있고 `pr` 또는 `issue`가 있고 `create` · `edit` · `comment` 중 하나가 있는데 gh 쓰기를 고르지 못했으면, 명령 원문 전체를 값 지우기 없이 「명령 N째 줄」로 줄마다 본다
3. 안전망은 결정 10의 「커밋과 push를 나눠 부른다」 멈춤을 일으키지 않는다. 그 멈춤은 지금처럼 고른 조각으로만 정한다
4. 닫는 `))`를 명령 끝까지 못 찾은 산술 칸은 연 자리부터 가림을 되돌린다(heredoc 되돌림과 같은 원칙)
- 고정할 규칙: 검사는 원문으로 한다. cwd가 레포가 아니면 안전망 push 검사는 지금처럼 조용히 넘어간다. 목록 파일이 없으면 지금처럼 python을 띄우지 않는다. 표준 라이브러리만 쓴다. 명령 안 우회 접두어를 만들지 않는다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 목록 없음 경계는 step 1 테스트가 지킨다
  - 비정상 입력: `idc-unclosed-arith-push-seen` · `idc-comment-quote-push-seen`
  - 실패 경로: `idc-unclosed-arith-gh-seen`
  - 상태 전이: `idc-safety-net-no-split-stop`
  - 동시성: 해당 없음: 훅은 상태를 쓰지 않는다
- step 1 · 2 · 4 · 5 · 6 테스트가 그대로 통과한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다(`python3 -m py_compile`은 돌려도 된다).
2. 아키텍처 체크리스트 대조 — `docs/idc-2026-12-16/ARCHITECTURE.md` 경계 · 불변 규칙.
3. 결과는 검증 세션이 `phases/idc/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 실제 목록 파일)를 읽지 않는다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
