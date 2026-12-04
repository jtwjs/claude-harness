# Step 2: release-local-full

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/local-ci-2026-12-04/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」의 `scripts/release.sh` 칸과 ADR-034 결정 6이 이 step의 정본이다)
- `scripts/release.sh` 전체 (이 step에서 고친다)
- `.claude/rules/non-obvious-patterns.md` (`$(...)` 안에서 `case`를 쓰지 않는다)
- `hooks/tests/release-local-full.sh` (이 step의 테스트, 검증 세션이 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4
- 이유: 릴리스가 `full.yml`(macOS 러너)을 발동하지 않고 로컬 전체 테스트를 돌린다. 테스트가 실패하면 계정 전환 · push 전에 멈춰야 깨진 버전이 설치되지 않는다.

## 작업

### `scripts/release.sh`를 고친다

- 「0. 사전 확인」 안의 `full.yml` 발동 · 새 실행 대기 블록(52~84줄: `full_runs` · `old_ids` · `dispatches` POST · 30초 반복 · `ci_st`/`ci_co`/`ci_url` 판정)을 지우고 아래로 바꾼다
  - 「로컬 main = 원격 main」 확인(54~57줄: `head_sha` · `gh_ci` · `remote_sha` 비교)은 그대로 두고, 새 블록은 그 뒤에 둔다
  - `--dry-run`(`DRY=1`)이면 `  (dry-run) 전체 테스트(bash hooks/test.sh)를 로컬에서 돌린다`만 찍는다. 테스트를 돌리지 않는다
  - 아니면 `bash hooks/test.sh`를 돌리고 출력을 임시 파일에 받는다. 종료 코드가 0이 아니면 출력 마지막 20줄을 오류 출력에 보이고 `die "전체 테스트 실패 — 먼저 고친다"`. 통과면 출력 마지막 줄(「통과 N · 실패 0」)을 요약 줄에 쓸 값으로 둔다. 임시 파일은 지운다
- 요약 줄(86줄)의 `CI full 통과 %s`(`$ci_url`)를 전체 테스트 결과(출력 마지막 줄, dry-run이면 「dry-run 안 돌림」)로 바꾼다
- 주석: 52~53줄 주석을 「전체 테스트는 main 머리에서 로컬로 돌린다(ADR-034). PR · main push CI 는 없다」 뜻으로 고친다. 맨 위 머리 주석의 단계 설명에 CI가 있으면 같이 고친다
- `gh_ci`의 실패 문구 「CI 를 못 읽었다」를 「원격 main 을 못 읽었다」로 고친다. 함수 이름은 그대로 둬도 된다
- 1단계(계정 전환) 이후는 바꾸지 않는다

고정할 규칙:

- 전체 테스트 실패는 계정 전환 · `git push` · 마켓플레이스 갱신보다 앞에서 멈춘다(ADR-034 결정 6)
- `.claude/rules/non-obvious-patterns.md`: `$(...)` 안에서 `case`를 쓰지 않는다. 테스트가 macOS `/bin/bash` 3.2로 돌린다
- 이 step은 `scripts/release.sh`만 고친다. 실제로 `scripts/release.sh`를 돌리지 않는다(릴리스 금지)

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(`.claude/harness.json` `verify.$step.test`). 이 step의 테스트 `hooks/tests/release-local-full.sh`가 포함된다
- `grep -n 'full.yml\|dispatches\|workflow_runs' scripts/release.sh` 출력 0줄
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: 해당 없음: 인자는 `--dry-run` 하나뿐이고 이번에 바꾸지 않는다
  - 비정상 입력: 해당 없음: 사전 확인(브랜치 · 트리 · 버전)은 이번에 바꾸지 않는다
  - 실패 경로: `release_full_test_fail_stops`
  - 상태 전이: 해당 없음: 통과 뒤 단계(계정 전환 · push · 갱신)는 바꾸지 않는다
  - 동시성: 해당 없음: 사람이 한 번에 하나를 돌린다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/local-ci-2026-12-04/ARCHITECTURE.md`의 「불변 규칙」, 짝 테스트 존재.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/local-ci/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다, `sdd` 「② IMPLEMENT」):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `scripts/release.sh`를 실제로 실행하지 않는다(`--dry-run` 포함). `full.yml`을 발동하지 않는다
