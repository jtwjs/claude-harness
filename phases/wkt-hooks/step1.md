# Step 1: measure-transcript

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-50
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「테스트 전략」의 「둘째 PR의 첫 step에서 셋을 잰다」 · 「상세 설계」의 「읽지 않고 열기」

## 의도

- 채우는 수용 조건: 없음(AC-3 · AC-50의 가정을 먼저 잰다)
- `kind: measure`. 검증 세션이 돈다. 바꾸는 파일이 없다

## 작업

- 무엇을 재나(넷)
  1. 대화 기록이 얼마나 늦게 적히나: 읽기 도구로 파일 하나를 읽은 바로 다음 Bash 호출에서, 훅 입력의 `transcript_path` 파일에 그 읽기 줄이 이미 있는지와 몇 초 뒤에 생기는지
  2. 서브에이전트의 PreToolUse 훅이 받는 `transcript_path`가 부모 것인지 자기 것인지
  3. 압축 뒤 같은 파일을 다시 읽으면 기록에 평소와 같은 꼴(도구 이름 · 파일 경로 · 성공)로 남는지
  4. 이름에 `--`가 든 브랜치와 워크트리를 실제로 만들 수 있는지: 임시 레포에서 `git worktree add <폴더> -b <부모 브랜치>--<phase> <부모 브랜치>`를 돌리고, `git worktree list --porcelain`의 브랜치 줄 · 부모 브랜치로 합치기 · 워크트리와 브랜치 지우기가 되는지 본다. 모델을 부르지 않는다
- 어떻게: 이 맥의 설정과 설치본은 고치지 않는다. 임시 레포에 프로젝트 훅(PreToolUse, Bash)을 두고, 그 훅이 입력 JSON의 `transcript_path`와 그 파일의 끝 몇 줄의 `type` · 도구 이름 · 파일 경로만 임시 파일에 적게 한다. 모델을 부르는 실행(`claude -p`)은 이 묶음에서 모두 합쳐 10번까지다(사용자, 2026-12-24). 모델을 낮추지 않는다. 확인이 끝나면 남은 횟수를 쓰지 않는다. 10번을 다 쓰고도 못 가리면 멈추고 지휘에 보고한다. 돌린 횟수와 비용을 `summary`에 적는다. 프로젝트 훅이 실렸는지는 `claude -p "/context"`로 먼저 본다
- `summary`에 남길 것: 실행한 명령(백틱) · 넷의 결과 · 훅이 다시 읽어 볼 횟수와 기다림의 값
- 멈춤: 잰 결과로 훅이 「읽음」을 가릴 수 없으면(기록 경로가 없다 · 읽은 줄이 훅의 시간 제한 안에 안 적힌다) `blocked`로 적고 지휘에 보고한다. 4번이 안 되면(git이 그 이름을 거절한다) `blocked`로 적고 지휘에 보고한다. 2번을 못 가리면 멈추지 않고 「서브에이전트의 `git worktree add`는 막힌다」를 `summary`에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
