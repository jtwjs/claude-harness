# Step 3: move-cells-stop

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`(설계서 「운영 장부 구성 초안」 · 「5. 트레이드오프」 둘째 줄 · 「8. 상황별 동작」 「마이그레이션 파일을 고침」 행)
- step 2가 만든 `plugins/claude-harness/templates/stacks/ops/ledger/operations.md` · `checkpoints.md`(가리킬 묶음 이름 · 채점 기준 표 꼴)
- 고칠 파일(`plugins/claude-harness/templates/stacks/` 아래): `be/ledger/backend.md` · `backend-data.md` · `backend-ops.md` · `checkpoints.md`, `fe/ledger/frontend.md` · `checkpoints.md`, `ledger-lenses.md`
- 하네스 레포 `.claude/rules/non-obvious-patterns.md` 「규칙 줄을 다른 파일로 옮길 때」(받는 파일 `paths:`가 좁아지는 문제)
- `hooks/tests/stack-packs.sh`(고치지 않는다. BE · FE 장부 틀 검사가 계속 통과해야 한다)

## 의도

- 채우는 수용 조건: AC-2의 다른 층 몫(백엔드 데이터 · 백엔드 본 · 프론트 「멈춤」 절), AC-3(칸 6곳 옮김 · 「규칙 따름」 한 줄 · 남길 칸 넷 · 복구 줄 옮김), AC-6의 BE · FE 채점 기준(기준 · 출처 표)
- 이유: 배포 결정이 두 장부에 두 벌로 남지 않게 한 곳으로 모은다(하네스 레포 ADR-055 D1). 되돌릴 수 없는 변경이 그 변경이 일어나는 파일 옆에서 멈추게 한다(D7)
- tdd: false — 템플릿 글 변경이다. 자리 · 이름 검사는 이미 있는 `stack-packs.sh`가 본다

## 작업

경로는 `plugins/claude-harness/templates/stacks/` 아래다.

1. 옮길 칸 6곳: 표 행을 지우고, 그 행의 배우는 칸 줄도 지운다(운영 장부 배우는 칸에 이미 있다). 묶음에 남은 행이 없으면 표와 배우는 칸 주석을 지우고 `## ` 제목과 「규칙 따름」 줄만 남긴다.
   - `be/ledger/backend-data.md` 「배포와 되돌리기」 두 행 → 「규칙 따름: `operations.md` 「되돌리기」(배포 순서 · 되돌리는 법). 마이그레이션을 바꾸면 그 묶음을 읽는다」. 있던 「규칙 따름: `db.md`(컬럼 삭제는 두 배포)」 줄은 그대로 둔다
   - `be/ledger/backend-ops.md` 「조용한 장애」 「알림 기준과 중복 알림」 · 「인증서 · 도메인 만료」 → 「규칙 따름: `operations.md` 「알아차리기」(알림 기준 · 인증서 만료)」. 「로그로 디스크가 차는 것」 → 같은 줄에 「· 「실행과 상태」(로그 크기 한도)」. 「안 돈 작업을 아는 법」은 남긴다
   - `be/ledger/backend-ops.md` 「비용과 복구」 「백업 주기 · 잃어도 되는 기간 · 복구 시간」 · 「복구를 해 봤나」 → 「규칙 따름: `operations.md` 「데이터 지키기」(백업 · 복구 연습)」. 「유료 호출 상한과 기록 단위」는 남긴다
   - `be/ledger/backend-ops.md` 「경계와 운영 기동」 「네트워크 · 클라우드 · DB · 앱 권한 경계」 → 「규칙 따름: `operations.md` 「권한과 비밀값」(권한 경계)」. 나머지 두 행은 남긴다
   - `fe/ledger/frontend.md` 「성능 · 캐시 · 배포」 「호스팅」 → 「규칙 따름: `operations.md` 「내보내기」(호스팅)」. 「화면 오류 수집 도구와 알림 받는 곳」은 남긴다
   - 남길 칸 넷(유료 호출 상한 · 안 돈 작업 · 상태 확인 주소 · 화면 오류 수집)은 글자를 바꾸지 않는다
2. 「멈춤」 절을 장부마다 끝에 더한다. 머리 문단은 step 2 운영 장부 「멈춤」 절과 같은 두 줄(쓰기 전에 멈추고 묻는다 · 코드 리뷰가 🔴로 낸다)이다.
   - `be/ledger/backend-data.md`: 칼럼 이름 바꾸기 · 지우기를 한 배포에서 한다
   - `be/ledger/backend.md`: 비밀값 · 토큰을 로그에 남긴다
   - `fe/ledger/frontend.md`: 비밀값을 공개 환경 변수 · 번들에 넣는다
   - 장부마다 끝에 한 줄: 레포 고유 멈춤 줄은 이 절에 더한다
3. `be/ledger/checkpoints.md` · `fe/ledger/checkpoints.md`를 채점 기준 표로 다시 쓴다(하네스 레포 ADR-055 D9). 제목은 「… 장부 채점 기준」. 머리 문단은 step 2 운영 `checkpoints.md`와 같은 꼴이다. 표 `| 기준 | 출처 |`. 첫 줄은 공통 기준(「칸마다 결정이 틀 「안 정하면」 줄이 말하는 일을 막는다」 · 「장부 칸: 모든 칸」). 나머지는 지금 체크박스 줄을 글자 그대로 기준 칸에 옮기고, 출처 칸에 그 줄이 보는 묶음을 「장부 칸: <파일> 「<묶음>」」으로 단다. 한 묶음에 안 걸리는 줄(결정 칸이 다 찼다 · 구조 문서 · AGENTS.md · 짧게 썼다)은 「장부 칸: 적는 법」. BE 줄 「백업에서 복구를 한 번 해 봤다」는 지운다(step 2가 운영 채점 기준에 넣었다). 줄을 더하거나 뜻을 바꾸지 않는다
4. `ledger-lenses.md`에 「운영 장부 묶음」 열을 마지막에 더한다. 배포와 되돌리기 → `operations.md` 「내보내기」 · 「되돌리기」, 관측 → 「알아차리기」, 비용과 복구 → 「데이터 지키기」 · 「비용과 용량」, 보안 → 「권한과 비밀값」, 나머지 「없음」. 백엔드 칸에서 행이 다 옮겨진 묶음(`backend-data.md` 「배포와 되돌리기」)은 빼고, 빼서 칸이 비면 「없음」. 머리 설명의 「프론트 · 백엔드 장부」를 세 장부로, 둘째 줄의 확인 포인트 파일 목록에 `ops/ledger/checkpoints.md`를 더하고 「확인 포인트」를 「채점 기준」으로 고친다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(기존 `stack-packs.sh` 장부 줄이 계속 통과)
- 검증 세션 대조: 옮긴 6곳의 행 없음 · 「규칙 따름」 줄이 가리키는 운영 장부 묶음 · 항목이 실재 · 남길 칸 넷 글자 그대로 · 멈춤 절 셋 · 채점 기준 두 파일의 출처 값이 모두 「장부 칸:」 또는 「실수 기록:」로 시작 · lenses 참조가 모두 장부 `## ` 제목과 맞음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글에서 ADR을 가리킬 때는 「하네스 레포 ADR-055 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. 옮길 칸 목록 밖 칸(예: 백엔드 「설정과 작업」의 비밀 값 보관 자리)은 옮기지 않는다(설계서 비목표).
- 쌓기만 하는 기록(지난 트랙 `docs/` · ADR 본문 · `phases/*/`)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다.
- 운영 장부 틀(step 2 산출물) · 에이전트 · 스킬 글은 고치지 않는다. 가리킬 묶음 이름이 운영 장부에 없으면 고치지 말고 멈추고 알린다. `.claude/rules/` · `CLAUDE.md`는 고치지 않는다.
