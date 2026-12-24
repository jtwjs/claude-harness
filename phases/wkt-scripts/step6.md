# Step 6: shared-commit-trailing-words

## 읽어야 할 파일

- CLAUDE.md
- 하네스 레포 docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/shared_commit.py (통째로)
- plugins/claude-harness/hooks/lib/worktree_session.py (`pieces`가 낱말을 만드는 곳)
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「상세 설계」의 「공유 파일 커밋(`shared-commit`)」

## 의도

- 앞 PR의 마지막 리뷰가 낸 경고 하나(f0a561f-1)를 고친다: 공유 파일 커밋 훅이 커밋 명령의 낱말 가운데 명령이 아닌 것을 경로 인자로 읽는 자리가 하나 있다. 꼴은 넘김 메시지에 있다. 이 글 · 커밋 · 주석에는 꼴을 적지 않는다
- 정함: 사용자 · 2026-12-24(이 PR에서 고친다)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 검증 세션이 장면으로 돌려 확인한다

## 작업

- 넘김 메시지의 꼴에서 공유 파일이 든 커밋이 막히게 한다
- 그대로여야 하는 것: 넘김 메시지에 적은 「아닌 것」 둘(따옴표 안 · 낱말 가운데)은 판정이 지금과 같다. 커밋 메시지 안의 글자도 지금처럼 가려진다
- 고치는 자리는 `shared_commit.py` 안으로 한다. 공통 함수(`worktree_session.py`의 `pieces`)를 고쳐야만 되면 구현하지 않고, 왜 그런지와 다른 훅(가드 · 읽지 않고 열기 · 통째 담기)에 닿는 것을 검증 세션에 먼저 알린다
- 막는 범위를 넘김 메시지보다 넓히지 않는다. 넓어지는 곳이 보이면 구현하지 않고 알린다
- 셸 머리 주석이 달라진 동작을 말하면 맞춘다. 주석에도 꼴은 적지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-scripts/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
