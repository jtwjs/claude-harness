# 알아 두지 않으면 어기게 되는 것 (이 레포 전용)

- **누가 만든 커밋인지는 커밋 제목 · 내용으로 가르지 않는다.** 나눔 모드는 두 세션이 같은 브랜치에 직접 커밋해서, `wip:` 제목이나 「테스트만 담았다」로는 검증 커밋과 구현 커밋을 못 가른다. 경계는 검증 세션이 넘긴 테스트 커밋 sha로 잡는다(`plugins/claude-harness/skills/sdd/scripts/tests_unchanged.py`). (runner-gate-fix 새 맥락 리뷰 🔴, 2026-11-27)
- **훅 테스트에서 전체 마감을 호출 하나의 제한보다 짧게 주면 그 제한은 검증되지 않는다.** `conductor-context.sh`의 `run()`은 호출 제한과 남은 마감 중 짧은 쪽으로 끊어서, 마감을 줄인 느림 케이스는 호출 제한을 늘린 변이도 통과시킨다. 호출 제한을 볼 때는 전체 마감을 기본값으로 두고 걸린 시간을 단언한다. (`docs/retro/2026-11-27-release-alert.md` 막힌 지점 1의 ③)
- **테스트 파일 변경은 `git diff --name-only` 기본값으로 세지 않는다.** 기본값(`diff.renames`)은 이름 바꾸기의 옛 경로를 목록에서 숨기고, 비ASCII 경로에는 따옴표를 붙인다(`core.quotePath`). 그러면 옮긴 · 지운 테스트와 한글 · 공백 경로가 판정에서 빠진다. `git -c core.quotePath=false diff --no-renames --name-only -z` 로 받아 `\0` 으로 나눈다. (runner-tdd-guard 새 맥락 리뷰 🔴, 2026-11-28)
- **마크다운 표 행 끝에 꼬리표를 달면 마지막 열에 들어간다.** ADR 「결정할 것」 표의 마지막 열은 주체라, 출처 칸 같은 꼬리표가 들어가면 구현 시작 관문(`plugins/claude-harness/skills/sdd/scripts/gate.py`)이 그 결정을 닫힌 것으로 센다. 표의 출처는 따로 둔 열에 달고 「결정할 것」 표에는 달지 않는다. (design-doc-format REVIEW 1회차 code-reviewer 재현, 2026-11-28)
- **셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.** macOS의 `/bin/bash` 3.2는 `case` 패턴의 `)`를 `$(...)`의 끝으로 읽고 멈춘다. `bash -n`은 이 오류를 잡지 못한다. 대신 `awk`를 쓴다. (`hooks/tests/release-full-ci.sh`의 B1 리뷰 🔴, 2026-11-29)
