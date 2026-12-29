# Step 6: plugin-root-file

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 `plugin-root`가 든 행 · 「수용 조건」의 AC-52 · AC-53
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-13 · 「코드 지도」의 `plugin_root.py` 행
- docs/plans/plugin-observe-2026-12-29/ADR.md: 빠진 칸과 줄을 싣는 자리
- docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/hooks.json의 `SessionStart`
- plugins/claude-harness/hooks/lib/hook_fail.py · paths.py · plugins/claude-harness/paths.json
- plugins/claude-harness/hooks/lib/rule_log.py: 파일 끝의 `__main__` 갈래(파이썬을 바로 부르는 기록 훅의 오류 처리 꼴)
- docs/after-install.md 「훅이 도는 곳」

## 의도

- 채우는 수용 조건: AC-52 · AC-53. 프로젝트 훅은 플러그인 폴더를 알 길이 없다. 하네스가 세션을 시작할 때 그 자리를 파일 하나에 적어 준다

## 작업

- `paths.json`의 `local`에 `"pluginRoot": "plugin-root"`를 더하고, `paths.py`의 `LOCAL_KEYS`와 `plugin_root_file()`을 `fact_use_file()`과 같은 꼴로 더한다. `CLAUDE_HARNESS_HOOK_LOG`가 있으면 그 파일의 옆 폴더다. 시험이나 eval로 연 세션이 실제 `plugin-root`를 시험용 플러그인 폴더로 바꾸지 않게 한다
- 새 파일 `plugins/claude-harness/hooks/lib/plugin_root.py`: 자기가 든 플러그인 폴더의 실제 절대 경로 한 줄(끝에 줄바꿈 하나, 끝 `/` 없음)을 그 파일에 적는다. 표준 라이브러리만 쓴다. 머리 글은 `docs/hook-authoring.md`의 틀로 채운다
  - 이미 있는 글이 적을 글과 같으면 쓰지 않는다
  - 다르거나 없으면 같은 폴더의 임시 파일에 쓴 뒤 `os.replace`로 바꿔 놓는다. 세션 여럿이 같이 시작해도 반쯤 적힌 경로가 읽히지 않는다. 임시 파일 이름은 실행마다 다르다. 실패하면 임시 파일을 지운다
  - 파일 권한은 0600이다. 폴더가 없으면 0700으로 만든다
  - 경로에 줄바꿈이 들었으면 쓰지 않고 오류로 본다
  - 어떤 경우에도 종료 0이고 출력이 없다. 실패하면 `hook_fail.record("plugin-root", <오류 종류 이름>, <훅 입력>)`으로 한 줄을 남긴다. 성공했거나 쓸 것이 없었으면 줄을 남기지 않는다(파이썬을 바로 부르는 다른 기록 훅과 같다). 경로를 훅 기록에 적지 않는다
- `hooks.json`의 `SessionStart`에 matcher 없이 `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/lib/plugin_root.py"`를 하나 더한다. `timeout`은 10이다
- `docs/after-install.md` 「모든 레포에서 도는 훅」의 `rule_log` 줄 다음에 아래 한 줄을 글자 그대로 더한다

  `- `plugin_root`(세션이 시작될 때 플러그인 폴더의 경로를 하네스 폴더의 `plugin-root`에 적는다. 프로젝트 훅이 읽는다. 쓰는 법은 [프로젝트 훅의 글](../plugins/claude-harness/docs/project-hooks.md))`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 검증 세션이 더한 장면이 통과한다: AC-52의 세 폴더(셋째는 파일의 고친 시각과 inode가 그대로) · AC-53(종료 0 · 출력 없음 · `error` 한 줄) · 자리에 폴더가 있을 때 · 파일이 링크일 때 링크가 가리키던 글이 그대로 · 여럿을 동시에 돌려도 온전한 한 줄 · 임시 파일이 안 남음 · 등록이 세션 시작에 하나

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
