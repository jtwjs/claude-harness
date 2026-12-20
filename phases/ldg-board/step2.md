# Step 2: inbox-from-plugin

## 의도

- 질문이 사용자 몫인지 가르는 규칙을 한 곳에만 둔다. `seat.py`가 플러그인의 `inbox_read.py`를 부르고 자기 것을 지운다

## 읽을 것

- `docs/plans/ldg-2026-12-20/PLAN.md` 10절
- `plugins/claude-harness/skills/conductor/scripts/inbox_read.py` (고치지 않는다)
- `seat.py`의 Inbox 읽기 함수들과 `harness_installed`

## 작업

- 플러그인 폴더를 찾는 함수 하나: `installed_plugins.json`(`SEAT_PLUGINS_JSON`)의 `claude-harness@jtwjs-plugins` 가운데 `scope`가 `user`인 항목의 `installPath`. 없으면 None. 버전이 든 경로를 코드에 적지 않는다
- `installed_plugins.json`은 첫 항목이 사용자 범위라는 보장이 없다. 이 맥에는 다른 레포의 프로젝트 범위 항목이 둘째로 있다. `harness_installed`도 같은 항목의 버전을 보이게 한다
- `inbox_read.py`를 파일 경로로 불러온다. 경로나 파일 표식이 바뀌면 다시 불러온다. 바퀴마다 새로 불러오지 않는다
- 불러오지 못하면 상태판은 계속 돌고 경고 줄에 이유를 보인다. 꼴: `Inbox 못 읽음(하네스 플러그인 없음)`. 이때 질문이 0개로 보이지 않게 지금의 「Inbox 없음」 길을 탄다
- Inbox 폴더는 지금처럼 `SEAT_INBOX_DIR`가 정한다
- 플러그인으로 간 함수를 `seat.py`에서 지운다. 다른 곳에서도 쓰는 도움 함수(`_utc_epoch` · `_file_sig` · `_read_lines`)는 남긴다

## 하지 않을 것

- `inbox_read.py` 고치기, 새 테스트 파일(ADR-072). `tdd: false`
- `pick_checklists` · `link_threads` · 보는 칸의 그리기 바꾸기

## Acceptance Criteria

- 같은 임시 Inbox로 고치기 전 · 뒤의 `board.json`에서 `my_turn` · `threads` · `checklists` · `inbox` · `done_today`가 같다(열린 질문 · 고르고 안 보낸 질문 · 보관한 스레드 · 설계서 · 체크리스트 · 깨진 줄이 든 자료)
- 상태판을 켜 둔 채 `SEAT_PLUGINS_JSON`의 경로를 다른 사본으로 바꾸면 다시 띄우지 않아도 새 사본을 쓴다
- 플러그인이 없거나 `inbox_read.py`가 깨졌을 때 상태판이 계속 돌고 이유가 보인다
- 시험은 가짜 herdr나 따로 연 시험 세션, 임시 폴더로만 한다
- `bash scripts/syntax-check.sh` 실패 0
