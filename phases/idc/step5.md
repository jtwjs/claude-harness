# Step 5: commit-and-push

## 읽어야 할 파일

- CLAUDE.md, docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md — ADR-061 결정 10 · D7, PRD AC-14가 이 step의 계약
- docs/idc-2026-12-16/DESIGN-DOC.md 「8. 상황별 동작」 「한 명령에서 커밋을 만든 뒤 push한다」 줄
- `plugins/claude-harness/hooks/lib/identifier_check.py` — `scan_command` · `segments` · `git_sub` · `report`
- 이 step 테스트: `hooks/tests/identifier-check.sh` 끝 「step 5」 묶음(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-14. PreToolUse 훅은 명령이 돌기 전에 불려, 같은 명령의 앞 조각이 만들 커밋을 볼 수 없다. 그래서 그 꼴은 멈추고 나눠 부르게 한다(사용자 결정, AI 추천 수용)

## 작업

`plugins/claude-harness/hooks/lib/identifier_check.py`만 바꾼다.

1. `scan_command`가 조각을 차례로 볼 때, 따옴표 밖 git 하위 명령이 `commit` · `merge` · `cherry-pick` · `revert` · `am` · `rebase` · `pull` 중 하나인 조각을 지났는지 기억한다. `git -C <폴더>` · 앞 환경 변수 접두어는 지금 `git_sub` · `strip_prefix`가 하는 대로 넘긴다
2. 그 뒤 조각에서 `git push`를 만나면 종료 2로 멈춘다. 커밋 내용 · 목록 낱말 유무와 상관없다. 그 push의 커밋 검사는 해도 되고 안 해도 된다
3. 알림 stderr에 「커밋과 push를 나눠 부른다」를 넣는다. 왜 멈췄는지(같은 명령 안 새 커밋은 훅이 볼 수 없다)를 한 줄로 쓴다. 알림 첫 줄 · 끝 줄 꼴은 지금 `report`를 따라도 되고 이 경우 전용 꼴이어도 된다
- 고정할 규칙: 목록 파일이 없으면 지금처럼 python도 띄우지 않고 종료 0이다(셸 쪽은 안 바꾼다). push가 커밋 조각보다 앞이면(`git push && git commit`) 이 규칙에 걸리지 않는다. 명령 안 우회 접두어를 만들지 않는다. 표준 라이브러리만 쓴다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 목록 없음 경계는 step 1 테스트가 지킨다
  - 비정상 입력: 해당 없음: 이 step은 정상 입력 꼴만 바꾼다
  - 실패 경로: `idc-commit-and-push-one-call`
  - 상태 전이: `idc-commit-then-push-split-pass`
  - 동시성: 해당 없음: 훅은 상태를 쓰지 않는다
- step 1 · 2 · 4 테스트가 그대로 통과한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다(`python3 -m py_compile`은 돌려도 된다).
2. 아키텍처 체크리스트 대조 — `docs/idc-2026-12-16/ARCHITECTURE.md` 경계 · 불변 규칙.
3. 결과는 검증 세션이 `phases/idc/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 실제 목록 파일)를 읽지 않는다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
