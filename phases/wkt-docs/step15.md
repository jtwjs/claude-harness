# Step 15: review-round3-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/docs/terms.md: 워크트리 낱말 넷
- plugins/claude-harness/skills/conductor/references/dispatch.md: 「6. 트랙 예외 승인」(표 전체)
- plugins/claude-harness/templates/.claude/references/tracks.md: 「세션 지시」 절

## 의도

- 채우는 수용 조건: AC-21. 글 리뷰 3회차 뒤 남은 🟡 둘과 한 줄짜리 🟢 셋을 고친다. 리뷰 상한 뒤 한 번 더 고치는 것이라(지휘, 2026-12-24) 적은 줄만 고친다. 고치다 다른 곳이 걸리면 넓히지 않고 끝 메시지에 다음 후보로 적는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

- 🟡 한 장 8절 첫 문단: 「그 파일이 공유 파일 목록에 들어 있으면, 승인받아도 `shared` 워크트리에서 고친다」를 「그 밖에는 그 경로를 맡은 역할이나 `shared`가 고친다」 뒤로 옮긴다. 「그 밖에는」이 「승인하지 않으면」을 가리키게 하려는 것이다. 옮긴 문장은 「공유 파일 목록에 든 파일은 승인 대상이 아니다. 늘 `shared` 워크트리에서 고친다」로 고쳐 쓴다
- 🟡 `dispatch.md` 「6. 트랙 예외 승인」의 판정 표 바로 아래(「판정은 해당 이슈에 코멘트로 남긴다」 앞)에 한 줄을 더한다: 「공유 파일 목록(`.claude/harness.json`의 `worktree.sharedPaths`)에 든 파일은 승인하지 않고 「공유 구역 PR로 분리」로 판정한다. 승인해도 그 트랙의 커밋이 훅에 막힌다」. 표의 행은 고치지 않는다
- 🟢 한 장 2절과 3절에서 PR이 여럿일 때의 브랜치를 `feature/<역할>-<주제>-<PR 주제>`로만 든 두 곳: 임시 워크트리의 작업이면 `feature/<역할>-tmp-<작업>-<PR 주제>`라고 한 마디를 잇는다
- 🟢 `terms.md`의 임시 워크트리 줄: 「머지되면 지운다」를 「그 작업의 마지막 PR이 머지되면 지운다」로
- 🟢 `tracks.md` 틀 「세션 지시」의 「트랙 이름과 소유 경로(위 표의 그 행)」: 「트랙 이름(`<역할>-<주제>`)과 소유 경로(위 표에서 그 역할의 행)」로

- 그 밖의 줄은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-docs/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
