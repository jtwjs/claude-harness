# Step 1: prod-db-broken-config

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step이면 통째로) · SECURITY.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · 「상황별 동작」
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-5 · 「깨진 설정」
- plugins/claude-harness/hooks/lib/prod_db.py
- plugins/claude-harness/hooks/lib/bash_danger.py(`has_prod_guard` · `check_prod`)
- plugins/claude-harness/hooks/block-dangerous-bash.sh(「본체가 죽음」 갈래)
- plugins/claude-harness/hooks/prod-db-check.sh

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — 막기를 켠 레포의 설정이 깨지면 조용히 꺼지지 않게 한다

## 작업

- `prod_db.py`의 `load_cfg(root)`가 깨진 설정을 가린다. 파일을 못 바꿔 읽는 바이트가 있어도 읽는다(`errors="replace"`). 열지 못하면(`OSError`) 지금처럼 `None`이다
- 아래면 새 예외 `BrokenConfig`를 낸다
  - JSON으로 못 읽었고 글자 `prodDb`가 있다
  - JSON으로 읽었는데 맨 바깥이 객체가 아니거나, `guard`에 값이 있는데 객체가 아니고, 글자 `prodDb`가 있다
  - `guard.prodDb`에 값이 있는데 객체가 아니다
- `guard`에 `prodDb`가 없거나 그 값이 비었으면(`null` · 빈 객체 · 빈 목록 · 빈 글자) `None`이다. 다른 칸의 글에 `prodDb`가 있어도 같다
- `bash_danger.py`의 `has_prod_guard`는 `guard`가 객체가 아니면 참을 낸다. 지금은 `guard`가 목록이면 거짓이라 판정기를 부르지 않는다
- `check` CLI는 `BrokenConfig`면 표준 출력에 `제목|사유` 한 줄을 내고 종료 3이다. 다른 오류의 종료 코드는 지금과 같다
  - 제목: `[prod-db-config] 운영 DB 막기의 설정을 못 읽음`
  - 사유: `.claude/harness.json 이 깨져 운영 DB 를 가리키는 명령인지 가를 수 없다. 이 레포의 셸 명령을 모두 막는다. 편집 도구로 그 파일을 고치면 바로 풀린다. 읽기 · 편집 도구는 그대로 쓴다`
- `status` CLI는 `BrokenConfig`면 `설정 파일을 못 읽음 — 이 레포의 셸 명령을 모두 막는다. 편집 도구로 .claude/harness.json 을 고친다` 한 줄과 종료 0이다
- `check_prod`와 셸 훅의 「본체가 죽음」 갈래는 종료 3이고 출력이 있으면 그 `제목|사유`로 막는다(`🚫 차단됨: <제목>` · `   사유: <사유>`). 훅 기록의 상세는 둘 다 `prodDb-config`다. 그 밖의 0이 아닌 종료는 지금 글과 상세(`prodDb-error`) 그대로다
- `prod-db-check.sh`는 이 줄이 나왔을 때 뒤에 「harness.json 의 from 항목을 고친다」를 붙이지 않는다. 다른 줄에는 지금처럼 붙인다. 깨진 설정에서도 `systemMessage`가 나온다
- 머리 주석: `prod_db.py`의 CLI 설명에 종료 3을, 틀리는 방향에 「켠 레포의 깨진 설정은 막는다. 안 켠 레포는 막지 않는다」를 적는다
- 주석은 코드에 안 보이는 것만 쓴다. 고친 이력은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 모음 `scripts/hook-scenes.py`의 id가 `pf1-`로 시작하는 장면이 모두 통과한다. 이미 있던 장면도 통과한다
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다)). 장면은 검증 세션이 넘기기 전에 커밋한다

## 검증 절차

1. 검증 세션이 위 명령과 장면을 돌린다. 구현 세션은 장면 모음을 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다
2. 아키텍처의 불변 규칙과 견준다
3. 결과는 검증 세션이 `phases/pff-guard/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 테스트 파일 수정 금지. 장면이 틀렸다고 보면 고치지 않고 까닭을 보내고 멈춘다
- 쌓기만 하는 기록(`docs/plans/` · `phases/`의 지난 것 · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/CLAUDE.md.tmpl` · `templates/.claude/rules/**`)은 고치지 않는다
- 이 레포는 공개돼 있다. 커밋과 주석에 사람 이름 · 실제 홈 경로 · 막는 훅이 못 보는 꼴의 내용을 쓰지 않는다
