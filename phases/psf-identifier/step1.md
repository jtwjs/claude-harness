# Step 1: gh-write-shapes

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-10
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-5 · R-9 · 「코드 지도」의 `identifier_check.py` · 「요청 하나 따라가기」 · 「상세 설계」의 「이름 검사」
- docs/plans/plugin-tmp-small-fix-2026-12-25/ADR.md: 이름 검사가 보는 쓰기 명령
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-10 — 공개되는 글을 쓰는 `gh` 명령을 모두 이름 검사에 넣고, 읽기는 막지 않는다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/lib/identifier_check.py` 하나다
- 옵션을 읽는 함수 하나를 더한다. 입력은 가린 낱말 목록과 따옴표를 푼 낱말 목록이다. 출력은 셋이다: 공개 글을 쓰는가 · 읽을 본문 파일 목록(`--input`인지 구분) · 명령 글자에서 지울 글자 목록. 이름은 구현 세션이 정한다
- 첫 두 낱말(`gh` · `api`)과 다른 명령의 첫 세 낱말은 가린 낱말로 본다. 옵션과 주소는 따옴표를 푼 낱말로 읽는다
- 지금 보는 `pr` · `issue` × `create` · `edit` · `comment`의 동작은 바꾸지 않는다. 이 여섯은 글 옵션이 없어도 쓰기다
- 다른 `gh` 명령은 ARCHITECTURE 「이름 검사」의 표를 파일 위 상수 하나로 옮긴다
- `is_outgoing`과 `scan_segments`는 같은 판정을 쓴다. 두 곳이 다르게 판정하지 않게 한다
- `check_gh_text`: 지금의 `VALUE_OPT`는 `gh api` 조각의 `-F` 값에 걸지 않는다. `gh api` 조각의 주소와 본문 파일 경로만 지운다. 읽기 조각의 주소도 지운다. 한 조각 안에서 지울 낱말마다 한 번만 지운다. 줄 번호와 길이는 그대로 둔다(같은 길이 공백)
- 본문 파일 경로에 `$`나 백틱이 있으면 지금처럼 `BODY_VAR_PLACE`로 알린다. 못 읽은 파일도 지금처럼 막는다
- `--input` 파일은 `check_body_file`처럼 줄마다 견주고, JSON으로 읽히면 `json.dumps(값, ensure_ascii=False)`로 푼 글도 견준다. 같은 자리가 두 번 알려지지 않게 한다
- `raw_exits` · `GH_OBJECTS` · `GH_ACTIONS`가 안전망에서 보는 낱말은 늘리지 않는다
- 머리 주석: 보는 명령과 ADR-123을 적는다. 못 보는 길은 「다섯」이라는 수만 적는다. 이미 적힌 남는 구멍 글은 그대로 둔다
- 고정할 규칙(docs/hook-authoring.md 기준 4): 「판정에 쓰는 상수는 파일 위에 모은다」
- 멈춤 조건: 옵션을 읽는 함수에 명령마다 다른 분기가 계속 늘면 멈추고 검증 세션에 알린다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`는 비어 있다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 가짜 낱말 `zzsecretword`를 넣은 쓰기 꼴은 종료 2, 주소에만 든 읽기 꼴과 깨끗한 쓰기는 종료 0이고 출력이 없다(검증 세션이 돌린다)
- `python3 scripts/hook-scenes.py`의 지금 장면이 모두 그대로 통과한다(검증 세션이 돌린다)
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`를 돌려도 된다. 그 밖의 확인은 검증 세션이 장면과 직접 돌린 출력으로 한다.
2. ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/psf-identifier/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- `scripts/hook-scenes.py`는 고치지 않는다. 검증 세션이 고친다. 새 테스트 파일도 만들지 않는다(CLAUDE.md 「검증」).
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이름 검사가 못 보는 길을 주석 · 커밋 · 메시지에 풀어 적지 않는다. 레포에는 개수만 적는다.
- 버전 파일을 고치지 않는다.
