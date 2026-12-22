# Step 5: fix-review-round1

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「짧은 판정 명령」 절의 레포 이름 줄(검증 세션이 고쳤다)
- plugins/claude-harness/bin/harness-judged
- plugins/claude-harness/hooks/lib/conductor.py: 머리 주석과 `seat()`
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: `check_track`에서 다른 트랙이 같은 할 일을 하는지 보는 자리 · `find_note`
- plugins/claude-harness/hooks/hypothesis-gate.sh: 원장 쓰기 실패를 미리 보는 자리

## 의도

- 채우는 수용 조건: AC-16 · AC-17 — 새 맥락 코드 리뷰 1회차의 🟡 [5d9de11-1] · [5d9de11-2]와 🟢 하나를 고친다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

## 작업

- `plugins/claude-harness/bin/harness-judged` — [5d9de11-1]
  - 지금: 레포 이름을 부를 때의 폴더로 계산한다. 같은 차례에 `cd`한 뒤 부르면 지휘 자리가 아닌 레포 이름이 원장에 적힌다
  - 고칠 것: 지휘 설정이 지휘 자리를 주면 그 폴더의 이름을 레포 이름으로 쓴다. 지휘 자리는 `hooks/lib/conductor.py`로 얻는다(이 파일에 지휘 자리 경로를 내는 호출이 없으면 `python3 -c`로 `seat()`를 부른다. conductor.py는 고치지 않는다). 못 얻으면 지금처럼 지금 폴더의 git 최상위 이름 → 지금 폴더 이름 순이다. 꼴 검사(`unknown`)는 그대로다
  - `$(...)` 안에 `case`를 쓰지 않는다
- `plugins/claude-harness/skills/conductor/scripts/track_ledger.py` — [5d9de11-2]
  - 지금: 다른 트랙이 같은 할 일을 하는지를 「할 일 노트」 글자로만 견준다. 같은 노트가 `tasks/a`와 `tasks/done/a`로 적히면 다른 할 일로 본다
  - 고칠 것: 두 트랙의 노트를 `find_note()`가 돌려준 실제 파일로 견준다. 어느 한쪽을 못 찾으면(Stop) 지금처럼 글자로 견준다
- `plugins/claude-harness/hooks/hypothesis-gate.sh` — 🟢
  - 원장 쓰기 실패를 미리 보는 자리에 `$HERE/../bin/harness-judged`가 실행 파일인지를 더한다. 아니면 `HOOK_RESULT=ledgerfail` · 상세 「harness-judged 없음」이다. 판정 지시는 그대로 낸다
  - 그 자리의 주석에서 「append」를 지금 안내하는 명령에 맞게 한 구절만 고친다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 [5d9de11-1]: 임시 지휘 설정의 지휘 자리가 `seat`일 때, `seat`에서 `harness-judged tff`, 이어 다른 git 폴더 `other`로 옮겨 `harness-judged ftt inbox`를 부르면 임시 원장의 두 줄이 모두 `"repo": "seat"`이다
- 장면: 지휘 설정이 없으면(없는 파일을 가리킴) 지금처럼 지금 폴더의 git 최상위 이름이다
- 장면: phase 3 step 1의 장면(틀린 인자 여섯 · 링크로 부르기 · 꼴이 틀린 폴더 이름)이 그대로 통과한다
- 장면 [5d9de11-2]: 트랙 `aa`를 `--todo tasks/a`로 열고 → 노트를 `tasks/done/`으로 옮기고 → 트랙 `bb`를 `--todo tasks/done/a`로 연 뒤 `done aa --result x --without pr --without inbox`를 부르면, 「다른 트랙(bb)이 같은 할 일을 하고 있어」가 나오고 노트의 status가 그대로다
- 장면: phase 3 step 2의 장면 10개가 그대로 통과한다
- 장면 🟢: `bin/harness-judged`의 실행 권한을 뺀 플러그인 사본에서 훅 기록이 `ledgerfail`이다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 이 step의 「작업」에 없는 파일은 고치지 않는다. `conductor.py` · `ledger.py`는 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 실제 지휘 자리와 세컨드브레인을 건드리지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
