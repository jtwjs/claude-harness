# Step 11: review-fix-group-ends

## 읽어야 할 파일

- CLAUDE.md
- 하네스 레포 docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/worktree_session.py (`pieces`와 그것이 부르는 함수)
- plugins/claude-harness/hooks/lib/worktree_guard.py

## 의도

- 코드 리뷰 2회차가 찾은 잘못 막는 꼴 둘과, 구현 세션이 찾은 묶음 끝 저장을 고친다(지휘, 2026-12-24). 셋 다 덜 막는 쪽이다. 막는 범위는 늘지 않는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 검증 세션이 장면으로 돌려 확인한다

## 작업

1. 블록을 닫는 말 바로 뒤의 닫는 중괄호(리뷰 8c2f11e-1)
   - 지금: `{ cd <밖>; if true; then ls; fi } > out.txt` · `{ cd <밖>; for i in 1; do ls; done } > out.txt`의 저장을 묶음 안의 `cd` 기준으로 풀어 막는다. `fi; }`로 쓰면 통과한다
   - 고친 뒤: 닫는 중괄호 앞에 블록을 닫는 말(`fi` · `done` · `esac` · `}`)만 있어도 묶음의 끝으로 본다. 리뷰어는 `_braces`의 그 조건 한 줄을 바꿔 사본에서 확인했다
2. 파이프 앞 중괄호 묶음(리뷰 8c2f11e-2)
   - 지금: `{ cd <밖> && ls; } | tee out.txt`를 막는다. 파이프 앞 묶음은 서브셸에서 돌아 `cd`가 파이프 뒤로 새지 않는다
   - 고친 뒤: 묶음을 닫은 조각의 뒤 구분자가 `|` · `|&`이면, 다음 조각의 폴더를 그 묶음을 열 때의 폴더로 되돌린다
   - 그대로 막혀야 하는 것: `{ cd <밖>; ls; }; echo x > f` · `{ cd <밖>; ls; } && echo x > f`(묶음 뒤가 파이프가 아니면 옮겨 간 폴더가 남는다) · `{ cd <밖>; echo x > f; } | cat`(묶음 안에서 밖에 쓴다)
   - 몇 줄로 되지 않으면 고치지 않고 끝 메시지에 적는다. 그러면 위험과 다음 후보로 간다
3. 조건문 · 반복문 묶음 끝의 저장(지휘가 정한 좁은 안)
   - 명령 자리의 `fi` · `done` · `esac`에 붙은 상대 경로 저장은, 같은 호출의 앞쪽에 폴더를 옮기는 명령이 있었을 때만 「모름」으로 두고 판정하지 않는다(통과). 낱말의 짝은 세지 않는다
   - 절대 경로 저장과, 옮긴 적이 없는 저장은 지금처럼 판정한다
   - 통과해야 하는 것: `if cd <다른 워크트리>; then ls; fi > out.txt` · `for d in <밖>; do cd $d; ls; done > out.txt`
   - 그대로 막혀야 하는 것: `if cd <밖>; then ls; fi > <밖의 절대 경로>` · 옮긴 적 없이 `if true; then ls; fi > ../<다른 워크트리 폴더>/out.txt` · 묶음 안에서 밖에 직접 쓰기(`if cd <밖>; then echo x > f; fi`)
   - 몇 줄로 되지 않으면 고치지 않고 끝 메시지에 적는다
- 조각의 `base` · `words` · `redirects`를 쓰는 다른 훅(통째 담기 · 공유 파일 커밋)의 판정이 달라지지 않게 한다. 2번은 `base`를 바꾸니, 달라질 수 있는 꼴을 끝 메시지에 적는다
- 함수 몸 안의 `cd`가 부르는 자리로 새는 꼴은 고치지 않는다(알려진 한계)
- 셸 머리 주석이 달라진 동작을 말하면 맞춘다
- 막는 범위를 넓히지 않는다. 넓어지는 곳이 보이면 구현하지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
