# Step 3: ask-back-exception-in-two-more-places

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/docs/track-common.md: 「진행 방식」의 새 지시 줄(사용자가 직접 친 어긋난 지시는 그 자리에서 되묻는다)
- plugins/claude-harness/skills/sdd/SKILL.md: 「나눔 모드의 검증 세션은 사용자에게 직접 묻지 않는다. 허락만 예외다」 줄
- plugins/claude-harness/skills/conductor/references/seat.md: 작업 세션 행의 「사용자에게 직접 묻기(… 허락만 예외 …)」 칸

## 의도

- 글 리뷰 1회차 028d59d-1: 공통 글이 만든 「직접 되묻기」 예외가 같은 일을 말하는 다른 두 줄에는 없다. 그 줄만 읽은 세션은 지휘로 돌아가고 사용자는 답 없이 기다린다
- 채우는 수용 조건: AC-17
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

1. `sdd/SKILL.md`의 그 줄: 「허락만 예외다」에 둘째 예외를 한 구절로 잇는다. 사용자가 이 세션에 직접 친 지시가 앞서 정한 것과 어긋나 되묻는 것이다. 자세한 것은 공통 글 「진행 방식」을 가리킨다
2. `seat.md`의 그 칸: 같은 예외를 한 구절로 잇는다
3. 두 줄의 다른 말은 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `git diff --numstat HEAD~1` 이 위 두 파일이고 파일마다 1 1이다
- `grep -rn '허락만 예외' plugins/claude-harness` 의 줄마다 되묻기 예외가 같이 있거나, 없는 줄은 왜 두는지 보고에 적는다

## 검증 절차

1. 위 명령을 돌려 결과를 보고에 적는다
2. 커밋 하나로 담는다. push는 하지 않는다

## 금지사항

- 예외를 넓히지 않는다. 이유: 직접 되묻는 것은 사용자가 그 세션에 직접 친 어긋난 지시뿐이다. 설계 질문은 지금처럼 지휘를 거친다
- 규칙 파일 · 버전 파일을 고치지 않는다
