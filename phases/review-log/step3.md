# Step 3: reviewer-omitted-line

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/review-log-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6
- docs/plans/review-log-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」의 리뷰어 글 둘 · 「상세 설계」의 「뺀 지적 줄」
- docs/plans/review-log-2026-12-25/ADR.md: ADR-121의 「뺀 지적 줄」
- plugins/claude-harness/agents/code-reviewer.md (통째로)
- plugins/claude-harness/agents/design-reviewer.md (통째로)
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 채우는 수용 조건: AC-6의 리뷰어 쪽. 두 리뷰어가 뺀 지적 줄을 같은 꼴과 같은 낱말로 쓴다. 무엇을 뺄지의 규칙은 바꾸지 않는다

## 작업

두 파일에 아래 글자를 줄째로 넣는다. 다른 줄은 고치지 않는다. 강조(굵은 글씨 · 대문자)를 더하지 않는다.

- `plugins/claude-harness/agents/code-reviewer.md` 「출력 형식」 9번의 「닫힌 까닭 줄」 목록 줄 바로 아래(「`OPEN`에 「검증이 반박함」으로 남은 지적은 …」 줄 앞)에 새 목록 줄 하나를 넣는다. 들여쓰기는 이웃 줄과 같다(공백 셋 + `- `)

  ```
     - **뺀 지적 줄**: 결과 줄 바로 윗줄에 `REVIEW-OMITTED <종류>:<까닭>=<수>,…` 한 줄을 쓴다(예: `REVIEW-OMITTED correctness:unchanged=2,smell:decided=1`). 찾았지만 이 글의 규칙에 따라 보고에 내지 않은 지적만 센다. 번호 없는 🟢로라도 낸 것은 세지 않는다. 그런 지적이 없으면 `REVIEW-OMITTED -`를 쓴다. 지적의 내용과 대괄호 번호는 쓰지 않는다. 종류는 `security` · `correctness` · `structure` · `test` · `smell` 가운데 하나다(기준 「정확성과 보안」의 보안은 `security`, 그 절의 나머지는 `correctness`, 「구조와 성능」은 `structure`, 「테스트의 뜻」은 `test`, 냄새는 `smell`). 까닭은 일곱 가운데 하나다: `DECIDED`나 `ADR`에서 사용자가 정한 것을 다시 따지는 지적이면 `decided`, 2회차부터 안 바뀐 코드의 지적이면 `unchanged`, `CHECKED`가 `pass`인 축이면 `checked`, `rule-judge`가 보는 글 규칙이면 `judge`, `FILES` 밖이면 `out-of-scope`, 🟢로도 낼 만하지 않으면 `minor`, 그 밖이면 `other`. 끝 훅은 이 줄을 리뷰 기록에만 옮긴다. 남은 지적과 체크는 이 줄로 바뀌지 않는다. 이 줄을 채우려고 내지 않을 지적을 더 찾지 않는다
  ```

- `plugins/claude-harness/agents/design-reviewer.md` 「글 리뷰」의 출력 4번 「닫힌 까닭 줄」 목록 줄 바로 아래에 새 목록 줄 하나를 넣는다. 들여쓰기는 이웃 줄과 같다

  ```
     - **뺀 지적 줄**: 결과 줄 바로 윗줄에 `REVIEW-OMITTED <종류>:<까닭>=<수>,…` 한 줄을 쓴다(예: `REVIEW-OMITTED doc:unchanged=2`). 찾았지만 이 글의 규칙에 따라 내지 않은 지적만 센다. 그런 지적이 없으면 `REVIEW-OMITTED -`를 쓴다. 지적의 내용과 대괄호 번호는 쓰지 않는다. 종류는 `doc`이고, 보안에 걸린 것만 `security`다. 까닭은 코드 리뷰와 같은 일곱 낱말 가운데 하나다: `DECIDED`나 `ADR`에서 사용자가 정한 것을 다시 따지는 지적이면 `decided`, 2회차부터 안 바뀐 글의 지적이면 `unchanged`, `CHECKED`가 통과로 낸 것이면 `checked`, 다른 판정이 보는 것이면 `judge`, `FILES`에 없는 글이면 `out-of-scope`, 낼 만하지 않으면 `minor`, 그 밖이면 `other`. 끝 훅은 이 줄을 리뷰 기록에만 옮긴다. 남은 지적과 체크는 이 줄로 바뀌지 않는다. 이 줄을 채우려고 내지 않을 지적을 더 찾지 않는다
  ```

- `plugins/claude-harness/agents/design-reviewer.md` 「공통」의 첫 줄을 바꾼다

  - 지금: `` - `확정 전` · `세 장 뒤` · `맞대기`에서는 낼 것이 없으면 「없음」 한 줄만 쓴다. 이 세 모드에서는 `REVIEW-RESULT` 줄과 `REVIEW-CLOSED` 줄을 쓰지 않는다. ``
  - 새 글자: `` - `확정 전` · `세 장 뒤` · `맞대기`에서는 낼 것이 없으면 「없음」 한 줄만 쓴다. 이 세 모드에서는 `REVIEW-RESULT` 줄 · `REVIEW-CLOSED` 줄 · `REVIEW-OMITTED` 줄을 쓰지 않는다. ``

- 넣은 뒤 두 파일에서 「결과 줄」을 「마지막 줄」이라고 말하는 줄이 새 줄과 어긋나는지 본다. 뺀 지적 줄은 결과 줄의 윗줄이라 어긋나지 않는다. 어긋나는 줄을 찾으면 고치지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c 'REVIEW-OMITTED' plugins/claude-harness/agents/code-reviewer.md`가 1 이상이고, `grep -c 'REVIEW-OMITTED' plugins/claude-harness/agents/design-reviewer.md`가 2 이상이다
- `git diff --numstat <넘긴 커밋> -- plugins/claude-harness/agents/`의 지운 줄 수가 두 파일을 합쳐 1이다(「공통」의 한 줄)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 넣은 글자가 위 「작업」의 글자와 같은지 검증 세션이 견준다.
3. 결과는 검증 세션이 `phases/review-log/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 버전 파일 셋 수정 금지. 위에 적지 않은 줄은 한 글자도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- tdd: false — 글만 고친다. 이 레포는 테스트 파일을 두지 않는다(하네스 레포 ADR-072).
