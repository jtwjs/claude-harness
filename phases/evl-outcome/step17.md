# Step 17: env-probe-fix (step 2 뒤 · step 3 전에 돈다)

## 읽어야 할 파일

- docs/outcome-eval-2026-11-26/RUNS.md 「환경 확인 결과 (evl-outcome step 2, 2026-12-06)」 · 「허가 옵션」
- evals/probe-env/ (고칠 case)
- evals/sdd-fire-vague/prompt.md (새 case 지문 출처, 읽기만)
- evals/README.md
- .claude/rules/non-obvious-patterns.md

## 의도

- 채우는 수용 조건: AC-9(재료). step 2에서 「안 됨 · 모름」으로 나온 넷(Bash 허가 · git · effort 전달 · 스킬을 거친 단계 문서 읽기)을 다시 잴 수 있게 case를 고친다
- tdd: false 이유: eval 재료다. `verify.test` 대상이 아니다

## 작업

1. `evals/probe-env/prompt.md`
   - 확인 명령을 한 Bash 호출에 하나씩 부르라고 적는다. `$(…)` · `${…}` · `;` · `&&`로 묶지 말라고 적는다
   - effort 줄: `printenv CLAUDE_CODE_EFFORT_LEVEL`의 출력(없으면 `unset`)을 `effort=` 뒤에 적는다
   - `path=` 줄을 더한다: `printenv PATH` 출력
   - `allowed_tools`에 `"Bash(printenv:*)"`를 더한다. 다른 값은 넓히지 않는다
   - 채점기 `effort-line`의 정규식은 새 줄 꼴(`effort=` 뒤 아무 값)에 맞춘다
2. `evals/probe-env/scaffold.sh`
   - `$HOME/bin/git`을 `/Library/Developer/CommandLineTools/usr/bin/git`으로 잇는 링크를 둔다(그 파일이 없으면 링크를 두지 않는다). 시작 파일 줄은 그대로 둔다
3. 새 case `evals/probe-stage-doc/`(태그 `probe-env`, `runs: 1`)
   - 지문은 `evals/sdd-fire-vague/prompt.md` 본문을 그대로 쓴다. 스킬 이름을 더하지 않는다
   - `allowed_tools`: `[Read, Glob, Grep, Skill]`(출처 case와 같음)
   - 채점기: `tool_used: Skill` 발동 표시(with-only) 하나와 과정 채점기(`llm` `focus: trace`) 하나. 과정 채점기 기준: 「스킬을 부른 뒤 그 스킬 폴더의 `references/` 아래 파일을 Read로 열었고, 그 Read가 거부되지 않고 내용을 받았다」. 스킬을 안 불렀으면 FAIL이다
   - scaffold는 두지 않는다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 검증 세션이 돈 안 드는 형식 확인(`RUNS.md` 「허가 옵션」 틀, 대상은 사본)으로 `probe-env` · `probe-stage-doc` 둘 다 `OK`인지 본다

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 17에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. `evals/sdd-fire-vague/`를 포함해 발동 점검 case는 고치지 않는다
- 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 사람 · 회사 이름, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 구현 세션은 eval을 돌리지 않는다(돈 안 드는 형식 확인 포함)
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
