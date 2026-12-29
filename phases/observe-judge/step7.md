# Step 7: real-run

검증 세션이 돈다(`kind: "measure"`). 구현 세션에 넘기지 않는다. `tdd: false`(사유: 하네스 레포 ADR-072, 실제 환경 확인이다). 리뷰 앞 마지막 step이다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「가정」의 「만들어 봐야 아는 것」 · 「수용 조건」의 AC-1, AC-7(사람이 볼 것)
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「테스트 전략」 · 「공통 관심사」의 비용 줄 · 「불변 규칙」의 R-2 · R-3
- plugins/claude-harness/agents/block-observer.md · plugins/claude-harness/skills/sdd/scripts/observe_call.py의 머리 주석

## 의도

- 채우는 수용 조건: 없음. 장면이 다 통과해도 실제 기록에서 깨지는 것을 리뷰 전에 찾는다
- 설계가 첫 PR에서 재기로 한 둘을 잰다: 「장면 모자람」의 수와 전체 수 · 한 번 부를 때의 토큰 수

## 작업

실제 기록은 읽기만 한다. 쓰는 곳은 모두 임시 폴더다(규칙 기록은 `CLAUDE_HARNESS_RULE_LOG`, 훅 기록은 `CLAUDE_HARNESS_HOOK_LOG`로 돌린다). 출력과 `summary`에는 수와 낱말만 적는다. 명령 글 · 경로 · 거절 글은 옮기지 않는다.

1. 전체 검사: `bash scripts/syntax-check.sh`와 `python3 scripts/hook-scenes.py`를 돌린다
2. 거절 줄의 새 키: 이 워크트리에서 레포의 훅(`plugins/claude-harness/hooks/block-dangerous-bash.sh`)에 막히는 셸 호출의 훅 입력(지어낸 명령)을 넣는다. 임시 규칙 기록의 거절 줄에 `branch`가 이 브랜치로, `dir`가 이 워크트리 폴더의 이름으로 있고 `origin`이 없는지 본다
3. 실제 막힌 장면 재연: 지금 설치본은 옛 판이라 실제 거절 줄에 `branch`가 없다. 그래서 이 일의 실제 거절 줄(레포가 같고, 이 브랜치를 만든 때 뒤이고, 세션이 이 트랙의 검증 세션과 구현 세션인 줄)을 임시 규칙 기록에 옮기고 `branch`와 `dir`를 더한 사본으로 돌린다. 사본은 임시 폴더의 스크립트로 만든다
4. `observe_call.py`를 그 임시 규칙 기록과 실제 세션 기록 폴더로 돌린다. 본다: 종료 코드 · `COUNTS:`의 수 · 장면 파일의 권한(본인만 읽기) · 장면 파일에 여섯 도구 밖의 입력과 막힌 호출 밖의 결과 글이 없는지(임시 스크립트로 키만 센다)
5. 관측 에이전트: 설치본에 새 에이전트가 없다. 에이전트 글(`block-observer.md`의 본문)과 4의 부르는 글을 새 맥락 에이전트 하나에 준다. 그 답과 그 에이전트의 기록 경로로 서브에이전트가 끝날 때의 훅 입력을 만들어 레포의 `rule_log.py observe`에 넣는다
6. 센다: 붙은 관측 줄 수 · 까닭 낱말마다의 수 · `changed=`와 `note=`의 수 · 장면 파일이 지워졌는지 · 에이전트 한 번의 토큰 수(그 에이전트 기록의 사용량)
7. 「장면 모자람」이 전체의 절반을 넘으면 리뷰로 가지 않고 지휘에 알린다(설계의 「만들어 봐야 아는 것」). 장면이 5개가 안 되면 「체감치」를 붙인다
8. 에이전트 글을 새 맥락으로 돌려 본 것이니, 에이전트가 추측해야 했던 곳이 있었는지 그 답에서 읽어 `summary`에 한 줄 적는다
9. 사람이 볼 것의 재료: 장면마다 규칙 · 도구 이름 · 판정 · 막힌 뒤 한 일 · 까닭 낱말과, 상황을 한 구절로 풀어 쓴 글을 지휘에 보내는 PR 보고에 싣는다. 명령 원문은 옮기지 않는다. 공개 PR 본문에는 수만 적는다

- `summary`에 적을 것: 돌린 명령(백틱) · 위 6의 수 · 통과 여부. 이 일의 실제 거절 줄이 0개면 「실제 장면 없음: 재연할 거절 줄 0」이라고 적고 2와 지어낸 장면 하나로 4 ~ 6을 돈다
- 못 돌린 것은 「실제 자료로 못 봄: 이유」로 적는다
- 실패를 찾으면 수정 step을 이 phase에 더하고, 고친 뒤 이 step을 다시 돈다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py` 종료 0
- `phases/observe-judge/index.json`의 이 step `summary`에 돌린 명령과 위 6의 수가 있다

## 검증 절차

1. 검증 세션이 위 작업을 돌린다. 바뀐 레포 파일이 0개인 것이 정상이다.
2. 결과는 `phases/observe-judge/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- 실제 규칙 기록과 실제 훅 기록에 줄을 쓰지 않는다. 세션 기록의 글을 레포 · 커밋 · PR에 옮기지 않는다.
- 돈이 드는 따로 띄운 실행(`claude -p`)은 하지 않는다. 필요하면 지휘를 거쳐 묻는다.
- 설치된 플러그인 사본(`~/.claude/plugins/`)은 고치지 않는다.
