# Step 2: mark-unknown

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/fit-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3 · AC-4 · AC-5 · AC-8 · AC-10
- docs/plans/fit-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-4 · 「코드 지도」 · 「상세 설계」의 「모형에 더하는 값」
- dotfiles/herdr/seat/seat.py: `parse_progress` · `BoardLoop`의 `_gh_poll` · `once` · `_bare_model` · `_ws_labels` · `_once` · `conductor_progress` · `gh_scan` · `_gh_failed` · `_ps_rows` · `verify_count`

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-5 · AC-10. 앞 step의 그리기가 읽을 줄 아는 「모름」 값을 읽기 쪽이 넣는다

## 작업

`dotfiles/herdr/seat/seat.py`의 읽기와 모형만 바꾼다. 그리기는 앞 step에서 끝났다.

- `conductor_progress(conf, note_status)`: 순서 파일이 없거나(`FileNotFoundError`) 지휘 자리가 없으면 `None`. 다른 읽기 오류는 `{"why": "못 읽음"}`. 「지금 하는 묶음」 제목이 없으면 `{"why": "묶음 제목이 없음"}`. 표의 꼴이 다르거나 줄이 없으면 `{"why": "표를 못 읽음"}`. 바퀴를 오류로 끝내지 않는 것은 지금과 같다
- `gh_scan(...)`의 결과에 `"skipped"`(git이 실패해 건너뛴 레포 이름 목록)를 더한다. 후보를 고르는 판정은 그대로다. `_gh_failed`는 지난 `skipped`를 잇는다. 모형의 `gh`에도 넣는다
- `_ps_rows`가 프로세스 목록을 못 읽은 것과 빈 목록을 가르고, `verify_count`를 거쳐 모형의 `cleanup.verify`가 `None`이 된다
- `_once`: 워크스페이스 목록을 못 읽었고(빈 사전) 지휘를 못 찾았고 후보도 0이면 `conductor_unknown`을 참으로 넣는다. 깨움 판정에 넘기는 값은 그대로다
- 트랙 기록(`tracks.jsonl`)이 있는데 열지 못하면 `warnings`에 「트랙 기록 못 읽음」을 넣는다. `_read_lines`는 고치지 않는다
- `_bare_model`에 `"blind": True`를 넣고, 그 모형을 그리는 두 곳이 `rows`도 넘긴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (이 레포의 `verify.test`다. `verify.typecheck` · `verify.build`는 비어 있다)
- tdd: false 사유: ADR-072(이 레포는 지금 새 테스트를 쓰지 않는다)
- 위 값마다 못 읽는 경우를 하나씩 만들면 모형에 정한 값이 들어간다
- `wake.jsonl` · `tracks.jsonl`에 쓰는 줄이 고치기 전과 같다(R-2)

## 검증 절차

1. 검증 세션이 위 명령과 아래를 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`만 돌려도 된다
2. 검증 세션이 임시 폴더와 가짜 `herdr` 응답으로 못 읽는 경우를 하나씩 만들어 화면까지 본다
3. 결과는 검증 세션이 `phases/fit-board/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · ADR 본문 · `phases/*/` · `docs/plans/`)을 고치지 않는다
- `~/.claude` 아래와 실제 지휘 자리의 칸 · 파일 · 상태 폴더(`~/.local/state/herdr-seat`)를 읽거나 쓰지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포다. 사람 이름 · 실제 컴퓨터 경로 · 실제 장부 내용을 코드 · 주석 · 커밋에 쓰지 않는다
