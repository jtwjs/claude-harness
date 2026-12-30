# Step 3: judge-names-files

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-137의 「D9 지킴의 자리」
- plugins/claude-harness/agents/rule-judge.md

## 의도

- 채우는 수용 조건: AC-9. 기록 훅이 읽을 파일을 판정 에이전트가 적게 한다. 앞 step만으로는 적힌 파일이 없어 `files`가 늘 빈다

## 작업

- `plugins/claude-harness/agents/rule-judge.md`의 「출력」만 아래 글자 그대로 바꾼다. `-`가 지금 글자, `+`가 새 글자다. 다른 줄은 고치지 않는다

````diff
@@ -56 +56 @@
-지킴 | <id>, <id>
+지킴 | <id> | <경로>, <경로>
@@ -60,2 +60,3 @@
-- 어김과 모름은 한 줄에 id 하나다. 같은 규칙을 여러 자리에서 어겼으면 자리마다 한 줄을 쓴다.
-- 지킴과 해당없음은 한 줄에 모은다. 해당하는 id가 없으면 그 줄을 쓰지 않는다.
+- 어김 · 모름 · 지킴은 한 줄에 id 하나다. 같은 규칙을 여러 자리에서 어겼으면 자리마다 한 줄을 쓴다.
+- 해당없음은 한 줄에 모은다. 해당하는 id가 없으면 그 줄을 쓰지 않는다.
+- 지킴의 셋째 칸에는 그 규칙이 걸리는 코드(계획)가 있어서 어겼는지 본 파일을 모두 쓴다. 여럿이면 쉼표로 잇고 줄 번호는 붙이지 않는다. `TARGET`에 있는 파일만 쓴다. 규칙 파일과, 앞뒤를 보려고 연 다른 파일은 쓰지 않는다.
@@ -63 +64 @@
-  - 경로는 `TARGET`에 있는 것에서 앞의 `ROOT`를 빼고 글자 그대로 옮긴다. 기억해서 쓰지 않는다.
+  - 경로는 지킴의 것도 `TARGET`에 있는 것에서 앞의 `ROOT`를 빼고 글자 그대로 옮긴다. 기억해서 쓰지 않는다.
````

- 같은 말을 하는 글을 `지킴 *\|` · `RULE-JUDGE` · `rule-judge`로 찾았다. 지킴의 꼴을 적은 글은 이 파일뿐이다. 읽는 코드는 `plugins/claude-harness/hooks/lib/rule_log.py`의 `read_report` 하나고 앞 step이 두 꼴을 다 읽게 했다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`에 이 파일만 있고, 위 글자와 같다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/judge-rows/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 주고 `CLAUDE_HARNESS_RULE_LOG`는 비운다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
