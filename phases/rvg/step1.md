# Step 1: merge-judge-review-check

## 읽어야 할 파일

- CLAUDE.md, docs/rvg-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-044 결정 5 · 6)
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py` — 바꿀 판정기. 조건 검사는 `main()`의 Risk 검사 뒤 · 체크 루프(`checks = pr.get("statusCheckRollup")`) 앞
- `plugins/claude-harness/hooks/block-dangerous-bash.sh` 머지 부분 — 판정기 `report`를 트랙 쪽 거절 · 지휘 자리 확인 창으로 보내는 곳. 이 step에서는 고치지 않는다
- 기존 테스트(검증 세션이 테스트 커밋에서 이미 고침): 하네스 레포 `hooks/test.sh`의 머지 절(`_pm_json` · `_pm_pass` · `_pmt_run`). 통과 케이스 PR 응답에는 이제 `code-review` 성공 상태가 기본으로 들어 있다

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 — 머지 판정기가 리뷰 체크를 넷째 조건으로 본다

## 작업

- `pr_merge_ok.py` `main()`에서 Risk 검사 뒤, 체크 전부 통과 루프 앞에 리뷰 체크 검사를 넣는다
  - 체크 목록(`statusCheckRollup`)에서 `context`(StatusContext) 또는 `name`(CheckRun)이 정확히 `code-review`인 항목을 찾는다
  - 없으면 `report("리뷰 체크 없음 — 새 맥락 code-reviewer를 PR 머리 커밋에서 부른다")`
  - 있는데 결과(StatusContext는 `state`, CheckRun은 `conclusion`)가 `SUCCESS`가 아니면 `report(f"리뷰 체크 🟡 남음 — {설명}")`. 설명은 그 항목의 `description`(없으면 결과 값)
  - 둘 이상이면 하나라도 성공이 아니면 위 실패 문구로 본다
- 체크 전부 통과 검사의 「CI 체크가 없다」는 `code-review`를 뺀 나머지 체크가 없을 때다. 리뷰 체크만 있는 PR은 CI 체크가 없는 것이다(기존 테스트 「CI 체크 없음」이 리뷰 체크 성공을 기본으로 갖고 이것을 본다)
- 모듈 머리 주석의 조건 목록을 넷으로 고친다(「4. 리뷰 체크 code-review 성공(ADR-044)」). 「조건은 사용자가 고른 이 셋뿐이다」 줄을 「조건은 사용자가 고른 이 넷뿐이다(ADR-026 D5 · ADR-044)」로 바꾼다
- 꼴 틀림(`fix`)은 지금처럼 모든 조건을 채운 뒤에만 나온다. 순서를 바꾸지 않는다
- `block-dangerous-bash.sh`는 고치지 않는다. 지휘 자리 확인 창 이유는 판정기 둘째 줄을 그대로 쓰므로 AC-4가 따라온다
- 판정기가 부르는 gh 수는 그대로 최대 두 번이다. gh 호출을 더하지 않는다

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다. typecheck · build는 이 레포에 없다
- 엣지 5축:
  - 빈 값·경계: `리뷰 체크 없음: 세 조건을 채워도 트랙 쪽은 지휘에 보고(#197 꼴)`
  - 비정상 입력: 해당 없음: 체크 목록 꼴은 gh가 정하고, 못 읽는 응답은 기존 「PR 응답을 읽지 못했다」 케이스가 덮는다
  - 실패 경로: `리뷰 체크 🟡 남음: 트랙 쪽은 지휘에 보고` · `지휘 자리: 리뷰 체크 없음은 묻고 이유에 적는다`
  - 상태 전이: `리뷰 체크 성공: 트랙 쪽 바른 꼴은 통과`
  - 동시성: 해당 없음: 판정기는 호출 하나 안에서 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/rvg-2026-12-06/ARCHITECTURE.md` 「불변 규칙」.
3. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 커밋 메시지 · 셸 명령에 머지 명령 글자를 쓰지 않는다. 긴 메시지는 파일로 써서 `-F`로 넘긴다.
