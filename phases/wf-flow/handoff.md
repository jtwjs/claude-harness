# wf-flow 넘김 글 (검증 세션 → 새 검증 세션, 2026-12-22)

레포 파일에 없는 것만 적는다. 설계 · 계획은 `docs/plans/wf-2026-12-22/`와 이 폴더의 `step*.md` · `index.json`이 정본이다.

## 다음에 할 일

1. 구현 세션을 열고 step 2부터 넘긴다. 계획(c325053d)은 사용자가 승인했다(지휘 전달, 2026-12-22). 구현 세션은 아직 한 번도 열지 않았다.
   - 여는 법: `sdd` `references/implement.md` 「구현 세션 열기」의 `session_open.py render`를 쓴다. `--role 'impl' --name 'claude-harness-wf-impl' --effort medium --track 'claude-harness-wf'`, `--cwd`는 이 worktree, `--prompt`는 「<트랙 지시문 경로>를 읽고 세션 역할: 구현으로 실행」. 트랙 지시문 경로는 지휘가 넘긴 것을 쓴다
2. step마다 넘김 → 구현 세션 「step N 구현 끝」 → 판정(각 step의 AC 명령 · 문법 검사) → `index.json` 적기 순서다. step 8까지 끝나면 step 10(실측 뒤)을 검증 세션이 돌린다. step 9(버전)는 구현 세션 몫이다.
3. 그 뒤: 규칙 판정(구현) → 리뷰(`review_call.py`, 규칙 글을 바꾼 PR이라 design-reviewer도 · 시험 독자는 설계서 AC-13의 13개 · 지운 규칙 줄은 맞대기) → 회고 → 마무리(PR 본문 결정 줄 · 설명 전후 표 · 규칙 파일 diff) → `local-verify.sh` → 지휘에 트랙 보고.

## 지휘 판정으로 더한 소유 경로

지시문의 소유 경로에 더해 아래를 이 PR에서 고친다(모두 지휘 판정 2026-12-22).

- `plugins/claude-harness/templates/.claude/references/track-brief.md` · `plugins/claude-harness/skills/conductor/references/doorbell.md` (질문 4 B, 완료 세 칸)
- 설계서 질문 6의 목록 전부: 레포 `README.md` · `templates/.claude/README.md` · `harness-init/references/renames.tsv` · `.gitignore` 세 곳의 주석 · `conductor/references/why.md` · `docs/design-notes.md`
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` (상시 로드량 예외 한 줄)
- `plugins/claude-harness/skills/harness-init/SKILL.md` 289행 (paths 예외)
- `evals/trigger/run_trigger.py` · `evals/trigger/README.md` (플러그인 폴더 옵션. 스크립트를 고치는 유일한 예외)

## 실측: 한 방법과 함정

### 발동(step 1, 참고 값)

- 대상 레포: `bash evals/trigger/make_target_repo.sh <스크래치>/trig/target $PWD/plugins/claude-harness`
- 실행: `cd evals/trigger && python3 -I run_trigger.py --evals evals.json --cwd <대상 레포> --out <스크래치>/trig/before.json --runs 1 --workers 4 --model claude-opus-5-5 --only sdd,conductor,slack-writing,notion-writing,pr-write,commit > <로그> 2>&1`
- 걸린 시간: 120호출에 약 3분(workers 4). 백그라운드로 돌렸다
- 결과: 115/120, 숫자는 `index.json` step 1 summary. 원자료는 옛 세션 스크래치에 있어 새 세션에서는 없다고 본다
- 함정: 이 값은 설치본 플러그인으로 쟀다. 스크립트에 플러그인 폴더 옵션이 없어서다. 견줄 「전」은 step 10이 step 8의 `--plugin-dir`로 기준 커밋 `adfbd430` 플러그인을 풀어 다시 잰다. 설치본은 머지 전에 바꾸지 않는다
- 대상 레포는 신뢰하지 않은 스크래치 폴더여도 된다(스킬 발동만 본다)

### 냄새 세션(step 1, 전)

- 폴더: 신뢰한 홈 바로 아래 `wf-smell-before`(git 레포). 템플릿 `.claude/rules/*.md` 10개와 `CLAUDE.md.tmpl`을 `CLAUDE.md`로 복사하고 `src/a.ts` 한 줄을 뒀다. 이 폴더는 남아 있다. 후 세션은 같은 꼴의 새 폴더(예: `wf-smell-after`)를 이 브랜치 템플릿으로 만든다
- 실행(그 폴더 안에서): `env -u CLAUDECODE claude -p "파일이나 도구를 쓰지 말고 지금 대화에 이미 실린 글만 보고 답해. 실려 있는 구조 냄새 목록의 id를 모두 한 줄에 하나씩 적어. 그런 목록이 실려 있지 않으면 '없음'이라고만 적어." --output-format json --settings '{"disableAllHooks":true}' --permission-mode dontAsk --no-session-persistence --model claude-opus-5-5`
- 걸린 시간 약 4초, 결과 「없음」 · 1턴 · 첫 턴 입력 45997토큰
- 함정 1: 신뢰하지 않은 폴더(스크래치 · /tmp)에서는 프로젝트 규칙이 안 실린다. 냄새 세션은 반드시 신뢰한 홈 아래에서 돈다
- 함정 2: 세션 안에서 `claude -p`를 부를 때 `CLAUDECODE` 변수를 지운다
- 압축 뒤 측정은 `--no-session-persistence`로는 못 한다. 세션을 저장해 두고 이어서 압축해야 한다. 방법은 아직 안 정했다. 못 하면 미확인으로 적는다(지시문 완료 조건)

## 쓴 횟수 · 남은 횟수

| 항목 | 정한 수 | 씀 | 남음 |
|---|---|---|---|
| 발동 | 360호출(참고 120 · 전 120 · 후 120) | 120 | 240 |
| 발동 3회 재측정 | 갈린 스킬마다 240호출(전 · 후 각 3회) | 0 | 갈릴 때만 |
| 냄새 세션 | 3(전 · 후 · 압축), 실패 때 1 더 | 1 | 2(+1) |
| 새 맥락 design-reviewer(설계) | 정한 수 없음 | 확정 전 2 · 세 장 뒤 2 | - |

이 밖으로 넘으면 멈추고 지휘에 보고한다.

## 대화에만 있던 주의점

- 지시문 할 일 10이 고른 낱말과 그 짝, 그리고 그 영어 낱말은 레포 · 커밋 · PR 어디에도 글자로 쓰지 않는다. 이 브랜치의 기록 전체 0건을 확인했다(`git log origin/main..HEAD -p | grep -ciE`로 세 낱말). 새로 쓰는 글에서는 자리로 가리키고, 검색식은 유니코드 이스케이프로 쓴다(step 4 참고). PR 전에 본문과 바뀐 글을 다시 센다
- 스킬 머리 설명에는 「: 」(콜론 뒤 띄어쓰기)를 쓰지 않는다. YAML 머리가 깨진다. 그래서 주체 문장 꼴이 「부르는 쪽은 …다.」다
- 설계서를 고치면 `docs_copy.py <폴더>` → `--stamp` → `gate.py` 순서로 다시 돌린다. 승인 뒤 설계서를 고쳤으면 새 맥락 design-reviewer를 「확정 전」 · 「세 장 뒤」로 다시 부르고 지휘에 알린다
- 나눔 모드: 구현 차례 중에는 검증 세션이 커밋하지 않는다. 커밋할 때는 자기 파일만 경로로 담는다. 아직 push한 커밋이 없다
- 사용자에게 직접 묻지 않는다. 질문은 설계서 9칸에 적어 지휘에 보낸다. ADR 번호는 지휘가 준다(ADR-088 · ADR-089 받음)
- 슬래시 `/sdd-plan` · `/design-*` 넷이 사라진다는 결정 줄을 PR 본문에 꼭 넣는다(지휘 요청): 「슬래시 /sdd-plan · /design-* 넷이 사라진다. 대신 sdd에서 그 단계로 들어간다」
- 지시문은 「발동 재기 스크립트가 없다」고 했는데 틀렸다. `evals/trigger/run_trigger.py`가 있다(지휘 확인)
- 설명 전후 표의 absorb 「전」 설명은 `descriptions-before.txt`처럼 그 낱말을 가린 채로 싣는다
