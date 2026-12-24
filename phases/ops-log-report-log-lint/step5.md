# Step 5: real-env-lint

## 읽어야 할 파일

- docs/plans/ops-log-2026-12-24/PRD.md: 「수용 조건」의 AC-6 · AC-7
- .github/workflows/kits.yml (틀 CI가 돌리는 명령)

## 의도

- 채우는 수용 조건: AC-6 · AC-7 — 실제 도구로 돌려 출력을 남긴다
- kind: measure · tdd: false — 실제 환경 step이다. 검증 세션이 돈다

## 작업

- 화면 틀 셋 각각에서 의존성을 깔고(`pnpm install --frozen-lockfile`) `pnpm lint`를 돌려 오류 0건 출력을 남긴다
- 틀마다 `src` 아래 파일 하나(`kits/nextjs`는 `app` 아래 파일 하나도)에 `console.log("x")` 한 줄을 넣고 `pnpm lint`를 돌려 `no-console` 오류 출력을 남긴다. `console.error("x")` · `console.warn("x")`로 바꿔 오류 0건을 본다. 넣은 줄은 `git checkout -- <파일>`로 되돌리고 `git status --short`가 비었는지 본다
- 틀마다 `pnpm test`(설정 시험 포함)를 돌려 통과 출력을 남긴다
- `service.md`: AC-6의 세 명령(규칙 이름 2 · `paths:` 넷 · 4096바이트 이하)의 출력을 남긴다
- push 뒤 틀 CI(`kits.yml`)의 그 커밋 결과를 `gh run list --workflow kits.yml --branch feature/ops-log -L 1 --json headSha,conclusion`으로 본다

## Acceptance Criteria

- `summary`에 틀 셋의 린트 0건 출력 · 어김을 막은 출력 · 시험 통과 출력 · `service.md` 세 명령의 출력이 있다

## 검증 절차

1. 검증 세션이 돌리고 `phases/ops-log-report-log-lint/index.json`의 이 step에 적는다

## 금지사항

- 심은 어김을 커밋하지 않는다. 틀의 lock 파일이 바뀌면 되돌린다
