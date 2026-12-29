# Step 4: fact-use-script

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 받은 사실이 든 행 · 「수용 조건」의 AC-39 · AC-40 · AC-41 · AC-43 · AC-44 · AC-45
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-12 · 「상세 설계」의 받은 사실을 쓴 기록 두 줄
- plugins/claude-harness/records.json: `fact-use`
- plugins/claude-harness/paths.json · plugins/claude-harness/hooks/lib/paths.py (통째로. `handoff_taken_file()`의 꼴을 따른다)
- plugins/claude-harness/hooks/lib/handoff.py: 받은 표시 파일을 열고 잠그고 덧붙이는 자리
- plugins/claude-harness/hooks/lib/rule_log.py: `Repo` · `harness_column()`
- plugins/claude-harness/templates/.claude/references/track-brief.md 「개인 기록 관련 사실」 (읽기만 한다)

## 의도

- 채우는 수용 조건: AC-39 · AC-40 · AC-41 · AC-43 · AC-44 · AC-45. 지휘가 넘긴 사실이 일에 쓰였는지를 번호로 남긴다

## 작업

- `paths.json`의 `local`에 `"factUse": "fact-use.jsonl"`을 더하고, `paths.py`의 `LOCAL_KEYS`와 `fact_use_file()`을 `handoffTaken`과 같은 꼴로 더한다. `CLAUDE_HARNESS_HOOK_LOG`(시험용 훅 기록)가 있으면 그 파일의 옆 폴더에 쓰는 것도 같다. 변수 하나로 훅 기록 · 규칙 기록 · 받은 표시 · 이 기록이 모두 실제 기록에서 떨어진다
- 새 파일 `plugins/claude-harness/skills/sdd/scripts/fact_use.py`: `fact_use.py <지시문 경로> [--unused 2,4] [--wrong 3]`. 표준 라이브러리만 쓴다
  - 사실 절은 `## 개인 기록 관련 사실`로 시작하는 줄부터 다음 `## ` 줄 앞까지다. HTML 주석은 빼고 본다
  - 받은 번호는 그 절에서 줄 맨 앞이 번호와 마침표인 줄의 번호다. 들여 쓴 줄은 세지 않는다. 코드 블록 안도 가르지 않는다
  - 줄은 함수 `row(...)` 하나가 사전으로 만든다. 정본 검사가 그 함수에서 키를 읽는다. 키는 정본의 `fact-use`와 같다. `repo` · `branch`는 규칙 기록과 같은 법이고 `session`은 `CLAUDE_CODE_SESSION_ID`다. 못 구한 `branch` · `session` · `harness`는 키를 뺀다. 번호 목록은 숫자의 배열이고 작은 것부터 겹치지 않게 적는다
  - 쓴 뒤 출력 한 줄: `받은 사실 기록: 받음 5 · 안 씀 1 · 틀림 1`. 번호 줄이 0개인데 절에 글이 있으면 `번호 줄 0 · 글 줄 3`을 붙인다(빈 줄과 주석은 글 줄로 세지 않는다)
  - 줄을 쓰지 않고 종료 2로 끝나는 때: 넘긴 번호가 받은 번호에 없음(그 번호를 낸다) · 같은 번호를 둘에 넘김(그 번호를 낸다) · 지시문이나 사실 절을 못 찾음 · 번호가 아닌 인자 · 파일에 못 씀 · 파일이 링크이거나 보통 파일이 아님
  - 까닭은 `fact_use:`로 시작하는 한 줄로 오류 출력에 낸다. 컴퓨터의 경로와 사실의 글을 내지 않는다(R-2)
  - 덧붙이기는 잠금 안에서 한 번에 한다. 새로 만들면 파일 0600 · 폴더 0700이다. 있던 끝 줄이 줄바꿈 없이 끊겼으면 줄바꿈을 먼저 붙인다. `handoff.py`의 덧붙이는 코드를 그대로 부를 수 있으면 부르고, 못 하면 그 파일을 고치지 않고 짧게 다시 쓴다

- 정본의 글을 고친다. 이 일은 스크립트와 따로 커밋한다(지휘, 2026-12-30)
  - 이 PR의 버전이 1.20.0으로 바뀌었다. `plugins/claude-harness/records.json`의 네 곳과 `plugins/claude-harness/hooks/lib/hook-log.sh` 머리 글의 한 곳에 있는 `1.18.0`을 `1.20.0`으로 고친다. 버전 파일은 고치지 않는다
  - `error`의 뜻에서 끝 문장을 「1.20.0 앞의 줄은 가를 수 없다. 상세가 비어 있어도 지나간 것이라고 말할 수 없다」로 고친다
  - 훅 기록의 `results`에 옛 낱말 둘을 더한다. 둘 다 `"retired": true`를 단다. `nonhuman`은 묶음 `skipped`, 뜻 「사람이 친 프롬프트가 아니어서 할 일이 없었다. 지금 코드에는 없다. 옛 기록에만 있다」다. `scoring`은 묶음 `passed`, 뜻 「살핀 뒤 채점을 뒤에서 시작했다. 지금 코드에는 없다. 옛 기록에만 있다」다
  - `notes`에서 두 낱말의 이름을 적은 줄을 「결과 낱말에 retired가 true면 지금 코드에는 없고 옛 기록에만 있는 낱말이다. 묶음은 다른 낱말과 똑같이 읽는다」로 바꾼다
  - `fact-use`의 `repo` 뜻 끝에 「git이 실패했으면 null이다」를 더한다
  - `version`은 1 그대로 둔다. 이 파일은 아직 기준 브랜치에 없다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 검증 세션이 더한 장면이 통과한다: AC-39 · AC-40 · AC-41 · AC-43 · AC-44 · AC-45 · 들여 쓴 번호와 주석 안 번호는 세지 않음 · 다음 절의 번호는 세지 않음 · 사실 절 없음 · 지시문 없음 · 기록 파일이 링크 · 두 번 돌리면 두 줄 · 출력과 줄에 사실의 글이 없음
- `python3 scripts/hook-scenes.py --records` 어긋남 0
- `git grep -n '1\.18\.0' -- plugins`가 0줄이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
