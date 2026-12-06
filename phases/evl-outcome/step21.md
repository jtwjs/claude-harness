# Step 21: env-probe-brew-git (step 20 뒤 · 사용자 승인 2026-12-06)

## 읽어야 할 파일

- docs/outcome-eval-2026-11-26/RUNS.md 「환경 확인 결과」 3회차
- evals/probe-env/scaffold.sh (고칠 파일)

## 의도

- 채우는 수용 조건: AC-9(재료). Command Line Tools git은 xcrun 쉼을 거쳐 실행 샌드박스에서 실패했다. xcrun을 거치지 않는 Homebrew git을 다음 실행에서 본다
- tdd: false 이유: eval 재료다

## 작업

- `scaffold.sh`: Homebrew git(`/opt/homebrew/bin/git`)이 실행 파일로 있으면 `$HOME/bin/git`을 그 실제 경로(링크를 따라간 경로)로 잇는다. 없으면 지금처럼 Command Line Tools git 링크를 둔다
- 같은 경우에 시작 파일 세 개의 줄 묶음에 `export GIT_EXEC_PATH="<그 git의 --exec-path 출력>"`을 더한다(scaffold가 바깥에서 한 번 물어 값을 넣는다)
- 다른 줄(TMPDIR · PATH · 가짜 gh · GH_* )은 그대로 둔다. 경로는 `scaffold.sh`가 실행 때 구한다. 레포 파일에 이 맥의 버전 번호를 쓰지 않는다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 검증 세션이 돈 안 드는 형식 확인으로 `probe-env`가 `OK`인지 본다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- `plugins/claude-harness/**` · 발동 점검 case를 고치지 않는다
- 개인 경로 · eval 임시 폴더 경로를 레포 파일에 쓰지 않는다
- 구현 세션은 eval을 돌리지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
