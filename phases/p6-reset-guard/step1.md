# Step 1: deny-reset-hard

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md
- plugins/claude-harness/hooks/deny-patterns.yaml: 머리의 항목 필드 설명, `protected-force-push`(전역 옵션을 건너뛰는 앞부분), `reset-hard-remote`
- plugins/claude-harness/hooks/block-dangerous-bash.sh: 패턴을 읽어 거절 글을 내는 자리(읽기만 한다. 고치지 않는다)
- scripts/hook-scenes.py: `rsh-`로 시작하는 장면 열여덟과 `RESET_HARD_BLOCK` · `RESET_HARD_PASS`(읽기만 한다. 검증 세션의 것이다)

## 의도

- 강제 리셋을 글자로 막는다. 지금은 원격 기준 꼴 하나만 막아서, 참조 없는 꼴 · 다른 옵션이 낀 꼴 · 전역 옵션 뒤 꼴이 지나간다
- 채우는 수용 조건: AC-28. 불변 규칙 R-2(셸을 풀어 읽지 않는다. 지나가게 두는 예외를 두지 않는다)
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면 표는 검증 세션이 이미 넣었고 지금은 아홉 장면이 어긋난다

## 작업

판정 낱말

- 강제 리셋: 한 명령 조각(`|` · `;` · `&` 로 끊기지 않는 범위) 안에서 `git`, 그 뒤 전역 옵션 0개 이상, `reset`, 그 뒤 어디든 `--hard` 가 오는 것. `reset`과 `--hard` 사이에 옵션이나 참조가 와도 강제 리셋이다
- 전역 옵션: `protected-force-push`의 앞부분이 건너뛰는 것과 같다. 그 앞부분을 그대로 쓴다
- 지나가는 것: `--hard`가 없는 `git reset`, `git restore`, `git`이 아닌 명령의 `--hard`, 다른 조각에 있는 `--hard`

1. `plugins/claude-harness/hooks/deny-patterns.yaml`의 `reset-hard-remote` 항목을 `reset-hard` 항목 하나로 바꾼다. 원격 기준 꼴은 새 패턴에 들어간다.
   - `pattern`: `protected-force-push`와 같은 앞부분 뒤에 `reset`, 그 뒤 같은 조각 안의 `--hard`. 번지지 않게 `[^|;&]*`를 쓴다. `--hard` 뒤는 끝이거나, 영문 · 숫자 · `_` · `-`가 아닌 글자다(`--hardly` · `--hard-x`는 잡지 않고, 바로 뒤가 `;` · `&` · `)` · 따옴표 · 백틱인 꼴은 잡는다)
   - `ignore_quoted` · `exclude`는 쓰지 않는다
   - `title`: `git reset --hard`
   - `reason`(한 줄): `강제 리셋은 커밋하지 않은 변경과 커밋을 버린다. 같은 작업 폴더의 다른 세션 것도 버려진다. 임시 사본이면 사본을 새로 만든다. 이 글자를 파일에 적는 것이면 편집 도구로 쓴다. 꼭 필요하면 사용자가 직접 돌린다.`
   - 항목 위에 주석 두세 줄: 무엇을 잡고 무엇을 못 잡는지(`protected-force-push` 주석의 「놓치는 꼴」이 같다고 가리킨다), 따옴표 안 글자도 막는다는 것, `reset` 뒤에서 역슬래시로 줄을 바꾸고 `--hard`를 쓰면 놓친다는 것(줄마다 견주기 때문이다)
2. 옛 id `reset-hard-remote`를 가리키는 곳을 레포 전체에서 찾아 고친다: `grep -rn 'reset-hard-remote' . --exclude-dir=.git`. `docs/plans/` 아래와 `scripts/hook-scenes.py`는 고치지 않는다. 찾은 곳과 고친 곳을 보고에 적는다
3. `plugins/claude-harness/templates/.claude/settings.json`의 권한 줄은 고치지 않는다
4. `block-dangerous-bash.sh`는 고치지 않는다. 고쳐야 하면 멈추고 검증 세션에 알린다(다른 트랙이 같이 고치는 파일이다)

주의: 이 step의 명령에 강제 리셋 글자를 셸로 적으면 지금 깔린 훅이 막는다. 파일은 편집 도구로 고친다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `python3 scripts/hook-scenes.py` 가 「어긋남 0」으로 끝난다(2분쯤 걸린다. 한 번만 돌린다)
- `grep -c 'id: reset-hard' plugins/claude-harness/hooks/deny-patterns.yaml` 이 1이다
- `git diff --name-only HEAD~1` 에 `block-dangerous-bash.sh` · `scripts/hook-scenes.py` 가 없다

## 검증 절차

1. 위 명령을 돌려 결과를 보고에 적는다
2. 커밋 하나로 담는다. push는 하지 않는다

## 금지사항

- 따옴표 안을 비우거나 예외를 두지 않는다. 이유: 예외가 넓게 걸리면 막던 것이 조용히 열린다(R-2)
- 장면의 기대값을 고치지 않는다. 장면이 틀렸다고 보면 고치지 말고 알린다
