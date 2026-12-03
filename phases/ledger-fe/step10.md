# Step 10: measure-ledger

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (PRD AC-14 · 설계서 「11. 공통 관심사」 개인정보 줄이 이 step의 정본이다)
- `plugins/claude-harness/skills/harness-init/SKILL.md` 「프론트 장부」 절 (step 6 결과. 이 절차대로 장부를 만든다)
- `plugins/claude-harness/templates/stacks/README.md` 「장부」 절 · `plugins/claude-harness/templates/stacks/fe/ledger/{frontend,checkpoints}.md` (step 5 결과)
- 실측 레포: stack-kits의 `react-vite` kit(공개 레포, 사용자 결정 2026-12-03 · AI 추천 수용). 이 worktree 밖 임시 복사본에서만 다룬다

## 의도

- 채우는 수용 조건: AC-14
- 이유: 새 장부 절차가 실제 프론트 레포에서 돌고, 채운 장부가 ≈4KB 안에 드는지(가정) 처음 잰다.
- tdd: false — 실측 기록 문서다. 판정은 수치 · 확인 포인트 결과와 검증 세션의 재검토다

## 작업

1. 임시 복사본을 만든다: `mktemp -d`로 이 worktree 밖에 폴더를 만들고 `git clone --depth 1 https://github.com/jtwjs/stack-kits.git <그 폴더>`. 기준 커밋은 `git -C <그 폴더> rev-parse HEAD`로 잰다. 실측 대상은 그 안의 `react-vite/` 폴더다. stack-kits 원격에 push · PR 하지 않는다
2. `harness-init` 「프론트 장부」 절의 기존 갈래로 장부를 만든다.
   - 실측 레포의 파일은 읽기만 한다. 실측 레포에 장부 · 규칙 · 설정을 쓰지 않고, 그 레포에서 git 명령으로 상태를 바꾸지 않는다
   - 장부 초안은 이 레포 밖 임시 폴더에 쓴다(레포 안에 실측 레포 원문을 두지 않는다)
   - 갈래 질문 · 쓰기 승인 같은 사람 확인 자리는 넘김 메시지의 답을 쓴다. 메시지에 답이 없는 자리를 만나면 추측하지 않고 「미정」으로 두고 끝 메시지에 적는다
3. 잰다: 장부 바이트(`wc -c`, ≈4KB를 넘으면 나눈 파일마다) · 결정 칸 수 · 「미정」 수 · 「규칙 따름」 수 · 확인 포인트 줄마다 ✅ · ❌와 ❌ 이유
4. `docs/ledger-2026-12-03/MEASURE.md`를 새로 만든다.
   - 공개 레포라 장부 전문 · 바이트 · 위 수치 · 확인 포인트 결과를 남긴다(사용자 결정)
   - 머리에 실측 대상 `jtwjs/stack-kits` `react-vite/`와 기준 커밋 sha를 적는다. 로컬 임시 폴더 경로는 적지 않는다
   - 알려진 한계 한 줄: kit은 실제 서비스가 아니라 인가 · 동시성 결정이 적다
   - 걸린 시간이나 비용 같은 숫자는 잰 것만 적는다. 못 잰 것은 `미측정: 방법 / 기한`
5. 끝 메시지에 MEASURE.md 경로와 수치 요약을 적는다. 검증 세션이 확인 포인트로 다시 검토한다(설계서 「이 세션이 정한 것」)

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과. 이 레포에는 typecheck · build가 없다
- `docs/ledger-2026-12-03/MEASURE.md`에 바이트 · 「미정」 수 · 확인 포인트 줄마다 ✅ · ❌가 있다
- `git diff --name-only HEAD~1` 결과가 `docs/ledger-2026-12-03/MEASURE.md` 하나다
- 임시 복사본에서 `git status --short`가 장부를 만든 뒤에도 비어 있다(장부 초안은 복사본 밖에 쓴다. 끝 메시지에 출력을 적는다)

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 검증 세션이 `checkpoints.md`로 장부를 다시 검토하고, MEASURE.md에 개인정보 · 로컬 경로가 없는지 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실측 레포에 쓰지 않는다. 실측 레포의 비밀값 파일(`.env*` 등)을 열지 않는다. 브라우저 · 개발 서버 · 유료 도구를 실행하지 않는다.
- 이 레포에 임시 폴더 경로 · 사람 이름 · 홈 경로를 쓰지 않는다.
- 멈춤 조건: clone이 실패하면 다시 시도하지 않고 출력과 함께 검증 세션에 보낸다.
