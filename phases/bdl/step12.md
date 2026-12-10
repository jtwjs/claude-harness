# Step 12: followup-paths-observe

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/ADR.md` D6(장마다 `paths:`)
- 고칠 파일: `plugins/claude-harness/templates/stacks/be/ledger/backend.md` · `fe/ledger/frontend.md` · `stacks/ledger-lenses.md` · `plugins/claude-harness/skills/harness-init/SKILL.md` 「장부」 절 7번
- 참고(고치지 않음): `stacks/be/rules/{domain,service}.md` 2줄 `paths:`

## 의도

- PR #216 뒤 지휘가 두 장부를 맞대 보고 찾은 빈 곳 둘을 고친다(사용자 2026-12-10 「바로 후속 PR로」)
- ① 백엔드 서비스 파일이 어느 장 `paths:`에도 안 걸려, `sdd` 없이 작은 수정을 하면 장부가 안 실린다. 소유권 검사 · 인가 · 구조 결정이 실제로 들어가는 곳이다
- ② 프론트 장부에 관측(화면 오류 수집 · 알림) 칸이 없어 큰 틀 체크리스트의 관측 줄 프론트 칸이 「없음」이다
- tdd: false — 템플릿 · 스킬 글 변경이다

## 작업

1. `backend.md` frontmatter: 서비스 파일 glob을 더한다(트랙 판단: 본 장. 인증과 인가 · 구조 묶음이 든 장이다). Kotlin `**/service/**` · `**/application/**` · `**/usecase/**` · `**/domain/**` · `**/*Service.kt` / Nest `**/*.service.ts` · `**/domain/**`. `paths:` 값과 주석 둘째 줄의 두 팩 값을 같이 고치고, 주석 첫 줄의 「API · 보안 파일을 만질 때」를 「API · 보안 · 서비스 파일을 만질 때」로 고친다
2. `harness-init/SKILL.md` 「장부」 절 7번의 장마다 묶음 목록(「API · 보안 / 마이그레이션 · 저장소 / 설정 · 워커 · 테스트」 꼴)에서 본 장을 「API · 보안 · 서비스」로 고친다. 기존 레포면 서비스 경로도 실제로 걸리는지 보고 glob을 고친다는 뜻이 드러나야 한다
3. `frontend.md` 「성능 · 캐시 · 배포」 표에 행 하나: 「화면 오류 수집 도구와 알림 받는 곳」. 그 묶음 배우는 칸 주석에 한 줄: 「- 오류 수집: 화면에서 난 오류를 사용자 신고로 처음 안다」
4. `ledger-lenses.md` 「관측」 행 프론트 칸 「없음」을 `frontend.md` 「성능 · 캐시 · 배포」로 바꾼다. 「비용과 복구」 · 「외부 연동」 프론트 칸은 「없음」 그대로
5. 레포 사본 꼴 바이트(배우는 칸 주석과 frontmatter `#` 주석 줄을 뺀 값)로 `backend.md` · `frontend.md`를 재서 보고한다. `backend.md`는 4096 아래여야 한다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1~4가 글에 있고, lenses 참조가 모두 장부 `## ` 제목과 맞는다. 검증 세션이 실측 복사본으로 서비스 파일 하나 고칠 때 실리는 합을 잰다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(지난 트랙 `docs/` · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 실측 대상 레포의 이름 · 경로 · 내용을 쓰지 않는다. `.claude/rules/`는 고치지 않는다(규칙 diff 0이어야 트랙 머지).
