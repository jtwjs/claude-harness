# Step 11: review-fix-1

## 의도

- 새 맥락 코드 리뷰 1회차의 🟡 넷과 🟢 둘을 고친다. 장면은 검증 세션이 먼저 더해 두었다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`의 줄 빼기 조회: 서브모듈로 들어가지 않게 고정한다(`submodule.recurse` 설정이 켜져 있어도). 지금 폴더가 하위 폴더여도 그 커밋의 트리 전체에서 찾는다
- `plugins/claude-harness/hooks/auto-format.sh`: prettier를 찾은 `node_modules`가 있는 폴더에서 부른다. 파일 인자는 절대 경로로 넘긴다. 훅 입력의 파일 경로가 상대 경로여도 된다
- `plugins/claude-harness/hooks/lib/commit_sweep.py`: 값을 다음 낱말로 받는 긴 옵션(`--message` · `--file` · `--author` · `--date` · `--template` · `--reuse-message` · `--reedit-message` · `--fixup` · `--squash` · `--trailer` · `--cleanup` · `--pathspec-from-file`)의 다음 낱말은 옵션으로 읽지 않는다. `=`로 붙은 꼴은 지금처럼 한 낱말이다. 머리 주석의 남는 구멍에 「주석이 뒤에 붙은 줄 · 줄 이음으로 갈린 줄」을 적는다
- `identifier_check.py`에서 닿지 않게 된 `SPLIT_HINT`와 `in_commit` 갈래를 지운다. 다른 코드는 지우지 않는다
- 판정을 더 넓히거나 좁히지 않는다. 명령 글을 새로 풀어 읽는 코드를 더하지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 · `python3 scripts/hook-scenes.py` 종료 0 (검증 세션이 판정한다)
- `tdd: false`(하네스 레포 ADR-072)

## 금지사항

- step 1 ~ 9의 금지사항과 같다. `scripts/hook-scenes.py`는 고치지 않는다
