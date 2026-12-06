# Step 1: track-merge-deny

## 읽어야 할 파일

- docs/mrg-2026-12-06/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- docs/mrg-2026-12-06/ADR.md ADR-042 「결정」
- plugins/claude-harness/hooks/lib/pr_merge_ok.py (전체)
- plugins/claude-harness/hooks/block-dangerous-bash.sh 머지 자리(`# PR 머지 —` 주석부터 `fi`까지)
- plugins/claude-harness/hooks/lib/conductor.py (읽기만)
- hooks/test.sh 「PR 머지」 케이스와 「트랙 쪽 머지(ADR-042)」 케이스 (읽기만)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-7 · AC-8 · AC-9 — 트랙 쪽 머지는 확인 창 대신 거절하고, 꼴만 틀리면 다시 부를 명령을 준다

## 작업

1. `lib/pr_merge_ok.py`
   - 종료 0 = 통과(출력 없음). 종료 1 = 통과 못 함. 표준 출력: 첫 줄 `fix` 또는 `report`, 둘째 줄 이유 한 줄, `fix`면 셋째 줄 다시 부를 명령
   - PR 번호 뽑기와 꼴 판정을 가른다. 번호를 못 뽑는 꼴(지금 `target()`이 None을 내는 경우: 연결자 · 줄바꿈 · 치환 · 재지정 · 앞에 환경 변수 · 번호 없음 · 모르는 옵션 · 두 번째 지정)이면 gh를 부르지 않고 `fix` + 셋째 줄 꼴 틀 `gh pr merge <PR 번호> -R <owner>/<repo> --squash --match-head-commit <PR 머리 커밋 40자>`
   - 단, `--auto`는 번호를 뽑을 수 있는 꼴 틀림으로 다룬다(아래 꼴 틀림 목록). 지금처럼 모르는 옵션으로 두지 않는다
   - 번호를 뽑으면 꼴이 틀려도 PR을 읽고 조건 세 개를 본다. PR 보기 필드는 정확히 `headRefOid,body,changedFiles,statusCheckRollup,url` 순서다(테스트가 이 글자를 본다)
   - `report`(이유는 지금 문구 그대로 둘째 줄): PR을 못 읽음 · 시간 초과 · gh를 못 부름 · 응답을 못 읽음 · 파일 목록을 다 못 받음 · 규칙 파일 · Risk 줄 · Risk 31 이상 · CI · head 옵션이 있고 형식이 맞는데 PR 머리 커밋과 다름(ADR-042 D4)
   - 꼴 틀림(조건을 다 채웠을 때만 `fix`): head 옵션 없음 · head 값이 7~40자 소문자 16진수가 아님 · `--squash`/`-s` 없음 · `--merge`/`-m` 또는 `--rebase`/`-r` 있음 · `--auto` 있음. 셋째 줄 `gh pr merge {번호} -R {owner}/{repo} --squash --match-head-commit {headRefOid}`. `owner/repo`는 PR 응답 `url`(`https://github.com/{owner}/{repo}/pull/{n}`)에서 뽑는다. 다른 옵션은 넣지 않는다
   - 꼴이 맞고 조건을 다 채우면 종료 0(지금과 같다)
   - 셋째 줄 · 이유에서 제어 문자를 넣지 않는다. 셋째 줄은 PR 응답 값으로만 만든다
2. `block-dangerous-bash.sh` 머지 자리
   - 판정기 종료 1이면 출력 첫 줄(kind) · 둘째 줄(why) · 셋째 줄(fixcmd)을 나눈다
   - 트랙 쪽 = 지휘 설정에 `seat`가 있고 `$PWD`가 지휘 자리가 아님. `lib/conductor.py`에는 「설정이 있나」를 묻는 명령이 없다. `conductor.py`는 고치지 않는다(소유 경로 밖). `python3 -c`로 `conductor.seat()`와 `conductor.is_seat()`를 import해 묻는다(같은 lib 폴더를 `sys.path`에 넣는다)
   - 트랙 쪽 `fix`: 표준 오류 두 줄 `🚫 차단됨: 머지 명령 꼴이 다르다 — 조건은 채웠다` / `   이 명령을 혼자 한 번의 Bash 호출로 다시 부른다: <fixcmd>`. `HOOK_RESULT=blocked HOOK_DETAIL=pr-merge-fix; exit 2`
   - 트랙 쪽 `report`: 표준 오류 두 줄 `🚫 차단됨: 자동 머지 조건 미충족 — <why>` / `   머지하지 않고 판정 재료를 지휘에 보고한다 (ADR-042)`. `HOOK_RESULT=blocked HOOK_DETAIL=pr-merge-report; exit 2`
   - 그 밖: 지금 ask JSON 그대로. 이유 칸은 why(둘째 줄)다
   - 머지 자리 주석(지금 `# PR 머지 —` 세 줄)을 새 동작에 맞게 고친다. 파일 머리 ③ 줄도 같다
3. 판정기 맨 위 docstring을 새 출력 계약에 맞게 고친다

## Acceptance Criteria

- `verify.typecheck` · `verify.build` 없음
- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `트랙 꼴 틀: 번호 없는 머지는 gh 없이 꼴 틀로 거절`
  - 비정상 입력: `트랙 꼴 틀: 머지 명령 둘을 이으면 꼴 틀로 거절`
  - 실패 경로: `트랙 보고: PR 을 못 읽으면 지휘에 보고`
  - 상태 전이: `트랙 고칠 꼴: 거절 문구의 명령을 다시 부르면 통과` · `트랙 보고: 머리 커밋이 다르면 고친 명령 없이 보고`
  - 동시성: 해당 없음: 훅 한 번 호출 안의 판정이다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 쪽은 테스트를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다
2. ARCHITECTURE 「불변 규칙」 대조
3. 결과는 검증 세션이 `phases/mrg/index.json` step 1에 적는다

## 금지사항

- 테스트 파일(`hooks/test.sh` · `hooks/tests/**`) 수정 금지
- `lib/conductor.py` · 소유 경로 밖 파일 수정 금지
- 조건 세 개를 넓히거나 줄이지 않는다
- 셸 `$(...)` 안에서 `case`를 쓰지 않는다(macOS bash 3.2, `.claude/rules/non-obvious-patterns.md`)
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다
