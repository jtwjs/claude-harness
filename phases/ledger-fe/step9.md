# Step 9: kit-handoff

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ADR}.md`. 설계서 질문 재료 6(🆕 행) · 질문 재료 8 · ADR-032 D3이 이 step의 정본이다
- `plugins/claude-harness/templates/stacks/fe/rules/*.md` · `plugins/claude-harness/templates/stacks/fe/*/rules/*.md` (step 2~4 결과의 「린트가 막는 것 · 못 막는 것」 절. 「kit에 아직 없음」 줄을 모은다. 읽기만)
- `plugins/claude-harness/templates/stacks/fe/react-vite/pack.md` (kit 경로 · `fullstack/apps/web`을 같이 고친다는 줄. 읽기만)

## 의도

- 채우는 수용 조건: AC-18 · AC-16(「kit에 아직 없음」 줄이 넘김 목록에 있다)
- 이유: 이 트랙은 stack-kits를 고치지 않는다. 규칙 글이 「kit에 아직 없음」이라고 적은 것을 다음 재정비가 빠짐없이 받게 한다.
- tdd: false — 문서 산출물이다. 판정은 질문 재료 6 · 8과의 줄 대조다

## 작업

1. `docs/ledger-2026-12-03/KIT-HANDOFF.md`를 새로 만든다.
   - 머리: 다음 stack-kits 재정비가 받을 목록이다. 기준 kit 커밋 c761456. kit을 고칠 때 단독 `react-vite` kit과 `fullstack/apps/web`을 같이 고친다
   - 표 `| # | kit 경로 | 할 일 | 이유 | 하네스 규칙 줄 |`
   - 행 1: `fe/` 규칙 파일들의 「kit에 아직 없음」 줄 전부. 한 줄당 한 행. 설계서 질문 재료 6의 🆕 행과 수가 같아야 한다(다르면 끝 메시지에 차이와 이유를 적는다). 로컬 규칙은 kit `eslint-rules/`에 두고 `config.test.js`처럼 일부러 위반한 코드로 테스트한다는 줄을 표 위에 둔다
   - 행 2: 질문 재료 8 항목 여섯 — `export default` 금지 메시지의 `export *` 문구 고치기(질문 9) · `boundaries/dependencies` `default: "allow"`에서 경로 해석 실패 import가 조용히 통과하는지 위반 코드로 확인 · nextjs kit FSD(라우트 루트 `app/` · 레이어 `src/` · react-vite kit FSD 린트 옮기기) · 버전 · 설정 맞추기(질문 재료 5 「기본」 줄) · 컴포넌트 폴더 꼴과 kit 예제 파일 맞추기 · 훅 예제는 슬라이스 `model/`, kit tdd 제안은 하네스 팩 tdd 제안과 같은 대상
   - 기성 플러그인 규칙 이름이 「이름 확인 필요」인 행은 그 표시를 그대로 둔다
2. 이 파일은 공개 레포에 커밋된다. 외부 자료 문장 · 사람 이름 · 홈 경로를 쓰지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과. 이 레포에는 typecheck · build가 없다
- `grep -c 'kit에 아직 없음' plugins/claude-harness/templates/stacks/fe/rules/*.md plugins/claude-harness/templates/stacks/fe/*/rules/*.md`의 합과 `KIT-HANDOFF.md` 행 1 묶음 행 수를 끝 메시지에 같이 적는다
- `KIT-HANDOFF.md` 표의 행마다 kit 경로 칸과 이유 칸이 비어 있지 않다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 설계서 질문 재료 6의 🆕 행 · 질문 재료 8 항목과 줄마다 대조한다(AC-18).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- stack-kits 레포를 clone · 수정 · PR 하지 않는다. 웹을 새로 읽지 않는다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
