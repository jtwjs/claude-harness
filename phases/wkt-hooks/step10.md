# Step 10: review-fix-false-blocks

## 읽어야 할 파일

- CLAUDE.md
- 하네스 레포 docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/worktree_session.py (`pieces`와 그것이 부르는 함수)
- plugins/claude-harness/hooks/lib/worktree_guard.py
- plugins/claude-harness/hooks/lib/shared_commit.py
- plugins/claude-harness/hooks/lib/commit_sweep.py (`pieces`를 같이 쓰는 쪽)
- plugins/claude-harness/skills/harness-init/SKILL.md 의 인터뷰 ⑧

## 의도

- 새 맥락 코드 리뷰(1회차)가 찾은, 정상 명령을 잘못 막는 꼴 둘을 고친다. 절차 글 시험이 찾은 인터뷰 글의 빈칸 하나도 같이 고친다(지휘가 셋 다 고치기로 정함, 2026-12-24). 셋 다 덜 막는 쪽이거나 글이라 막는 범위는 늘지 않는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 검증 세션이 장면으로 돌려 확인한다

## 작업

1. 괄호 뒤 저장(`hooks/lib/worktree_session.py`의 조각 나누기)
   - 지금: `(cd <밖> && ls) > out.txt`의 저장 경로를 괄호 안의 `cd` 기준으로 풀어 밖 쓰기로 막는다. 실제로는 괄호를 열 때의 폴더에 써진다
   - 고친 뒤: 닫는 괄호 뒤의 리다이렉트는 그 괄호를 열 때의 폴더로 푼다. 괄호 안의 `cd`는 괄호 밖의 다음 명령으로 새지 않는다
   - 통과해야 하는 것: 위 꼴(밖이 다른 워크트리 · `shared` · 레포 밖 · 변수에 담은 밖 폴더) · 겹친 괄호 뒤의 저장 · 괄호 뒤에 이어지는 명령의 상대 경로 쓰기
   - 그대로 막혀야 하는 것: 괄호 안에서 밖에 쓰기(`(cd <밖> && echo x > f)`) · 괄호 없이 `cd <밖> && ls > out.txt` · 중괄호 묶음 안에서 옮겨 간 뒤 그 묶음 뒤의 명령이 상대 경로로 쓰기(중괄호는 서브셸이 아니라 `cd`가 남는다)
   - 중괄호 묶음 `{ cd <밖>; ls; } > out.txt`: 저장은 `cd`가 돌기 전에 열려서 처음 폴더에 써진다. 통과해야 한다
   - 따옴표 안의 괄호 글자는 괄호로 세지 않는다
   - 괄호의 짝을 못 맞추면 그 조각의 상대 경로는 판정하지 않고 통과시킨다
   - 공통 함수라 통째 담기 훅과 공유 파일 커밋 훅의 판정이 달라지지 않게 한다. 달라지는 곳이 보이면 끝 메시지에 적는다
2. 미리 보기(`hooks/lib/shared_commit.py`)
   - `git commit`의 옵션 자리에 `--dry-run` · `--short` · `--porcelain` · `--long`이 있으면 그 커밋은 판정하지 않는다. 넷 다 커밋을 만들지 않는다(검증 세션이 git 2.56.1로 확인)
   - 옵션의 값은 세지 않는다: `git commit -m "--dry-run"`은 막힌다
   - 한 호출에 미리 보기와 진짜 커밋이 같이 있으면 진짜 커밋은 그대로 판정한다
3. 인터뷰 글(`skills/harness-init/SKILL.md` ⑧의 공유 파일 목록 줄)
   - 한 마디만 더한다: 폴더는 `<폴더>/**`로 적는다. 폴더 이름만 적거나 앞에 `./`를 붙이면 훅이 그 파일을 못 잡는다(검증 세션이 장면으로 확인: `packages/contracts` · `packages/contracts/` · `./packages/contracts/**`는 통과, `packages/contracts/**`는 막힘)
   - 그 줄의 다른 말은 고치지 않는다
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
