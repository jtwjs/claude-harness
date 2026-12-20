# Step 2: testing-flow

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/templates/.claude/rules/testing.md: 새 규칙의 정본
- plugins/claude-harness/skills/sdd-plan/SKILL.md: `stepN.md` 설명과 틀
- plugins/claude-harness/skills/sdd/references/implement.md: 「② IMPLEMENT」
- plugins/claude-harness/agents/test-writer.md
- plugins/claude-harness/skills/harness-init/SKILL.md: 공통 규칙을 업그레이드하는 행
- docs/plans/rul-2026-12-20/PRD.md: AC-9

## 의도

- 채우는 수용 조건: AC-9의 스킬 · 에이전트 몫
- 규칙이 「완료 기준 하나에 테스트 하나, 위험한 곳만 경계」로 바뀌었다. 스킬과 에이전트가 아직 다섯 축을 다 훑고 「해당 없음」까지 적게 시킨다. 규칙만 고치면 테스트 수가 그대로다

## 작업

- `sdd-plan`
  - step 틀의 「엣지 5축」 칸을 「경계 테스트」 칸으로 바꾼다. `test-edge-when-costly`에 걸리는 step에만 두고, 안 걸리면 칸을 지운다. 칸에는 쓸 테스트 이름만 적는다. 「해당 없음」은 적지 않는다
  - 설명 줄도 같은 뜻으로 바꾼다. 무엇을 볼지는 `testing.md` §2, 언제 쓰는지는 id `test-edge-when-costly`로 가리키고 규칙 문장을 옮겨 적지 않는다
- `implement.md` 「② IMPLEMENT」
  - 1: 수용 조건마다 테스트 하나(`test-per-criterion`). 「경계 테스트」 칸이 있으면 그 이름의 테스트도 쓴다. 이름은 칸의 것을 그대로 쓴다. 「칸이 비었으면 먼저 채운다」는 뺀다
  - 2: 대조할 것은 둘이다. 수용 조건마다 테스트가 있는지, 칸의 이름이 테스트에 다 있는지
  - 2에 준비 코드 확인을 더한다. 아래 「옮길 글」의 뜻을 빠뜨리지 않는다. 테스트를 쓰는 쪽은 검증 세션, 구현 뒤 첫 실행도 검증 세션이다
- `test-writer`
  - 머리 글의 「남은 시간을 전부 경계에」를 새 규칙과 맞춘다
  - 절차 2의 「케이스 1개 이상」은 하나로 바꾼다. Then에 결과가 여럿이면 결과마다 단언하는 것은 그대로다
  - 절차 3과 「엣지 5축 (필수 훑기)」 절을 「경계는 `test-edge-when-costly`에 걸릴 때만」으로 바꾼다. 「해당 없음」 적기와 출력 형식의 「축별 훑기 결과」를 없앤다. 경계 테스트를 썼으면 왜 썼는지 한 줄을 케이스 목록에 적는다
  - 깐 프로젝트의 사본이 옛 판이라 `test-edge-when-costly`가 없을 때 무엇을 할지 한 줄을 둔다: 그래도 돈 · 권한 · 데이터를 잃는 코드와 이미 난 버그에만 쓰고, 그랬다고 보고에 적는다
  - red 확인에 준비 코드 확인을 더한다. 글은 `implement.md`의 것을 `${CLAUDE_PLUGIN_ROOT}` 경로로 가리킨다
  - 실패하는 테스트를 먼저 쓰는 것은 그대로다
- `harness-init`: 업그레이드가 `testing.md`의 5절이 없어진 것을 다룰 일이 있는지 본다. 파일마다 고르는 지금 절차로 되면 고치지 않고 끝 메시지에 근거를 적는다
- 버전을 올린다. `git show origin/main:plugins/claude-harness/.claude-plugin/plugin.json`의 다음 minor 번호다. 세 곳: `plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`

옮길 글(옛 `testing.md` 5절)

> RED 테스트는 컴파일부터 실패해 준비 코드(데이터 · 헬퍼 · 픽스처 · 시간 한도)가 한 번도 돌지 않는다. GREEN 첫 실행에서 준비 코드의 결함이 구현 결함처럼 터진다.
>
> - RED 끝에 준비 코드만 따로 한 번 실행한다(구현을 부르지 않는 빈 테스트 하나로)
> - 통합 테스트의 INSERT · DELETE는 스키마 제약(NOT NULL · UNIQUE · 생성 컬럼)과 대조한다
> - 프로세스 기동 · 컨테이너의 시간 한도는 실제 기동 시간보다 넉넉히 둔다
> - 헬퍼 · 픽스처 이름이 서로 가리거나 겹치지 않게 한다
> - GREEN 첫 실패가 준비 단계에서 났으면 테스트 결함을 먼저 의심한다. 준비만 고치고 단언은 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rnE '엣지 5 ?축|다섯 축|축별' plugins/claude-harness` 0건(`pr-write`의 Risk 5축은 다른 말이라 이 패턴에 안 걸린다. `sdd-review`의 「축별 결과」는 리뷰 항목 얘기라 예외다)
- `grep -rn '해당 없음' plugins/claude-harness/agents/test-writer.md` 0건
- 옮길 글의 다섯 줄이 `implement.md`에 다 있고, `test-writer.md`는 그 자리를 가리킨다
- 버전 셋이 같다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 옮길 글과 새 글을 한 줄씩 견준다
2. 결과는 검증 세션이 `phases/rul-testing/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 규칙 파일(`templates/**/rules/` · `templates/**/ledger/` · `*.tmpl` · `.claude/rules/` · `CLAUDE.md`)을 고치지 않는다
- 사람 이름 · 홈 절대 경로를 쓰지 않는다
- 새 테스트 파일을 만들지 않는다(ADR-072)
