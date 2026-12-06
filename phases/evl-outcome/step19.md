# Step 19: env-probe-tmpdir (step 18 뒤 · step 3 전에 돈다)

## 읽어야 할 파일

- docs/outcome-eval-2026-11-26/RUNS.md 「환경 확인 결과」 2회차
- evals/probe-env/scaffold.sh (고칠 파일)

## 의도

- 채우는 수용 조건: AC-9(재료). 2회차에서 `/usr/bin/git`(xcrun 쉼)이 xcrun 캐시를 바깥 임시 폴더에 쓰지 못해 종료 72였다. 임시 HOME 안의 폴더를 TMPDIR로 주면 쉼이 동작하는지 다음 실행에서 본다(추정)
- tdd: false 이유: eval 재료다

## 작업

- `scaffold.sh`: `mkdir -p "$HOME/tmp"`를 두고, 시작 파일 세 개에 쓰는 줄 묶음에 `export TMPDIR="$HOME/tmp"`를 더한다. 다른 줄 · `$HOME/bin/git` 링크는 그대로 둔다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 검증 세션이 돈 안 드는 형식 확인으로 `probe-env`가 `OK`인지 본다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- `plugins/claude-harness/**` · 발동 점검 case를 고치지 않는다
- 개인 경로 · eval 임시 폴더 경로를 레포 파일에 쓰지 않는다
- 구현 세션은 eval을 돌리지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
