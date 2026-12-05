# Step 4: real-env

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/lvc-2026-12-06/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`
- `plugins/claude-harness/scripts/local_verify.py` · `scripts/local-verify.sh`

## 의도

- 채우는 수용 조건: AC-10(이 트랙 브랜치 머리에 진짜 `local-test`가 붙는다). 수용 조건 테스트가 다 통과해도 설치본 꼴 · 진짜 GitHub에서 깨지는 것을 리뷰 전에 찾는다(하네스 레포 ADR-037(리뷰 앞에 실제 환경 step))
- 검증 세션이 돈다(`kind: "measure"`, 구현 세션에 넘기지 않는다)

## 작업

1. 설치본 꼴 + 가짜 gh: 스크래치 폴더에 플러그인 `scripts/` 두 파일(`local_verify.py` · `base-branch.sh`)만 복사하고, dotfiles 꼴 임시 레포(단일 앱 · `lint` · `test` · `$step.test` · 워크플로 없음 · origin/main 뒤 커밋 1개)에서 그 복사본을 부른다. 가짜 gh 기록 · 종료 코드 · 화면 출력을 `summary`에 남긴다. 레포 안 경로에 의존하면 여기서 깨진다
2. 진짜 GitHub: 이 트랙 브랜치를 push하고(트리 깨끗), `time bash scripts/local-verify.sh`를 돌린다. 이어 `gh api repos/{owner}/{repo}/commits/<머리 sha>/statuses --jq '.[] | select(.context=="local-test") | [.state, .description] | @tsv'`로 상태를 본다. 걸린 시간 · 종료 코드 · 상태 줄을 `summary`에 남긴다
3. PR을 만든 뒤 `gh pr view --json statusCheckRollup`에 `local-test` `StatusContext` `SUCCESS`가 있는지는 ⑤ 마무리에서 한 번 더 본다

## Acceptance Criteria

- 1: 종료 0 · 가짜 gh에 `statuses/<임시 레포 머리>` 한 줄 · 설명에 임시 폴더 경로 없음
- 2: 종료 0 · 상태 줄 `success` 하나
- 실패를 찾으면 수정 step을 만든다

## 검증 절차

1. 검증 세션이 위 작업을 실제로 돈다.
2. 결과를 `phases/lvc/index.json` 해당 step `summary`에 명령(백틱)과 함께 적는다.

## 금지사항

- 진짜 gh 쓰기는 2의 이 트랙 브랜치 머리 상태 하나만 한다. 다른 레포 · 다른 커밋에 올리지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
