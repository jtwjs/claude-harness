# Step 11: review-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/ADR.md` · `RULE-MAP.md`
- 고칠 파일: `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md` · `stacks/ledger-lenses.md` · `stacks/README.md` 「장부」 절 나누기 줄 · `docs/bdl-2026-12-10/RULE-MAP.md`
- 참고(고치지 않음): `stacks/be/rules/service.md` 「로그」 · `stacks/fe/ledger/frontend.md` · `skills/sdd/references/interview.md` 장부 줄

## 의도

- 새 맥락 리뷰 1회차 🟡 셋을 고친다. 셋 다 「`paths:`나 관점 지도 때문에 실제 설정에서 줄이 안 실리거나 안 읽힌다」는 문제다
- tdd: false — 템플릿 글 변경이다. 새 테스트는 「필요한 테스트」 기준에 맞지 않아 쓰지 않는다

## 작업

1. 비밀값 로그 줄(리뷰 94273bf-1): `be/kotlin-spring/rules/kotlin.md` 「로그」에 「시크릿 · 토큰 · 개인정보는 찍지 않는다(필터 · 컨트롤러에서도)」 한 줄을 되살린다. 옛 판은 모든 `.kt`에 실리던 줄인데, `service.md`로만 옮기자 필터 · 컨트롤러 파일에서 빠졌다. 「로그 원칙은 `service.md`에 있다」 안내 줄은 「나머지 로그 원칙」으로 고친다. `RULE-MAP.md`의 그 줄(옛 `ks/kotlin.md:24`) 행에 「비밀값 줄은 `kotlin.md`에도 남김(실리는 범위 유지)」을 적는다
2. 관점 지도 빠진 묶음(리뷰 94273bf-2): `ledger-lenses.md` 표에 행 하나를 더한다 — 관점 「구조와 API」, 묻는 것 「이 변경이 페이지 · 모듈 · API 꼴을 새로 만들거나 바꾸나?」, 프론트 `frontend.md` 「역할과 페이지」 · `frontend.md` 「화면 구조」, 백엔드 `backend.md` 「API」 · `backend.md` 「구조」. 묶음 이름은 장부 `## ` 제목 글자 그대로
3. 제품 계측 나누기(리뷰 94273bf-3): `README.md` 「장부」 절 나누기 줄의 프론트 1차 나누기를 「「테스트와 확인」을 `frontend-testing.md`로 떼고」로 되돌리고, 「「제품 계측」은 본 장부에 남긴다(이벤트를 보내는 앱 코드에 실려야 한다)」를 더한다. 2차 나누기 문장은 그대로
4. 바꾼 뒤 `kotlin.md` 바이트를 보고한다(≈4KB 이하)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1~3이 글에 있고, 장부의 `## ` 묶음이 모두 관점 지도에서 한 번 이상 가리켜진다. 프론트 장부 나눔 크기는 검증 세션이 다시 잰다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(지난 트랙 `docs/` · ADR 본문 · `phases/*/`)은 고치지 않는다. 이 트랙의 `RULE-MAP.md`는 고친다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 리뷰 🟢 제안은 이 step에서 고치지 않는다(PR 알려진 한계로 간다).
