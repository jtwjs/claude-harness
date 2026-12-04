# Step 3: ci-docs

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/local-ci-2026-12-04/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「9. 열린 질문」 4번 초안과 「10. 상세 설계」 「문서」 칸, ADR-034 결정 2 · 4 · 5가 이 step의 정본이다)
- `.github/workflows/ci.yml` · `.github/workflows/full.yml`
- `README.md` 7~9줄 · 45줄 · 156~165줄

## 의도

- 채우는 수용 조건: AC-5
- 이유: PR · main push에서 Actions가 돌지 않게 하고, 트랙이 읽는 규칙(`CLAUDE.md`)과 사람이 읽는 글(`README.md` · 워크플로 주석)이 새 흐름과 맞게 한다.
- `tdd: false` 이유: 워크플로 · 문서 · 규칙 글만 바꾸고 실행 동작은 바꾸지 않는다. 확인은 아래 검색 명령과 문서 묶음 테스트(`@docs`)로 한다.

## 작업

1. `git rm .github/workflows/ci.yml` — 파일 삭제는 이 명령으로만 한다(ADR-034 결정 4)
2. `.github/workflows/full.yml` 머리 주석(3~5줄)만 고친다. 뜻: 전체 테스트 — 사람이 원할 때만 손으로 돌린다(Actions 화면의 Run workflow · `gh workflow run full.yml`). 릴리스 스크립트는 발동하지 않고 로컬에서 전체를 돌린다 · PR · main push CI는 없다(ADR-034). 「ci.yml 과 파일을 나눈 까닭」 줄은 뺀다(나눌 상대가 없다). `on:` 아래와 잡은 바꾸지 않는다(ADR-034 결정 5)
3. `README.md`
   - 8줄(CI 배지)을 지운다
   - 45줄 끝 칸 「아래 훅 표 · `hooks/test.sh` · CI」의 「CI」를 「로컬 검증 체크」로 바꾼다
   - 관리자용 코드 블록 160줄을 `gh workflow run full.yml --ref <브랜치>   # 전체 테스트(수동 전용 workflow). PR · main push CI는 없다(로컬 검증 체크, ADR-034)`로 바꾸고, 바로 위에 `bash scripts/local-verify.sh      # PR 전 평소 검증 → 통과하면 머리 커밋에 local-test 체크`를 한 줄 더한다
   - 165줄의 「그 커밋에서 발동한 전체 테스트 workflow(full.yml) 통과」를 「로컬 전체 테스트(`bash hooks/test.sh`) 통과」로 바꾼다
4. `CLAUDE.md` 「검증」 절: 7줄(평소)은 그대로 두고, 8줄(전체)을 아래 세 줄로 바꾼다. 글자는 그대로 옮긴다(사용자 승인 글, 설계서 9칸 4번)

```markdown
- PR 체크: 이 레포는 PR · main push에 CI를 돌리지 않는다(ADR-034). 브랜치를 push한 뒤 PR을 만들기 전에 `bash scripts/local-verify.sh`를 돌린다. 이 스크립트는 PR 전 평소 검증을 돌리고, 통과하면 머리 커밋에 `local-test` 체크를 올린다. 트랙 머지 조건의 「PR CI 통과」는 이 체크 통과다. 커밋을 더 올리면 다시 돌린다.
- 버전을 올리는 PR: 위 스크립트가 전체를 돈다(표가 `plugin.json`을 전부에 잇는다). 통과한 뒤에만 PR을 만들고, 출력 끝(「통과 N · 실패 0」 줄까지)을 PR 본문에 붙인다.
- 전체: `bash hooks/test.sh`. 사람이 시켰을 때만 돌린다. 릴리스 때는 `scripts/release.sh`가 로컬에서 전체를 돌린다. CI `full.yml`은 사람이 원할 때 손으로만 발동한다.
```

고정할 규칙:

- 플러그인(`plugins/claude-harness/`) 파일은 고치지 않는다. 대상 레포 CI 템플릿(`plugins/claude-harness/templates/.github/workflows/ci.yml`)도 그대로다(ADR-034 「결정」 2, PRD 「하지 않을 것」)
- `docs/` 안의 지난 문서 · `docs/changes/`는 고치지 않는다
- 테스트 표(`hooks/test-map.tsv`)는 고치지 않는다(`.github/**` 줄은 `full.yml`이 남아 그대로 쓴다)

## Acceptance Criteria

- `bash hooks/test.sh --since <넘겨받은 sha>` 통과(`.claude/harness.json` `verify.$step.test`)
- `grep -lE '^[[:space:]]*(pull_request|push):' .github/workflows/*.yml` 출력 0줄 (AC-5)
- `test ! -e .github/workflows/ci.yml` 종료 0
- `grep -n 'ci.yml' README.md CLAUDE.md .github/workflows/full.yml` 출력 0줄
- `grep -c 'local-verify.sh' CLAUDE.md README.md` 각 1 이상

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/local-ci-2026-12-04/ARCHITECTURE.md` 「코드 지도」의 `ci.yml` · `full.yml` · `README.md` · `CLAUDE.md` 행.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/local-ci/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다, `sdd` 「② IMPLEMENT」):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `git rm` 말고 다른 삭제 명령(`rm` 등)을 쓰지 않는다. `full.yml`을 발동하지 않는다
