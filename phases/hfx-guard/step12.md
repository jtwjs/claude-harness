# Step 12: review-fix-2

## 의도

- 새 맥락 코드 리뷰 2회차의 🟡 하나를 고친다. 장면은 검증 세션이 먼저 더해 두었다

## 작업

- `plugins/claude-harness/hooks/auto-format.sh`: prettier를 찾은 앱 폴더가 레포 맨 위와 다르면, 포맷하기 전에 레포 맨 위에서 `"$prettier" --file-info "$abs"`를 한 번 부른다. 출력에 `"ignored": true`가 있으면 포맷하지 않고 결과 `excluded`로 끝낸다. 그 호출이 실패하거나 출력을 못 읽으면 지금처럼 앱 폴더에서 포맷한다
- 앱 폴더가 레포 맨 위와 같으면 호출을 더하지 않는다
- 머리 주석의 「도구 찾기」 줄에 무시 파일을 두 곳(앱 폴더 · 레포 맨 위)에서 읽는다고 적는다
- macOS `/bin/bash` 3.2에서 돈다. `$(...)` 안에서 `case`를 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 · `python3 scripts/hook-scenes.py` 종료 0 (검증 세션이 판정한다)
- `tdd: false`(하네스 레포 ADR-072)

## 금지사항

- step 1 ~ 9의 금지사항과 같다. `scripts/hook-scenes.py`는 고치지 않는다
