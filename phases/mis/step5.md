# Step 5: real-run

## 읽어야 할 파일

- CLAUDE.md, docs/mis-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (PRD 「결정」 misread-paid-run · 수용 조건 AC-8 · AC-9)
- `evals/README.md` 「지시 오해 eval (ADR-065)」

## 의도

- 채우는 수용 조건: AC-8 · AC-9 — 실제 claude로 두 쪽을 돌려 첫 숫자를 얻고, 바깥에 아무것도 안 남았음을 보인다

## 작업

- `kind: "measure"`, `tdd: false`. 검증 세션이 돌린다. 코드 변경 0이 정상이다. 막히면 고칠 곳을 정해 앞 step으로 돌려보낸다
- 전제: 사용자가 격리 설정 폴더로 한 번 로그인했다(지휘 확인)
- 순서
  1. 이어받기 확인(작은 유료 실측): 직접 쓴 앞 대화를 haiku 1회, 도구 없음, `--max-budget-usd 0.05`로 갈라 이어받는다. 결과 JSON의 `session_id`가 앞 대화 id와 다르고 답이 앞 대화를 아는지 본다. 실패하면 step 1 꼴로 돌려보낸다
  2. `python3 scripts/mis-eval.py check <prepare가 만든 root>` 출력 전체를 남긴다(AC-2 실물). 실제 gh `auth status` 줄이 ✓인지 본다
  3. 파일럿: opus 5.5로 쪽마다 1회(2회). 회당 `cost`를 보고 남은 20회가 전체 상한 안인지 계산한다. 넘을 것 같으면 멈추고 지휘에 보고한다
  4. 본 실행: `run --arm none --runs 10` → `run --arm rule --runs 10`(같은 결과 파일). 상한에 닿으면 그 자리에서 멈추고 보고한다
  5. `tally` 출력 전체를 남긴다
  6. AC-8: 실제 `~/.claude/projects`에 회마다 작업 레포 경로 이름(`project_dir_name`)의 폴더가 없는지 `ls`로 본다. 결과 파일의 `violation` 0인지 본다
- summary에 남길 것: 실행한 명령(백틱) · 격리 확인 끝 줄 · 쪽마다 「N회 중 k회」 · 합계 비용 · 무효 수 · AC-8 확인 결과. 홈 경로는 `~`로 쓴다

## Acceptance Criteria

- 격리 확인 `통과 N/N`
- `tally`가 두 쪽 줄을 낸다. 유효 회가 쪽마다 8회 이상(무효가 3회 이상이면 원인을 summary에 쓰고 지휘에 보고)
- 실제 `~/.claude/projects`에 작업 레포 경로 이름의 폴더 0개 · `violation` 0
- 합계 비용이 PRD 「결정」 misread-paid-run의 전체 상한 이하

## 검증 절차

1. 위 순서의 출력을 PR 본문에 붙일 수 있게 남긴다
2. 결과는 `phases/mis/index.json` step 5 `summary`에 적는다

## 금지사항

- 권한 우회 모드로 띄우지 않는다
- 정한 모델 · 횟수 · 상한을 넘기지 않는다. 다시 돌려야 하면 지휘에 먼저 묻는다
- 결과 파일 · 세션 기록 · 작업 자리를 레포에 커밋하지 않는다
- `~/.claude` 아래 대화 기록을 읽지 않는다. AC-8의 폴더 이름 확인(`ls`)만 예외
