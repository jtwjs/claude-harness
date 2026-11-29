# Step 1: seat-setup

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/seat-template-2026-11-29/{PRD,ARCHITECTURE,ADR}.md`
- `plugins/claude-harness/hooks/lib/conductor.py`(설정 위치와 `~` 펼치기)
- `plugins/claude-harness/skills/conductor/scripts/tracks_status.py:24-28`(플러그인 스크립트가 `hooks/lib`를 불러오는 꼴)
- `plugins/claude-harness/templates/CLAUDE.md.tmpl`(템플릿 전례)
- `hooks/tests/test_seat_setup.py`(검증 세션이 쓴 테스트. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1~AC-16, AC-23~AC-26. AC-22는 개인 경로 부분만 채운다.
- 이유: 새 컴퓨터에서 한 번 깔면 설정과 연결이 모두 생긴다. 사람이 보지 않은 변경은 쓰지 않고, 사람이 쓴 것은 잃지 않는다.

## 작업

만들 파일(`plugins/claude-harness/` 기준)

- `skills/harness-init/scripts/seat_setup.py`: 파이썬 표준 라이브러리만 쓴다. 읽기 · 비교 함수는 step 2의 검사가 불러 쓰므로 import할 때 아무것도 실행하지 않는다(`if __name__ == "__main__"`).
- `templates/seat/CLAUDE.md.tmpl`: 지휘 역할, 절차를 찾는 표, 연결 줄 자리. 설계서 틀은 복사하지 않고 `sdd` 스킬의 `references/design.md` 「설계서」 절을 가리킨다. 절차의 정본은 `conductor` 스킬이니 본문을 옮겨 적지 않는다. 설치된 지휘 폴더에서는 `${CLAUDE_PLUGIN_ROOT}`가 바뀌지 않는다. 경로 대신 스킬 이름과 절 이름으로 가리킨다. 깔린 파일에 `{{`가 남으면 안 된다. `{{`가 없는 `#` 제목 줄을 하나 이상 두고, 연결 줄로 읽힐 `@` 글자는 쓰지 않는다.
- `templates/seat/.claude/settings.json`: `{"effortLevel": "xhigh"}`.

바꿀 파일: `hooks/lib/conductor.py`는 주석의 개인 경로 예시만 일반 예시로 바꾼다. 동작은 바꾸지 않는다.

명령과 종료 코드는 ARCHITECTURE 「스크립트 계약」이 정본이다. `CLAUDE_CONDUCTOR_CONFIG`가 있으면 그 파일을, 없으면 `~/.claude/conductor.json`을 쓴다. 출력 약속은 다음과 같다.

| 상황 | 출력 |
|---|---|
| 바꿀 것이 있다(`plan` 종료 0) | stdout에 바뀔 것을 보인다. 있는 파일은 바뀔 줄(unified diff), 새 파일은 경로와 내용, 링크는 자리와 대상, 폴더는 경로다. 마지막에 `확인값: <16진수>` 한 줄을 낸다 |
| 바꿀 것이 없다(`plan` · `apply` 종료 0) | stdout에 `바꿀 것 없음`. `확인값:` 줄은 없다. `apply`는 받은 확인값과 상관없이 이렇게 끝난다 |
| 연결 목록에 칸이 없다 | stdout에 `연결 안 함: <칸 이름>`. 칸마다 한 줄이다 |
| 막힌 스킬 자리 · 남은 연결 · 지킨 effort 값 | stdout에 `알림: `으로 시작하는 한 줄. 그 자리의 파일 이름이나 대상 경로(`effortLevel`은 칸 이름)를 넣는다. 경로의 공백은 `\ `로 바꾸지 않고 그대로 보인다. 알림은 종료 코드를 바꾸지 않는다 |
| 이미 있는 `CLAUDE.md`에 템플릿 줄이 없다 | stdout의 `참고: 템플릿에만 있는 줄` 아래에 그 줄을 그대로 보인다. 쓰지는 않는다 |
| 사람에게 물을 것(종료 1) | stdout에 `물을 것: `으로 시작하는 한 줄. 자리 바꾸기는 옛 자리와 새 자리를, 없는 레포는 그 경로를 넣는다 |
| 멈춤(종료 2) | stderr에 `멈춤: `으로 시작하는 한 줄. 없는 세컨드브레인이면 `clone`을, 깨진 JSON이면 파일 이름과 `<줄>:<칸>`을, 연결 목록 문제면 칸 이름과 값을 넣는다 |
| 쓰다가 실패(종료 3) | stdout에 `쓴 것: <경로>` · `못 쓴 것: <경로>`를 하나에 한 줄씩. stderr에 이유 |

지킬 것(ARCHITECTURE 「불변 규칙」 · 「연결을 쓰고 찾는 법」이 정본이다)

- 확인값은 인자, 지금 파일의 내용, 쓸 내용, 만들 링크 · 폴더에서 계산한다. 연결 목록의 내용도 넣는다. `apply`는 계획을 처음부터 다시 계산해 비교하고, 다르면 종료 2다. `--move-seat` · `--skip-missing-repos`를 확인값이 대신하지 않는다.
- 연결 줄을 읽는 정규식은 Claude Code 2.1.332와 같은 `(?:^|\s)@((?:[^\s\\]|\\ )+)`다. 쓸 때 공백은 `\ `로 바꾼다. 쓸 내용을 같은 방법으로 다시 읽고, 넣은 문서가 나오지 않으면 멈춘다.
- 이미 있는 연결 줄 · 훅은 `~` · `$HOME` · `${HOME}`을 펼치고 링크를 따라간 실제 경로로 비교한다. 훅은 `shlex`로 나눈 단어마다 비교한다. 셸 문법을 읽을 수 없는 훅은 건드리지 않는다.
- 연결 줄과 스킬 링크는 `<세컨드브레인>/<연결 목록의 값>`을 가리킨다. 세컨드브레인 안 링크를 따라간 실제 위치로 바꾸지 않는다.
- 남은 연결은 링크에 적힌 경로나 실제 경로가 세컨드브레인 안이면 센다. 세컨드브레인 안 링크가 밖을 가리켜도 놓치지 않기 위해서다. 세컨드브레인 경로가 바뀌는 계획이면 옛 경로도 본다.
- `conductor.json`에 이미 있는 경로의 실제 위치가 같으면 글자를 바꾸지 않는다. 홈 아래의 새 경로는 `~/…`로 적는다. JSON의 다른 칸(`secondBrain` 안의 다른 칸 포함)과 순서를 지킨다.
- 쓰기: 같은 폴더의 임시 파일에 쓴 뒤 바꿔 넣는다. 대상이 링크면 실제 파일을 바꾸고 링크는 둔다. 원래 권한을 지킨다. `conductor.json`은 마지막에 쓴다.
- 쓸 파일 · 폴더 · 링크의 자리를 실제 경로로 바꿨을 때 세컨드브레인 안이면 멈춘다. `.claude`나 `.claude/skills`가 세컨드브레인으로 가는 링크인 경우도 포함한다.

가린 샘플

```json
{"seat": "~/지휘 자리", "repos": ["~/작업 레포"], "secondBrain": {"path": "~/두뇌 저장소"}}
```

```json
{"imports": ["문서/원칙 하나.md"], "skills": ["스킬 모음/할 일"], "board": "도구/보드 판.py", "hubs": "허브 모음"}
```

이미 있을 수 있는 훅: `python3 "$HOME/두뇌 저장소/도구/보드 판.py" 2>/dev/null || true`

## Acceptance Criteria

- 개발 중: `python3 -m unittest hooks/tests/test_seat_setup.py`
- 판정: `verify.$step.test`(`{since}`는 브랜치 시작점). `hooks/test-map.tsv`가 바뀌어 전부 돈다
- 엣지 5축:
  - 빈 값·경계: `test_empty_folder_creates_everything`, `test_missing_manifest_keys_are_shown`, `test_without_second_brain`, `test_unmentioned_repos_stay`
  - 비정상 입력: `test_manifest_missing_or_broken_stops`, `test_unsafe_manifest_paths_stop`, `test_wrong_shapes_stop`, `test_broken_conductor_json_stops_with_position`, `test_missing_targets_stop`, `test_unrunnable_board_stops`, `test_same_skill_name_twice_stops`
  - 실패 경로: `test_missing_second_brain_folder_stops`, `test_partial_failure_keeps_config_and_resumes`, `test_missing_repos_ask_then_skip`, `test_board_failure_does_not_fail_hook`, `test_never_writes_into_second_brain`
  - 상태 전이: `test_second_run_writes_nothing`, `test_existing_imports_are_not_repeated`, `test_inert_import_text_does_not_count`, `test_existing_board_hook_is_not_repeated`, `test_taken_skill_slots_are_kept`, `test_leftover_links_are_reported`, `test_moved_second_brain_reports_old_links`, `test_human_files_are_preserved`, `test_symlinked_config_stays_a_link`, `test_seat_move_needs_its_own_approval`, `test_link_inside_second_brain_may_point_outside`
  - 동시성: `test_change_after_plan_is_refused`

## 검증 절차

1. 위 AC 명령을 실행한다. 이 레포에는 typecheck · build 명령이 없다(`.claude/harness.json`의 `verify`에 `test`만 있다).
2. `docs/seat-template-2026-11-29/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」과 대조한다.
3. 결과는 검증 세션이 판정 스크립트를 돌린 뒤 `phases/seat-template/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `.claude/harness.json`과 `hooks/test-map.tsv`도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽거나 쓰지 않는다. 레포 안 `.claude/`는 예외다. 실제 지휘 폴더는 고치지 않고, 지시문이 허용한 설계서만 읽는다. 세컨드브레인은 읽지도 고치지도 않는다. 직접 돌려 볼 때는 임시 `HOME`과 `CLAUDE_CONDUCTOR_CONFIG`를 쓴다.
- 레포에 사람 이름 · 실제 경로 · 세컨드브레인 폴더 이름을 쓰지 않는다. 재귀 강제 삭제 명령을 쓰지 않고, 임시 폴더는 그대로 둔다.
- 멈춤 조건: 문서에 없는 설계 결정(스키마 · API 계약 · 에러 처리 · 삭제 · 보안)이 필요하면 추측하지 말고 blocked로 알린다.
