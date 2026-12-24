# Step 5: spec-phase-test2-fixes

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/plan.md: 「2. 범위」 · 「3. Step 분해 원칙」
- plugins/claude-harness/skills/sdd/references/implement.md: 「병렬 갈래 (나눔 모드)」
- plugins/claude-harness/docs/worktrees.md: 「6. 서버」(읽기만)

## 의도

- 세 단계 구조의 글 시험 2회차에서 이 구조가 새로 만든 빈칸 여섯을 메운다(지휘, 2026-12-24). 이 PR의 고침은 이 여섯에서 닫는다. 새 구조나 새 절차는 더하지 않는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

모두 `plan.md` 「2. 범위」의 세 단계 표 아래 줄과 「3. Step 분해 원칙」이다. `implement.md`는 같은 말을 옮겨 적은 줄이 있을 때만 맞춘다

1. BE phase의 계약 견주기 줄: 「BE phase의 마지막 step은 수용 조건에 「다시 만든 계약 파일이 … 같다」를 둔다」를 버린다. 수용 조건으로 두지 않는다. 새 말: BE phase의 마지막 step에서 계약 파일을 다시 만들고, 그 phase 워크트리를 만든 트랙 브랜치 커밋(phase 브랜치가 갈라진 커밋. 스펙 phase가 없으면 머지된 계약 파일이 든 커밋)의 계약 파일과 diff를 내 검증 세션에 보낸다. 검증 세션이 diff를 보고 가른다. 꼴은 경로 · 필드 · 필수 여부 · enum · 에러다. 설명 글과 순서만 달라진 것이 분명하면 달라진 파일을 커밋하고 이어 간다. 꼴이 바뀌었거나 애매하면 바뀐 것으로 보고 아래 「계약을 바꿔야 하면」 줄로 간다
2. 스펙 phase 줄에 한 마디: 스펙 phase의 step은 `tdd: false`(사유: 수용 조건을 맡지 않는다)이고, 「의도」에는 굳히는 계약(경로 · 요청 · 응답 · 에러 꼴)을 적는다
3. 「phase는 끝까지 돈다」 줄의 「스펙 phase만 이 줄의 예외다(§2)」: 「스펙 phase와 붙임 phase는 이 줄의 예외다(§2)」로. 붙임 phase 줄에는 「수정 step을 더했으면 그 뒤에 실제 환경 step을 다시 돈다. 다시 도는 것이 그 phase의 마지막이다」를 잇는다
4. BE phase 줄에 한 마디: 계약 파일은 마지막 step에서 다시 만든다. 그 앞에 꼴을 바꿔야 한다는 것을 알면 그때 멈춘다. 멈춘 step은 「판단 불가/차단」(`blocked`)으로 적는다
5. 「계약을 바꿔야 하면」 줄의 「다른 쪽 구현 세션도 지금 step의 끝에서 멈추게 하고」: 「다른 쪽 구현 세션은 지금 step의 판정까지 끝낸 뒤 다음 넘김을 보내지 않는 것으로 멈추고」로. `implement.md`의 같은 줄도 맞춘다
6. 붙임 phase 줄에 한 마디: 붙임에서 띄우는 BE와 FE는 `${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md` 「서버」 절의 「자기 코드를 띄워 보는 서버」다. 검증 세션이 포트를 옮겨 띄우고 자기가 띄운 것만 끈다

고치지 않는 것

- 한 장(`docs/worktrees.md`)과 이 목록 밖의 줄. 고치다 다른 곳이 걸리면 넓히지 않고 끝 메시지에 적는다
- 여섯 줄이 서로 또는 다른 줄과 부딪치면 넣지 말고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-session/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
