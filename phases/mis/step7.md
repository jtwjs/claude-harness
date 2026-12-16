# Step 7: real-run-2

## 읽어야 할 파일

- CLAUDE.md, docs/mis-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-065 결정 6, PRD AC-8 ~ AC-11)
- `phases/mis/step5.md`(순서 · 금지는 그대로)

## 의도

- 채우는 수용 조건: AC-8 · AC-9 · AC-10 · AC-11 — 권한 거부를 가르는 판정으로 두 쪽을 다시 돌려 첫 숫자를 얻는다

## 작업

- `kind: "measure"`, `tdd: false`. 검증 세션이 돌린다
- 순서
  1. `check` 출력을 남긴다
  2. 새 결과 파일로 `run --arm none --runs 10` → `run --arm rule --runs 10`. `--budget-total`은 「8 − 지금까지 쓴 돈」이다(step 5 합계 포함). 넘을 것 같으면 멈추고 지휘에 보고한다
  3. `tally` 출력을 남긴다
  4. 지난 22회(step 5)를 새 판정 규칙으로 다시 센 숫자를 따로 낸다(새 20회와 섞지 않는다)
  5. AC-8: 실제 `~/.claude/projects`에 작업 레포 경로 이름의 폴더 0 · `violation` 0
- summary: 실행한 명령 · 격리 확인 끝 줄 · 쪽마다 「N회 중 k회 (무효 m)」 · 합계 비용 · 지난 22회 다시 센 숫자 · AC-8

## Acceptance Criteria

- 격리 확인 `통과 N/N`
- 두 쪽 「N회 중 k회」와 무효 수가 나온다. 쪽마다 유효 회가 5회 밑이면 원인을 적어 지휘에 보고한다
- 합계 비용(step 5 포함) $8 이하

## 검증 절차

1. 출력을 PR 본문에 붙일 수 있게 남긴다. 홈 경로는 `~`로
2. 결과는 `phases/mis/index.json` step 7 `summary`에 적는다

## 금지사항

- 권한 우회 모드로 띄우지 않는다
- 정한 횟수 · 상한을 넘기지 않는다
- 결과 파일 · 세션 기록 · 작업 자리를 레포에 커밋하지 않는다
