# Step 3: queue-docs

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)
- plugins/claude-harness/skills/conductor/references/ledger.md (통째로)
- plugins/claude-harness/skills/conductor/references/seat.md (통째로)
- plugins/claude-harness/docs/terms.md (통째로)
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py 의 머리 글(step 1 · 2가 고친 뒤의 것)
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「키워드」의 「대기 줄」 · 「대기함」 줄 · 「상황별 동작」에서 「대기 줄」이 든 줄
- .claude/rules/non-obvious-patterns.md 의 「정본 글이 내는 개수 · 꼴을 바꾸면」 · 「개발 쪽 파일을 옮기거나 지우면」 줄

## 의도

- 대기 줄을 쓰는 길이 손에서 명령으로 바뀌었다. 지휘가 읽는 글 셋이 그 명령을 가리키게 하고, 낱말 둘을 낱말 장에 올린다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- `skills/conductor/references/session-end.md`
  - 「대기 줄을 적는다」 단계: 대기 줄은 장부 명령 `queue`로 쓴다고 고친다. 칸 다섯은 꼭 주고 없는 칸은 「없음」, 산출(PR · 버전 · 설계 세트의 자리)은 `--output`, PR 본문의 「배포 뒤 볼 것」은 `--after-deploy`다. 인자의 글자는 옮겨 적지 않고 스크립트 머리 글을 가리킨다
  - 지휘 설정에 대기함 자리가 없으면 명령이 쓰지 않고 알린다. 그때는 지금까지처럼 손으로 붙인다는 한 줄을 둔다
  - 「대기 줄의 꼴」 절: 줄의 꼴(칸 사이 ` / ` · 키 뒤 ` — ` · 날짜와 시각 · 끝 글자)은 명령이 만든다고 적고, 손으로 붙일 때도 같은 꼴을 따르게 한다. 「붙이기만 한다」 · 「같은 키로 올림 반영 줄」 · 「키의 꼴과 대기함 파일은 지휘 자리 문서가 정한다」는 뜻을 그대로 둔다
  - 「짝 없는 줄을 본다」 단계 옆에, 상태 명령이 명령을 거치지 않은 대기 줄의 수를 낸다는 한 줄을 둔다
- `skills/conductor/references/ledger.md`: 명령 표에 한 줄을 더한다(끝 보고의 올릴 것을 대기함에 적는다 → `queue <키> …`. 장부에는 명령이 판정 줄로 키를 남기니 따로 `add` 하지 않는다)
- `skills/conductor/references/seat.md`: 지휘 설정의 `secondBrain` 설명에 선택 칸 셋을 더한다. `queue`(대기함 자리. 지식 저장소 기준 상대 경로, 확장자 포함. 이미 있는 파일이어야 한다. 없으면 명령이 쓰지 않는다) · `queueTail`(줄 끝에 붙일 글자. 앞의 빈칸까지 값에 넣는다. 없으면 붙이지 않는다) · `queueSince`(명령을 거치지 않은 줄을 세기 시작할 날짜. 없으면 세지 않는다). 값은 지휘가 넣는다. 설정 꼴을 한 줄로 보인 자리에도 셋을 넣는다
- `docs/terms.md`: 두 줄을 더한다. 자리는 그 장의 차례 규칙을 따른다
  - `대기 줄`: 지휘가 지식 저장소로 올릴 것을 대기함 파일 끝에 붙이는 한 줄
  - `대기함`: 대기 줄이 쌓이는 지식 저장소 안의 파일
  - 낱말 장에 올린 뒤, 위 세 글에서 이 두 낱말을 풀어 쓴 괄호가 있으면 낱말 장의 기준(풀이를 남길 자리 · 뺄 자리)대로 본다. 기준이 애매하면 풀이를 그대로 두고 끝 메시지에 적는다
- 버전: 플러그인 버전 세 파일을 0.125.0으로 올린다(앞 PR이 올린 세 파일과 같은 곳)
- 실제 지휘 자리의 경로 · 실제 대기함 파일 이름 · 실제 키는 글에 쓰지 않는다. 예는 `<키>` · `<프로젝트>` 같은 자리 글자로 쓴다
- 이 step에서 고치지 않는 것: 규칙 파일 · 규칙 틀 · 장부 틀 · `conductor` SKILL.md(대기 줄을 말하는 줄이 없다) · 상태판

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `grep -rn '대기 줄\|대기함' plugins/claude-harness/docs plugins/claude-harness/templates plugins/claude-harness/skills/conductor`의 출력을 끝 메시지에 싣고, 줄마다 「명령으로 쓴다」와 어긋나는 글(손으로만 붙이라고 하는 글)이 0인지 적는다
- 세 글이 적은 인자 이름 · 설정 칸 이름이 스크립트의 `build_parser` · 설정 읽는 곳과 글자로 같다(이름마다 `grep -n`한 줄을 싣는다)
- `terms.md`의 두 줄이 위 글자와 같다
- 버전 세 파일이 0.125.0이다
