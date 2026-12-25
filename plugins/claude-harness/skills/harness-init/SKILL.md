---
name: harness-init
description: 레포에 하네스를 깐다 — 진단하고 검증 명령을 실제로 돌려 본 뒤, 기계가 모를 것만 인터뷰해 CLAUDE.md·.claude/{harness.json,rules,references}·CI를 만든다. 새 프로젝트나 첫 적용 때 한 번. 이미 깔린 레포면 업그레이드 모드("하네스 업그레이드해줘"), 지휘 폴더면 지휘 자리 모드("지휘 자리 깔아줘"). 점검만은 harness-doctor. 부르는 쪽은 사람이다(`/harness-init`).
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent]
disable-model-invocation: true
---

레포를 진단해 **사실로 채우고**, 기계가 모르는 것만 묻는다. **추측으로 빈칸을 채우지 않는다.**

> 🔴 **이 스킬의 유일한 실패 모드는 "돌지 않는 명령을 적는 것"이다.** 명령은 전부 **실제로 실행해 보고 통과한 것만** 기록한다.
>
> 확인받기(`permissions.ask`) 줄만 예외다. 배포 · 마이그레이션 명령은 돌리지 않고 실재만 확인한 뒤 승인받은 줄을 넣는다(§2-c).

레포 설치 · 업그레이드 모드의 범위 · 보고 · 기본값: 범위는 레포 안 하네스 파일(`CLAUDE.md` · `.claude/` · CI)이다. 보고는 `verify` red/green과 마지막 「비어 있는 칸」 목록이다. 돌려서 통과하지 않은 명령은 적지 않고 비운 칸으로 보고한다. 애매하면 추측하지 않고 묻는다. 지휘 자리 모드의 보고 형식 · 재시도 상한은 그 절에 있다.

## 지휘 자리 모드

사용자가 지휘 자리를 깔거나 다시 맞춰 달라고 할 때만 이 절을 하고 끝낸다. 레포에 하네스를 깔지 지휘 자리를 깔지 애매하면 먼저 묻는다.

파일은 아래 스크립트만 쓴다. 세션 여는 명령 설정(`~/.claude/session-open.json`)은 `session_open.py`로만 쓴다. 지휘 폴더 · 지휘 설정(`~/.claude/conductor.json`) · 세션 여는 명령 설정 · 세컨드브레인(사용자의 개인 지식 저장소)을 직접 고치지 않는다. 고칠 것이 나오면 무엇을 고쳐야 하는지 알리고 사용자에게 맡긴다.

1. 세 값을 정한다. 지휘 설정이 있으면 `seat` · `repos` · `secondBrain.path`의 지금 값을 보여 주고, 있는 값은 다시 묻지 않는다. 없는 값만 묻는다.
   - 지휘 폴더: 사용자가 따로 말하지 않았으면 지금 폴더를 추천한다. 설정의 `seat`과 다르면 어느 폴더에 깔지 확인한다.
   - 대상 레포: 경로를 직접 받는다. 더할 레포만 `--repo`로 넘긴다. 말하지 않은 레포는 설정에 남는다.
   - 세컨드브레인: 경로를 받으면 `--second-brain`, 안 쓴다고 하면 `--no-second-brain`을 쓴다. 설정에 있으면 둘 다 넘기지 않는다.
2. 세션 여는 명령 칸을 본다(하네스 레포 ADR-043(세션 여는 명령은 사용자 설정 칸 하나)).

   ```bash
   python3 "$(claude-harness root)/scripts/session_open.py" show
   ```

   | 종료 | 할 일 |
   |---|---|
   | 0 | 지금 틀을 보여 주고 묻지 않는다. 3번으로 간다 |
   | 1 | 「세션 여는 명령 틀」을 한 줄로 묻는다. 아래 셋을 같이 보인다. 받은 틀을 그대로 보여 주고 🙋 쓰기 승인을 받아 `set`으로 쓴다. 안 쓴다고 하면 쓰지 않고 보고의 「연결 안 함」에 적는다 |
   | 2 | 설정의 틀이 틀렸다. 이유를 알리고 파일은 사용자가 고치게 한다. 덮어쓰지 않는다. 3번으로 간다 |

   - 같이 보일 것: 사람이 보는 칸에 Claude 세션을 여는 명령이다 · 자리는 `{cwd}` · `{name}` · `{effort}` · `{prompt}` · `{track}` · `{role}` 여섯이고 `{cwd}` · `{prompt}` · `{effort}`는 꼭 있어야 한다(하네스 레포 ADR-043) · 자리를 따옴표로 감싸지 않는다(값은 스크립트가 감싼다)
   - 쓰기: `python3 "$(claude-harness root)/scripts/session_open.py" set '<틀>'`. 틀에 작은따옴표가 들어 있으면 셸 인자로 넘기지 않고 사용자에게 알린다(틀 안의 자리는 따옴표로 감싸지 않으므로 보통은 없다). 종료 2면 이유를 알리고 다시 묻는다. 종료 1이면 그 사이 칸이 생겼거나 파일이 깨졌다. 쓰지 않고 이유를 알린다
3. 계획을 낸다. 경로마다 따옴표로 감싼다. `plan`은 파일을 쓰지 않는다.

   ```bash
   python3 "$(claude-harness root)/skills/harness-init/scripts/seat_setup.py" plan --seat "<지휘 폴더>" [--repo "<더할 레포>"]... [--second-brain "<폴더>" | --no-second-brain]
   ```

   | 종료 | 할 일 |
   |---|---|
   | 0 | 바꿀 것이 없으면 6번으로 간다. 있으면 4번으로 간다 |
   | 1 | 「물을 것」을 하나씩 묻는다. 승인받은 플래그나 새로 받은 값만 붙여 `plan`을 다시 돌린다. 자리 바꾸기를 거절하면 바로 끝낸다. 없는 레포를 빼는 것을 거절하면 경로를 고친 뒤 처음부터 다시 하라고 알리고 끝낸다 |
   | 2 | 멈춘 이유와 고칠 곳을 알린다. 사용자가 고쳤다고 하면 `plan`부터 다시 한다 |

4. 계획 전체를 줄이지 않고 보여 준 뒤 🙋 쓰기 승인을 받는다. 3번에서 받은 플래그 승인은 쓰기 승인을 대신하지 않는다. 거절하면 쓰지 않고 끝낸다.
5. 승인받은 계획과 같은 인자에 그 계획의 확인값을 붙여 쓴다.

   ```bash
   python3 "$(claude-harness root)/skills/harness-init/scripts/seat_setup.py" apply <승인받은 plan과 같은 인자> --plan <확인값>
   ```

   | 종료 | 할 일 |
   |---|---|
   | 0 | 6번으로 간다 |
   | 1 | 그 사이 물을 것이 생겼다. 3번의 종료 1처럼 묻고 `plan`부터 다시 한다 |
   | 2 | 이유를 알린다. 확인값이 다르면 `plan`부터 다시 해서 새 계획을 보여 주고 다시 승인받는다. 다른 이유면 3번의 종료 2처럼 한다 |
   | 3 | 쓴 것과 못 쓴 것, 이유를 그대로 알린다. 쓴 것을 되돌리지 않는다. 사용자가 원인을 고치면 `plan`부터 다시 하고 새로 승인받는다 |

6. 결과를 보고하고 새 세션을 열라고 안내한다.
   - 폴더 신뢰와 외부 문서 가져오기 승인 창이 뜨면 사람이 누른다.
   - 외부 문서를 승인하지 않으면 원칙과 지휘 규칙을 못 읽을 수 있다.
   - 연결은 새 세션에서 `/harness-doctor`로 확인한다.

- 보고 형식: 첫 줄은 결과다(깔았다 · 바꿀 것 없음 · 멈춤 · 쓰다가 실패). 이어서 쓴 것 · 못 쓴 것 · 「연결 안 함」 · 알림을 싣고, 마지막 줄에 사용자가 할 일 하나를 적는다. 해당하는 것이 없는 칸은 뺀다.
- 재시도 상한: 같은 이유로 두 번 멈추거나 실패하면 더 돌리지 않는다. 확인값이 다른 것도 같다. 출력과 함께 사용자에게 알린다.
- 애매할 때 기본값: 쓰지 않고 묻는다. 승인인지 분명하지 않은 답은 승인으로 보지 않는다.

## 0. 이미 깔린 레포: 업그레이드 모드

`.claude/harness.json`·`.claude/README.md` 중 하나라도 있으면 아래만 하고 끝낸다. 진단·명령 실측·인터뷰·CI는 다시 하지 않는다(그건 사람이 고친 것을 덮는다). 손대는 것은 **템플릿이 주인인 사본**뿐이고, 규칙은 덮지 않고 **고르게** 한다.

| 대상 | 어떻게 |
|---|---|
| 지운·바뀐 스킬 이름 | 이름표 `${CLAUDE_PLUGIN_ROOT}/skills/harness-init/references/renames.tsv`(옛 이름 · 지금 · 언제, 한 줄에 옛 이름 하나)대로 그 자리만 고친다 |
| `.claude/README.md` 라우팅 표 | `${CLAUDE_PLUGIN_ROOT}/templates/.claude/README.md` 표와 대조해 빠진 행만 넣는다. 레포가 직접 넣은 행은 둔다 |
| 레포의 옛 팀 위키 폴더(`_brain/`) | 지우지 않는다. 하네스는 더 이상 깔지도 쓰지도 않는다는 것(하네스 레포 ADR-013)과 `rules/brain.md`가 있으면 그 규칙도 안 쓴다는 것을 한 줄 안내만 한다. 지울지는 레포 주인이 정한다 |
| `harness.json` | `harness.version`을 `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json` 버전으로. 템플릿에만 있는 최상위 키는 목록만 보여 주고 넣지 않는다(`harness-doctor` §0과 같은 판정). 예외는 `docs.archive`와 `ops.owner` 둘이다. `docs.archive`가 없으면 §4 「기록 창고」대로 값을 추천해 보여 주고 🙋 승인 뒤 넣는다. `ops.owner`가 없거나 비었거나 셋 밖의 값이면 §4 「장부」의 「누가 맡나」를 한 번 묻고 🙋 승인 뒤 넣는다. 값이 있으면 다시 묻지 않는다(하네스 레포 ADR-120) |
| `.gitignore` | `${CLAUDE_PLUGIN_ROOT}/templates/.gitignore.append`의 줄 중 빠진 것만 |
| `.github/workflows/ci.yml` | 고치지 않는다(파일 자동 수정 없음). 레포 `ci.yml`에 `gitleaks`가 없으면 안내 한 줄만 보인다: 「템플릿 CI에 비밀값 검사 잡 `secret-scan`이 새로 생겼어요. 넣으려면 `${CLAUDE_PLUGIN_ROOT}/templates/.github/workflows/ci.yml`의 그 잡을 이 레포 `ci.yml`로 복사하세요. 앱별 형태면 `ci-gate`의 `needs`에도 `secret-scan`을 넣으세요.」 |
| `.github/PULL_REQUEST_TEMPLATE.md` | 고치지 않는다(파일 자동 수정 없음). 레포에 이 파일이 있고 그 안에 「확인 기록」 제목이 없을 때만 안내 한 줄을 보인다: 「템플릿 PR 틀의 순서가 바뀌었어요. 「사람이 볼 것」이 첫 절 바로 아래로 올라가고 확인 기록이 짧아져 한 번 접혀요. 받으려면 `${CLAUDE_PLUGIN_ROOT}/templates/.github/PULL_REQUEST_TEMPLATE.md`와 견줘 손으로 옮기세요.」 제목이 있거나 레포에 이 파일이 없으면 안내하지 않는다 |
| `.claude/settings.json` | `${CLAUDE_PLUGIN_ROOT}/templates/.claude/settings.json`의 `permissions.deny` · `permissions.ask` 중 빠진 줄만 보여 주고 🙋 승인 뒤 합친다. 레포가 더한 줄(레포 고유 배포 · 마이그레이션 ask 등)은 둔다. 파일이 없으면 템플릿을 깐다 |
| 옛 팩 id | `stacks.packs`에 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/README.md` 「옮김표」의 옛 팩 id(프론트 · 백엔드)가 있으면 아래 「규칙」 행보다 먼저 한다. 새 id로 바꾼 `harness.json`을 임시 폴더에 만들어 `--harness`로 준다. 한 옛 규칙이 옮김표에 두 행 이상이면 같은 파일 이름 행이 견줄 짝이고, 다른 이름 행은 새로 깔지 묻는다. 스택 파일로 옮겨 간 줄은 「템플릿에서 지움」으로 보이므로 「스택 파일로 옮김」 표시를 단다. 그 줄에서 「레포 판 유지」를 고르면 같은 줄이 두 파일에 겹칠 수 있다고 알린다(하네스 레포 ADR-052 D3). 승인 뒤 `stacks.packs` 값을 새 id로 바꾼다 |
| 규칙 (`.claude/rules/`) | 아래 「규칙 견주기」대로 한다. 덮어쓰지 않는다. 레포가 일부러 고친 줄이 섞여 있다 |
| 규칙이 가리키는 설명 파일 (`.claude/references/`) | 새 판으로 바꾸거나 새로 깔기로 한 규칙이 가리키는 파일을 본다. 새 판은 새 초안의 `references/`에 있다. 레포에 없으면 그 규칙과 같이 깐다고 보여 준다. 빠지면 규칙이 없는 파일을 가리킨다. 레포에 있고 새 판과 다르면 기준 판과 함께 파일마다 3방향으로 견줘 고르게 한다 |
| 장부 (`.claude/rules/frontend*.md` · `backend*.md` · `operations.md`) | 프론트 팩(`fe/…`)이면 `frontend.md`(나눈 `frontend-*.md` 포함), 백엔드 팩(`be/…`)이면 `backend.md` · `backend-data.md` · `backend-ops.md`를 본다. 운영 장부 `operations.md`는 팩과 상관없이 보고, 표 아래 「운영 장부 올리기」를 따른다. 프론트 · 백엔드 장부가 없으면 만들지 묻는다(기존 갈래, §4 「장부」 절차). 거절하면 만들지 않고 끝 보고에 그 층의 「장부 없음」을 적는다. 있으면 견주지 않는다. 프론트 · 백엔드 장부는 틀(`${CLAUDE_PLUGIN_ROOT}/templates/stacks/fe/ledger/` · `be/ledger/`)에 새로 생긴 항목만 보여 주고 🙋 승인 뒤 「미정」으로 더한다. 같은 항목인지는 항목 이름의 괄호 앞까지로 견준다. 채운 결정 · 이유는 바꾸지 않는다. 예외는 하나다: 레포 장부에 「운영 설정으로 띄우는 테스트」 행이 있으면 옛 답을 보이고, 🙋 승인 뒤 틀의 「운영에만 있는 설정값이 빠지면 배포 전에 알게 하는 확인」 행(결정 칸은 「미정」)으로 바꾼다. 거절하면 옛 행을 그대로 두고 새 행도 더하지 않는다. 옛 이름은 테스트를 운영 DB에 붙이라는 말로 읽힌다. 레포 프론트 · 백엔드 장부에 운영 장부로 옮긴 칸(새 BE · FE 틀의 「규칙 따름: `operations.md` …」 줄이 가리키는 칸)이 채워져 있고 받을 칸이 운영 장부에 있으면, 그 값을 운영 장부 칸으로 옮기고 원래 행을 「규칙 따름」 한 줄로 바꾸자고 보인다. 🙋 승인 뒤에만 쓰고, 거절하면 두 곳에 그대로 둔다. 백엔드 「비밀 값 보관 자리」의 받을 칸은 운영 장부 「비밀값 넣는 길」이다. 받을 칸이 이미 차 있으면 두 답을 보이고 어느 것을 남길지 묻는다. 고른 답은 이유 · 주체와 함께 운영 장부 칸에 쓰고, 백엔드 행은 「규칙 따름」 한 줄로 바꾼다. 사용자가 고른 이 칸만 채운 칸을 바꾸지 않는다는 규칙의 예외다. 답을 받기 전에는 두 곳을 그대로 둔다. 이미 깐 BE · FE 장부에 틀의 「멈춤」 절이 없으면 그 절을 보여 주고 🙋 승인 뒤 더한다 |
| 용어집 `docs/system/glossary.md` | 있으면 고치지 않는다(하네스 레포 ADR-038). 없고 옛 `docs/glossary.md`도 없으면 `${CLAUDE_PLUGIN_ROOT}/templates/docs/system/glossary.md` 틀을 깔지 묻는다(🙋). 옛 `docs/glossary.md`가 있으면 새 틀을 깔지 않는다(용어집이 둘이 된다). 자리가 바뀌었다는 것과 사람이 돌릴 명령 한 줄만 알린다: `mkdir -p docs/system && git mv docs/glossary.md docs/system/glossary.md` |
| 이미 있는 설계 문서(`docs/` 아래 작업별 폴더 · `docs/retro/`) | 그대로 둔다. 「옛 폴더는 그대로 두고, 새 작업부터 `docs/plans/`와 `docs/system/`을 쓴다」고 한 줄로 안내한다 |
| 진행 중인 작업(`phases/*/index.json`의 `docs`가 가리키는 폴더) | 건드리지 않는다. 그 작업은 옛 자리에서 끝내고, 세트를 지우지 않는다고 알린다 |
| 시스템 문서(`docs/system/<관심사>.md`) | 업그레이드가 쓰지 않는다. 다음 작업의 마무리 PR이 그 관심사의 첫 장을 쓴다 |
| `CLAUDE.md` 「결정 기록」 절 | 옛 자리(`docs/plans/` 밖의 작업별 폴더)를 가리키면 `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.md.tmpl` 같은 절의 새 세 줄을 보여 주고 🙋 승인 뒤 바꾼다. 늘 실리는 글이라 그대로 두면 `sdd`가 쓰는 자리와 어긋난다. 레포가 그 절에 직접 더한 줄은 둔다. 이미 쓰는 ADR 관행(`docs/adr/` 등)이 있으면 바꾸지 않는다. 위와 따로, `CLAUDE.md`에 `버린 대안을 쓴다`가 든 줄이 있으면(`grep -nF '버린 대안을 쓴다' CLAUDE.md`) 파일은 고치지 않고 안내 한 줄을 보인다: 「PR 본문에 결정을 적는 법이 바뀌었어요. 설계 세트에 있는 결정은 PR 글에 옮기지 않아요. 받으려면 `CLAUDE.md`의 그 줄을 `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.md.tmpl`의 「PR 본문」 줄로 손으로 바꾸세요.」 그 글자가 없으면 안내하지 않는다 |
| 새로 맞는 팩 | §1-b 스택 판정을 빌드 파일로 다시 돌려 `stacks.packs`에 없는 팩이 나오면 목록만 보여 준다(예: init 뒤에 생긴 팩). 넣으면 그 팩을 더한 `harness.json`으로 아래 「규칙 견주기」를 하고 `stacks.packs`에 더한다 — 🙋 승인 뒤 |

**운영 장부 올리기**: 운영 장부(`.claude/rules/operations.md`)는 `ops.owner`에 따라 아래처럼 한다. `ops.owner`를 모르면 위 `harness.json` 행대로 먼저 묻는다. 답을 못 받으면 운영 장부를 건드리지 않고 끝 보고에 「운영: 누가 맡는지 모름」을 적는다.

| `ops.owner` | 운영 장부 | 하는 일 |
|---|---|---|
| `full` | 있음 | 틀(`${CLAUDE_PLUGIN_ROOT}/templates/stacks/ops/ledger/operations.md`)에만 있는 행을 보여 주고 🙋 승인 뒤 더한다. 결정 칸은 「미정」이고, 배포 흔적(§4 「장부」 0번)이 없으면 「미정: 배포 전」이다. 결정 칸이 글자 그대로 「해당 없음: 서버는 다른 사람이 맡는다」인 행이 있으면 「미정」으로 되돌리자고 같이 보인다. 화면 배포만 다루던 장부면 아래 「화면 배포만 다루던 장부를 올릴 때」도 한다 |
| `frontend` | 있음 | 틀에만 있는 행은 §4 「화면 배포만일 때 남기는 줄」에 있는 것만 보여 주고 🙋 승인 뒤 더한다. 결정 칸은 「미정」이고, 배포 흔적(§4 「장부」 0번)이 없으면 「미정: 배포 전」이다. 그 표에 없는 틀의 행은 더하지 않는다. §4 「화면 배포만일 때 남기는 줄」에 없는 행 가운데 결정 칸이 글자 그대로 「미정」이거나 「미정: 배포 전」인 행만 「해당 없음: 서버는 다른 사람이 맡는다」로 바꾸자고 보이고 🙋 승인 뒤 바꾼다. 행과 묶음은 지우지 않는다 |
| `other` | 있음 | 장부를 지우지 않는다. 틀에만 있는 행을 더하지 않는다. 「미정」 행은 `frontend`와 같이 다룬다 |
| `full` · `frontend` | 없음 | 만들지 한 번 묻는다. 만들면 §4 「장부」 절차로 쓴다. 거절하면 `harness.json`의 `rules.declined`에 `"operations.md": "<이번 하네스 버전>"`을 적고, 끝 보고에 운영 「장부 없음」을 적는다. `rules.declined`에 이번 버전으로 적혀 있으면 묻지 않는다 |
| `other` | 없음 | 만들지 묻지 않는다. 끝 보고에 「운영 장부 없음: 다른 사람이 맡는다」를 적는다 |

- 채운 칸은 한 글자도 바꾸지 않는다. 「미정: 찾은 것 / 정할 때」처럼 「미정」 뒤에 글이 더 있는 칸과 일부만 정한 칸은 채운 칸이다. 사람이 `## <묶음> — 해당 없음: <이유>` 한 줄로 줄여 둔 묶음도 채운 칸이다. 그 묶음의 행은 더하지 않고, 더하지 않았다고 같이 알린다
- 있는 행의 항목 이름은 바꾸지 않는다. 행이 같은지는 항목 이름의 괄호 앞까지로 견준다. 더하는 행 · 묶음 · 「멈춤」 줄은 틀의 순서대로 그 자리에 넣는다. 틀의 주석은 옮기지 않는다
- 이미 깔린 프론트 · 백엔드 장부의 「규칙 따름: `operations.md` …」 줄은 고치지 않는다

**화면 배포만 다루던 장부를 올릴 때**: `ops.owner`가 `full`이고 운영 장부가 §4 「화면 배포만일 때 남기는 줄」로 깔린 것이면, 위 `full` 줄에 더해 아래를 같이 보이고 🙋 승인 뒤 쓴다. 장부 머리에 화면 배포만 다룬다는 줄이 있거나, 틀의 묶음 가운데 제목째 없는 것이 있으면 그렇게 깔린 것으로 본다. `## <묶음> — 해당 없음: <이유>`로 줄여 둔 묶음은 제목이 있는 것이다.

- 장부 머리의 「이 장부는 화면 배포만 다룬다. 여기 없는 행과 묶음은 해당 없음이다(다른 사람이 맡는다).」 줄이 글자 그대로 있으면 그 줄을 지운다. 글자가 다르면 지우지 않는다. 그 줄이 남으면 없는 서버 물음이 「해당 없음」으로 읽힌다고 알리고 사람에게 맡긴다
- 틀에만 있는 묶음은 제목과 표째 더하고, 틀에만 있는 「멈춤」 줄도 더한다. 묶음째 더하는 행의 결정 칸도 위 `full` 줄과 같이 「미정」이나 「미정: 배포 전」이다
- 괄호를 빼고 쓴 행(「되돌리는 법」)은 틀의 그 행과 같은 행이다. 행을 하나 더 만들지 않는다. 결정 · 이유는 그대로 두고 항목 이름만 틀의 글로 바꾼다

**규칙 견주기**

1. 기준 판(레포 `harness.version` 판의 템플릿 폴더)을 이 순서로 찾는다. 기준 판이 없으면 어느 쪽이 바뀌었는지 가를 수 없다.
   - 설치 캐시 `~/.claude/plugins/cache/<marketplace>/<plugin>/<harness.version>/templates/`. 읽기만 한다. 폴더 배치는 Claude Code 쪽이라 바뀔 수 있다
   - 마켓플레이스 clone(`~/.claude/plugins/marketplaces/<marketplace>`, git 저장소)에서 `git log --format=%H -S'"version": "<harness.version>"' -- plugins/<plugin>/.claude-plugin/plugin.json .claude-plugin/plugin.json | tail -1` 커밋. 그 버전 문자열이 처음 들어온 커밋이다. `-1`로 받으면 다음 버전으로 올린 커밋이 나와 기준이 한 판 앞서간다. 템플릿 폴더는 `plugins/<plugin>/templates/`이고, 없으면(0.49.0까지의 배치) 루트 `templates/`다. clone이 얕아 커밋 하나뿐이면 옛 판이 없다. 꺼낼 때는 `git archive <커밋> <템플릿 폴더>`를 임시 폴더에 푼다
   - 둘 다 없으면 2번의 옛 초안과 `--base`를 뺀다. 표 머리에 「기준 없음: 템플릿과 레포 중 어느 쪽이 바뀌었는지 모름」을 적는다
2. 초안 둘을 레포 밖 임시 폴더에 만들어 견준다. 앱 폴더 접두는 스크립트가 세 판에 같게 맞춘다.

   ```bash
   python3 "$(claude-harness root)/scripts/rule_lay.py" draft --out <임시>/new
   python3 "$(claude-harness root)/scripts/rule_lay.py" draft --out <임시>/old --templates <기준 판 templates>
   python3 "$(claude-harness root)/scripts/rule_lay.py" diff --new <임시>/new --base <임시>/old
   ```

   - 레포에 있는 규칙 파일이 초안에서 「뺌」으로 나오면, 두 초안에 같은 선택을 주고 다시 만든다: `--with <파일>`. `llm-pipeline.md`는 레포 사본의 `paths:`를 `--llm <glob>`으로 하나씩 준다
   - `harness.json`이 없는 레포는 §1-b로 판정한 팩을 적은 파일을 임시 폴더에 만들어 `--harness`로 준다
   - 옛 초안이 「팩 폴더가 없음」으로 종료 1이면 그때의 폴더 배치가 지금과 다른 것이다. 새 초안에는 있는데 옛 초안에 없는 파일(예: `react-components.md`)도 옮김표에서 옛 자리를 찾는다. 이때는 옮김표로 파일을 짝지어, 새 초안 · 기준 판 · 레포 사본을 직접 견준다
3. 나온 줄을 이렇게 고르게 한다(🙋).

   | 나온 말 | 고르는 법 |
   |---|---|
   | 템플릿만 바뀜 | 한 묶음으로 보이고 한 번에 받을 수 있게 한다 |
   | 둘 다 바뀜 · 다름(기준 없음) · 템플릿에서 지움 | 규칙마다 하나씩: 템플릿으로 · 레포 판 유지 · 합치기 |
   | 새 규칙 · 레포에 없음(기준 없음) | 글을 보여 주고 넣을지 묻는다 |
   | 파일마다(id가 없는 옛 사본) | 기준 초안 · 새 초안 · 레포 사본을 파일로 견줘 `템플릿에만 있음 / 레포에만 있음 / 둘 다 바뀜`으로 보이고, 파일마다 템플릿으로 · 레포 판 유지 · 줄 단위로 합치기를 고른다. 안 고친 파일은 새 판을 권한다 |
   | 레포에서 뺌 · 레포만 바뀜 · 레포가 더함 · 레포에 없는 파일 | 묻지 않는다. 없는 파일은 4번이 본다 |

   채운 `paths:`와 `non-obvious-patterns.md`의 `---` 아래 항목은 레포 것이다. 새 판을 골라도 남긴다.
4. 레포에 없는 파일을 본다. `harness.json`이 없는 레포는 건너뛴다.

   ```bash
   python3 "$(claude-harness root)/scripts/rule_lay.py" missing
   ```

   - 「권함」만 내용을 보여 주고 깔지 묻는다. 까는 글은 새 초안에서 가져온다. 새 초안에 없으면 2번의 선택을 더해 다시 만든다. `llm-pipeline.md`의 경로는 §3 ⑨처럼 정한다
   - 거절하면 `harness.json`의 `rules.declined`에 `"<파일>": "<이번 하네스 버전>"`을 적는다. 칸이 없으면 만든다. 다음 버전까지 다시 묻지 않는다
   - 「거절함」은 묻지 않는다. 「빠진 규칙」은 이름만 보인다. 일부러 뺀 것일 수 있다
5. 고른 대로 바꾼 규칙 파일을 임시 폴더에 만든다. `enforced:`에 있던 규칙을 새 글로 바꾸면 옛 항목을 빼고 본문에 쓴다. 그다음 §4 「규칙 깔기」 5번의 `lift`를 그 폴더에 돌린다. 전체 diff 승인 뒤 레포에 쓰고 8번의 `check`를 돌린다
6. 규칙이 안 닿는 곳을 본다: `python3 "$(claude-harness root)/scripts/rule_index.py" gaps`. 출력을 줄이지 않고 그대로 보인다. 종료 2면 이유 한 줄을 보이고 넘어간다

- 전체 diff를 보여 주고 🙋 승인을 받은 뒤 쓴다. 커밋은 `chore: harness <버전> 업그레이드` 한 건, push는 하지 않는다.
- 작업 트리가 더럽거나 기능 브랜치 위면 기본 브랜치에서 `git worktree add -b chore/harness-<버전> …`로 새 브랜치와 같이 따로 만들어 한다. 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md`를 통째로 읽는다. 끝나면 그 폴더만 `git worktree remove`로 지우고 브랜치는 남긴다. push하지 않은 업그레이드 커밋이 그 브랜치에 있다. 브랜치 없이 만들었으면 지우지 않고 사용자에게 알린다. `worktree remove`가 거절하면 `--force`를 쓰지 않는다.
- `harness.json`이 없는 레포는 있는 사본만 고친다. `harness.json`을 새로 만들면 훅이 켜지는 전체 설치가 되므로, 끝에 "전체 설치는 이 스킬을 처음부터"라고 한 줄 안내한다.
- 끝나면 옛 이름 grep 0건과 `harness.version`을 확인한다. 이름표 「지금」 칸에 든 새 경로(`sdd/references/<이름>.md`) 안의 글자는 옛 이름으로 세지 않는다.

## 1. 진단 (7축)

읽어서 판정한다. 없는 것은 **없다고 적는다.**

| 축 | 보는 것 |
|---|---|
| CLAUDE.md 정합성 | 있는가 · 적힌 명령이 실재하는가 |
| 도메인 맥락 | 이 서비스가 뭔지 아는 문서가 있는가 |
| 구조 지도 | 진입점·의존 방향을 알 수 있는가 |
| 검증 경로 | 무엇을 돌리면 통과인지 정해져 있는가 |
| 자동 게이트 | 훅·CI가 실제로 막는가 (경고만 하면 **없는 것으로 친다**) |
| 결정 기록 | 왜 그렇게 했는지가 어딘가 남는가 |
| 작업 단위 | 일을 쪼개는 규약이 있는가 |

## 1-b. 스택 판정

`${CLAUDE_PLUGIN_ROOT}/templates/stacks/README.md`의 표대로 **빌드 파일로만** 판정한다. 모노레포면 앱 디렉터리마다 따로. 결과는 `harness.json.stacks.packs`에 적는다.

⛔ **스택을 추측하지 않는다.** 빌드 파일이 없거나 표에 없는 조합이면 묻는다.

- 팩 id는 폴더 경로 그대로다(`fe/nextjs` · `fe/react-vite` · `be/kotlin-spring` · `be/nestjs`, 하네스 레포 ADR-032 D1 · 하네스 레포 ADR-052 D1). `stacks.packs`에 그 꼴로 적는다
- 스택 층 팩을 고르면 그 층의 공통 층이 같이 따라온다. 백엔드(`be/<스택>`)는 `be/rules/`가 조건 없이 다 따라온다. 프론트(`fe/<스택>`)는 `fe/rules/`가 따라오고, `fsd.md`는 처음 레포면 깔고, 기존 레포는 이미 FSD일 때만 깐다(하네스 레포 ADR-032 D6). 기존 레포가 FSD인지는 §4 「규칙 깔기」의 스크립트가 폴더로 가르고, 애매하면 묻는다

고른 팩의 `pack.md` 머리에 「미실측」이 있으면 사람에게 한 줄 알리고 그대로 진행한다(막지 않는다): 「<pack> 팩은 미실측이다 — 검증 명령 후보를 아직 어느 레포에서도 돌려 보지 않았다. §2에서 실제로 돌려 본 결과로 하네스 레포의 `plugins/claude-harness/templates/stacks/<pack>/pack.md`를 고쳐 주세요」.

## 2. 명령 실측 ⭐

`package.json` scripts·Makefile·CI 설정, 그리고 **판정된 팩의 `pack.md` 후보표**에서 후보를 뽑고 **하나씩 실제로 실행한다.**

- **통과한 것만** `harness.json.verify`에 적는다. 실패하면 **뺀다**(고치려 들지 않는다).
- **앱이 둘 이상**(모노레포 · `stacks.packs`에 root가 여럿)이면 앱별 형태로 적는다: `{"apps/api": {"test": "…"}, "apps/web": {…}}`. 키는 `stacks.packs[].root`와 같은 값이고, 명령은 **그 폴더에서** 실행해 본다(`cd <root> && …`). 앱별이면 단일 앱 키(`format`·`lint`…)는 지운다. `harness-doctor`와 검사 상한(`hooks/lib/verify_busy.py`)이 두 형태를 다 읽는다
- `verify.format`에는 **읽기 전용(`--check` 계열)만** 넣는다. 포맷 적용은 `auto-format` 훅이 편집 직후에 한다.
- 없는 키는 **비워 둔다.** 지어내지 않는다.
- `git.baseBranch` ← `bash "$(claude-harness root)/scripts/base-branch.sh"` 출력(harness.json이 비어 있으면 `origin/HEAD`로 떨어진다). exit 2면 사람에게 묻는다. `git.commitScope`는 기존 커밋 이력에 `type(scope):`가 쓰이는지 보고 제안한다. `verify.test`가 있으면 `$step.test`(영향받은 테스트만, `{since}`=브랜치 시작점 — 예 `vitest run --changed {since}`)를 늘 제안한다. 앱별이면 앱마다 제안한다. 제안한 명령은 그 레포(앱별이면 그 폴더)에서 한 번 돌려 통과한 것만 적는다. 비우면 step 판정마다 전체 test가 돈다. 그래서 비울 때는 이유 한 줄(예: 고르는 명령이 없는 스택)을 마지막 「비어 있는 칸」 보고에 남긴다(하네스 레포 ADR-037(`$step.test` 빈칸은 설치 · 점검에서 잡는다))
- `packageManager` ← lock 파일로 판정한다: `pnpm-lock.yaml`→`pnpm` · `yarn.lock`→`yarn` · `package-lock.json`→`npm` · `bun.lockb`→`bun` · JVM은 `gradlew`/`mvnw` 유무. 둘 이상이면 묻는다. §6 릴리스 세팅이 이 값을 읽는다.

**2-b. 테스트 러너·BDD 별칭 탐지** → `test.runner` · `test.bddAlias`.
별칭(`context` 등)이 없으면 **파일을 심지 않고** `bddAlias: false`로 기록한다. 검증 세션과 `test-writer`가 중첩 `describe`로 대체한다.

**2-c. 확인받기 후보** → `.claude/settings.json`의 `permissions.ask`. 레포 고유 배포 · 마이그레이션 명령을 찾되 실행하지 않는다.

- 찾는 곳: `package.json` scripts와 Makefile 타깃 중 이름에 `deploy` · `release` · `migrat` · `publish`가 든 것(스크립트 안에서 부르는 `npm publish` 같은 명령은 권한 규칙이 못 보니 그 스크립트 이름으로 잡는다), `.github/workflows/*.yml`에서 이름이나 `environment:`로 배포가 보이는 잡의 `run:` 줄, 빌드 파일에 있는 마이그레이션 도구의 적용 명령(예: `prisma migrate deploy` · Flyway · Liquibase Gradle 태스크)
- 실재 확인은 그 이름이 위 파일에 있는지로만 한다. 후보를 `명령 · 찾은 곳` 표로 보여 주고 🙋 승인한 줄만 `Bash(<명령>*)` 꼴로 템플릿 공통 ask 줄 뒤에 더한다. `<명령>`은 사람이 로컬에서 치는 꼴의 머리만 쓴다 — 스크립트는 레포 패키지 매니저의 `run` 꼴(`pnpm run deploy`), CI `run:` 줄은 `${{ … }}` 인자를 뺀 앞부분
- 이름만으로 배포인지 빌드인지 모르면 후보에 넣고 판정은 사람에게 둔다. 후보가 없으면 더하지 않고 §7 빈 칸에 적는다
- 사람이 없는 실행에서는 ask 줄이 거부된다. 헤드리스 권한 모드(`claude -p --dangerously-skip-permissions`)와 `--permission-mode auto` 둘 다 ask 줄 명령(`npm publish`로 확인)을 실행하지 않았다(실측). 사람 없이 돌려야 하는 명령은 ask에 넣지 않는다

## 3. 인터뷰 (기계가 모르는 것만, 10개)

① **절대 금기가 있나?** → CLAUDE.md 🔴 CRITICAL
② **처음 온 사람이 당하는 함정은?** → `non-obvious-patterns.md` 첫 항목
③ **이 서비스를 한 줄로?** → CLAUDE.md 첫 줄
④ **TDD를 강제할 경로는?** (후보 제시) → `tdd.include`/`exclude`. 없으면 `enabled: false` + **감점 보고**
⑤ **지킬 사용자와 데이터가 있나?**(이미 쓰는 사람 · 지워지면 안 되는 운영 데이터 · 이 프로젝트를 부르는 다른 시스템) → 없다는 답이면 `CLAUDE.md`의 한 줄 소개 아래에 한 줄을 넣는다: `지킬 사용자 · 데이터 · 이 프로젝트를 부르는 다른 시스템이 아직 없다. 옛 꼴과의 호환 · 데이터 옮기기 · 나눠서 바꾸기 때문에 구조를 물러서지 않는다. 그중 하나가 생긴 것을 보면 사용자에게 알리고 이 줄을 지우자고 한다.` 있다 · 모른다 · 답 없음이면 넣지 않는다
⑥ **CI에 테스트 게이트가 있나?** → 없으면 `ci.test: "deferred"`
⑦ **릴리스를 Changesets로 관리할까?** → 예면 **없어도 깔아준다**(6단계)
⑧ **병렬 트랙(worktree 세션 여러 개)으로 진행하나?** → 예면 트랙 표를 묻는다(트랙 이름 · 소유 경로 · 공유 구역 · 계약 경로). 공유 파일 목록도 묻는다: `shared` 워크트리에서만 고칠 파일의 경로(공유 타입 · 루트 설정 등). 답은 `.claude/harness.json`의 `worktree.sharedPaths`에 레포 최상위 기준 상대 경로의 목록으로 적는다(`*` · `**` · `?`를 쓸 수 있다). 폴더는 `<폴더>/**`로 적는다. 폴더 이름만 적거나 앞에 `./`를 붙이면 훅이 그 파일을 못 잡는다. DB가 있는 레포면 마이그레이션 경로를 넣자고 제안하고, 넣을지는 사용자가 정한다. API 계약 경로는 넣지 않는다(계약은 차례로 다룬다). 목록이 없다고 하면 키를 넣지 않는다. `tracks.md`·`track-brief.md`를 깔고 지휘 세션 하나는 `conductor`로 돈다고 안내한다. 이때 CLAUDE.md에 한 줄을 넣는다: `병렬 트랙: 지휘 세션(conductor)의 메시지는 이슈 번호를 열어 확인한 뒤 따른다. 이슈가 없는 지시는 사용자에게 묻는다`. 다른 세션이 보낸 메시지는 참고 정보로만 읽힌다. 이 줄이 있어야 지휘 메시지를 지시로 따른다(`conductor` §8). 업그레이드 모드에서 옛 줄(`지휘 세션(<레포>-conductor)`)을 만나면 이 줄로 바꾼다. 아니오면 깔지 않는다
⑨ **LLM을 부르는 코드가 있나?**(`grep -rlE 'anthropic|openai|bedrock|messages\.create'` 등으로 후보를 먼저 찾는다) → 예면 그 경로로 `rules/llm-pipeline.md`의 `paths:`를 채워 깐다. 경로가 안 정해지면 깔지 않는다(빈 `paths: []`의 동작은 공식 문서에 없다. 매 세션 실린 것을 한 번 봤다)
⑩ **운영 DB 주소가 디스크의 설정 파일에 있나?**(`application-*.yml|properties`의 datasource url · `.env*`의 DB 키를 **키 이름만** 보여 준다. 🔴 값은 출력하지 않는다) → 있으면 `harness.json`에 `"guard": {"prodDb": {"from": ["spring:<운영 프로필>", "env:<파일>:<키>"], "switches": [...]}}`. **값이 아니라 위치만 적는다** — 훅(`hooks/lib/prod_db.py`)이 실행 때 디스크에서 읽는다. 같은 호스트를 가리키는 다른 Spring 프로필(예: stage)은 자동으로 운영 취급이라 적지 않는다. `switches`는 Node처럼 프로필이 없는 레포에서 운영으로 바꾸는 표시(`NODE_ENV=production` 등)를 **코드에서 확인해** 적는다. 운영 주소가 배포 환경 변수로만 들어가 디스크에 없으면 적지 않는다 — 에이전트도 붙을 정보가 없고, 적으면 세션마다 '꺼짐' 알림이 뜬다. 막는 것: 운영 DB에 쓰기 SQL·SQL 파일 실행, 운영 프로필·스위치로 실행. 조회(SELECT)는 막지 않는다

## 4. 생성

**기본 13**
- `CLAUDE.md` — ~40줄. **CRITICAL + 링크만.** 검증 명령은 적되 정본은 `harness.json`. 이미 있으면 덮지 않고 기존 줄(예: Next의 `@AGENTS.md`)을 보존한 채 더한다
- `.claude/harness.json` — `harness.version` ← `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`의 `version`(어느 플러그인 버전으로 깔았는지. `harness-doctor` 검사 0이 읽는다). `docs.archive`는 아래 「기록 창고」대로, `ops.owner`는 아래 「장부」의 「누가 맡나」대로 채운다
- `.claude/README.md` — 라우팅 ~10줄
- `.claude/rules/` 규칙 여덟. 아래 「규칙 깔기」로 깐다
  - `non-obvious-patterns.md`: 플러그인 시드(셸 · CI 함정) + ②의 답 한 줄. 레포 항목은 `---` 아래부터
  - `testing.md`: `tdd-guard`의 판정 근거. **훅 면제 목록과 같은 표를 보게** 맞춘다
  - `every-change.md`(모든 변경에 거는 규칙. 늘 실린다) · `code-smells.md`(구조 냄새 목록. 늘 실린다) · `rule-writing.md`(규칙 쓰는 법) · `secrets.md`(비밀값 · 개인정보) · `system-docs.md`(시스템 문서 쓰는 법) · `promotion.md`(되풀이된 일을 구조로 옮기는 문턱)
- `docs/system/glossary.md` — `${CLAUDE_PLUGIN_ROOT}/templates/docs/system/glossary.md` 틀. 레포 용어 정본이고 PRD 키워드 표는 이 항목을 가리킨다(하네스 레포 ADR-038). 이미 있으면 덮지 않는다. 옛 자리 `docs/glossary.md`에 있으면 깔지 않고 §0 「용어집」 행대로 알린다
- `.claude/settings.json` — `${CLAUDE_PLUGIN_ROOT}/templates/.claude/settings.json`의 `permissions.deny`(훅이 꺼진 환경에서도 막히게) · `permissions.ask`(배포 · 공개 명령은 사람 확인) + §2-c에서 승인한 레포 고유 ask 줄. 이미 있으면 덮지 않고 빠진 deny · ask 줄만 보여 주고 🙋 승인 뒤 합친다

**기록 창고** → `harness.json`의 `docs.archive`. 작업이 끝난 설계 세트를 어디에 남기는지다(하네스 레포 ADR-076). 개인 폴더 경로는 적지 않고 종류만 적는다.

- §7의 허브 확인(`seat_check.py hub`)을 여기서 먼저 한 번 돌리고, §7에서는 그 결과를 쓴다. 다시 돌리지 않는다
- 출력이 「허브 있음」이면 `"hub"`를 추천한다. 그 밖(없음 · 건너뜀 · 확인 못 함)이면 `"pr"`를 추천한다. 건너뜀도 종료 0이라 종료 코드가 아니라 출력으로 가른다
- 🙋 값은 사람이 고른다. 같이 보일 것: `"pr"`는 원문을 PR에만 남기고, 결정을 작업 폴더 이름과 주제로 가리킨다 · `"hub"`는 거기에 더해 지휘가 PR 번호 · 커밋 · 경로를 허브에 전하고 ADR 번호를 쓴다
- `"pr"`인데 GitHub 원격이 없으면, 세트를 PR에서 확인할 수 없어 지워지지 않고 남는다고 알린다

**조건부**: 규칙은 TS면 `typescript.md`, ⑨면 `llm-pipeline.md`(아래 「규칙 깔기」가 가른다) · Dependabot(`${CLAUDE_PLUGIN_ROOT}/templates/.github/dependabot.yml` — 판정된 팩의 블록만 남기고 `directory`를 root로. 기준 브랜치가 기본 브랜치와 다르면 `target-branch`를 푼다. 레포에 이미 있으면 덮지 않는다) · ⑦이면 Changesets · ⑧이면 `.claude/references/{tracks,track-brief}.md`(`${CLAUDE_PLUGIN_ROOT}/templates/.claude/references/` — 트랙 표는 인터뷰 답으로 채우고, CLAUDE.md에 「트랙」 절 한 줄 + ⏬ 링크. 라벨은 `conductor` 첫 실행이 만든다) · CI 워크플로(`${CLAUDE_PLUGIN_ROOT}/templates/.github/workflows/ci.yml`) + PR 템플릿(`${CLAUDE_PLUGIN_ROOT}/templates/.github/PULL_REQUEST_TEMPLATE.md` — `pr-write`는 이 템플릿이 있으면 그 절 구조를 채운다. 레포에 이미 있으면 덮지 않는다)

**스택 팩**: 판정된 팩과 그 층의 공통 규칙, 그 규칙이 가리키는 설명 파일을 깐다(`e2e.md`는 Playwright가 있을 때, `fsd.md`는 §1-b 기준). 까는 법은 아래 「규칙 깔기」다. `pack.md`의 CI 셋업 스텝으로 `ci.yml`의 `{{SETUP_STEPS}}`를 채운다.

**갈래**: 규칙을 깔기 전에 레포마다 한 번 묻는다: 처음 · 기존. 규칙과 장부가 같은 답을 쓴다. 추천은 사실로 고른다. `project-new`에서 왔거나 소스가 kit 뼈대뿐이거나 코드가 없으면 처음, 아니면 기존이다. 사실이 애매하면 기존으로 본다. 쓰지 않는 쪽이 되돌리기 쉽다. 답이 없으면 규칙은 추천한 갈래로 간다. 추천이 처음이면 깔고, 끝 보고에 어느 갈래로 깔았고 어떤 사실로 골랐는지 한 줄을 적는다. 추천이 기존이면 승인을 못 받으니 규칙을 쓰지 않고 끝 보고에 「규칙 안 깖」을 적는다.

**규칙 깔기**: 규칙은 손으로 복사하지 않는다. `paths:`나 장치의 `@`에 앱 폴더가 하나라도 빠지면 그 규칙은 조용히 안 걸린다.

1. `harness.json` 초안을 레포 밖 임시 폴더에 먼저 만든다. 스크립트가 여기서 팩 · 앱 폴더 · `verify`를 읽는다.
2. 규칙 초안을 만든다. 나온 「깖」 · 「뺌」 줄이 까는 목록이다. 처음 갈래이고 프론트 팩이면 `--with fsd.md`를 준다. ⑨의 경로는 `--llm <glob>`으로 하나씩 준다.

   ```bash
   python3 "$(claude-harness root)/scripts/rule_lay.py" --harness <임시>/harness.json draft --out <임시>/draft
   ```

3. 기존 갈래면 `${CLAUDE_PLUGIN_ROOT}/skills/harness-init/references/existing-rules.md`를 읽고 그대로 초안을 견줘 고친다. 규칙 파일을 통째로 뺐으면 그 파일만 가리키던 설명 파일도 초안의 `references/`에서 뺀다. 처음 갈래면 건너뛴다.
4. 초안의 예시 자리를 채운다. `non-obvious-patterns.md`의 ②의 답과 `testing.md`의 면제 표도 여기서 채운다.
   - 규칙이 백틱으로 가리킨 코드 파일을 실제 경로로 바꾼다. 맞는 파일이 레포에 없으면 가리키는 글을 뺀다. 지킬 것과 이유는 남긴다
   - `testing-fe.md` · `e2e.md`의 「이 레포 현황」 절: 기존 갈래면 렌더 헬퍼 · MSW · e2e 폴더가 실제로 있는지 파일로 확인해 채우고 「새 코드는」 칸만 묻는다. kit으로 시작한 레포면 그 절을 지운다
5. 켜진 장치가 막는 규칙의 글을 파일 머리로 옮긴다. 「글로 둠」의 까닭을 보고에 한 줄씩 싣는다. 이 명령과 8번은 그 레포가 쓰는 Node 판으로 돌린다. 판이 다르면 린트 설정을 못 읽어 장치가 모두 「모름」이 되고 글이 다 남는다.

   ```bash
   python3 "$(claude-harness root)/scripts/rule_lay.py" --harness <임시>/harness.json lift <임시>/draft/rules
   ```

6. 🙋 승인. 처음 갈래는 물을 것이 없으면 바로 깐다. 기존 갈래는 「장부」 8번의 승인과 한 화면에서 받는다: 견준 표 · `local-` 초안과 리팩토링 제안 · 질문(섞인 것 · 원리를 못 찾은 것 · 보안 · 데이터) · 확인 못 한 것과 견주지 않은 것 · 깔 파일 목록. 🔴 기존 갈래는 승인 전에 이 레포에 어떤 파일도 쓰지 않는다(위 「기본」의 다른 파일도 같다).
7. 초안의 `rules/` · `references/`를 레포 `.claude/` 아래로, `harness.json` 초안을 `.claude/harness.json`으로 복사한다. 같은 이름이 이미 있으면 덮지 않고 보고한다. 사용자가 깔지 않기로 한 파일은 `harness.json`의 `rules.declined`에 `"<파일>": "<하네스 버전>"`으로 적는다.
8. 규칙을 검사한다. 종료 1이면 고친 뒤 다시 돌린다. 「장부 없음」 알림은 장부를 쓴 뒤 다시 본다.

   ```bash
   python3 "$(claude-harness root)/scripts/rule_index.py" check
   ```
9. 규칙이 안 닿는 곳을 본다: `python3 "$(claude-harness root)/scripts/rule_index.py" gaps`. 출력을 줄이지 않고 그대로 보인다. 종료 2면 이유 한 줄을 보이고 넘어간다

**장부**: 프론트 팩(`fe/…`) · 백엔드 팩(`be/…`)이 판정된 뒤 층마다 레포에 장부를 쓴다(앱마다가 아니다. 같은 층 앱이 둘인 레포는 이번 범위 밖이라 만나면 묻는다). 운영 장부는 팩과 상관없이 보고, 아래 「누가 맡나」의 답에 따라 쓴다. 층마다 같은 절차를 쓰고, 층마다 다른 곳만 따로 적는다. 원칙 · 갈래 · 나누는 법은 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/README.md` 「장부」 절이 정본이다(하네스 레포 ADR-032 D2 · 하네스 레포 ADR-052 D4 · 하네스 레포 ADR-055).

| 층 | 틀(`${CLAUDE_PLUGIN_ROOT}/templates/stacks/` 아래) | 레포 사본(`.claude/rules/`) |
|---|---|---|
| 프론트 | `fe/ledger/frontend.md` | `frontend.md` |
| 백엔드 | `be/ledger/backend.md` · `backend-data.md` · `backend-ops.md` | 같은 이름 세 파일 |
| 운영 | `ops/ledger/operations.md` | `operations.md` |

**누가 맡나**: `harness.json` 초안을 레포로 복사하기 전에 레포마다 한 번 묻는다: 「배포와 서버를 누가 맡나」. 추천에 쓰는 배포 흔적(아래 0번)은 묻기 전에 먼저 찾는다. 답은 `harness.json` 초안의 `ops.owner`에 적는다(하네스 레포 ADR-120).

| 답 | `ops.owner` | 운영 장부 |
|---|---|---|
| 다른 사람이 맡는다 | `other` | 깔지 않는다 |
| 나는 화면 배포만 한다 | `frontend` | 아래 「화면 배포만일 때 남기는 줄」의 행만 쓴다 |
| 내가 서버와 DB까지 맡는다 | `full` | 틀 전체를 쓴다 |

- 답 하나를 추천으로 보인다. 배포 흔적(아래 0번) · 백엔드 팩 · DB 설정(§3 ⑩에서 찾은 것)을 본다. 백엔드 팩이나 DB 설정이 있으면 「서버와 DB까지」를, 프론트 팩뿐이면 「화면 배포만」을 추천한다. 본 사실을 추천 옆에 한 줄로 적는다. 그 밖에는 추천 없이 묻는다
- 답을 못 받으면 `ops.owner`를 적지 않고 운영 장부도 쓰지 않는다. 끝 보고에 「운영: 누가 맡는지 모름」을 적는다. 다음 업그레이드가 한 번 더 묻는다. 답은 받았는데 `harness.json`을 레포에 쓰지 않고 끝나면(예: 갈래의 답이 없다) 답도 남지 않는다. 끝 보고에 받은 답과 「적지 못함」을 적고, 다음 설치가 다시 묻는다
- `ops.owner`가 `other`면 아래 0번부터의 운영 장부 줄을 건너뛴다. 프론트 · 백엔드 장부는 그대로 쓴다. 백엔드 운영 장부(`backend-ops.md`)는 이 답과 상관없이 백엔드 팩을 따라 깐다
- `ops.owner`가 `other`나 `frontend`일 때, 프론트 · 백엔드 장부 초안의 「규칙 따름: `operations.md` …」 줄이 가리키는 칸이 운영 장부 초안에 하나도 없으면, 그 줄 전체를 「해당 없음: 배포와 서버는 다른 사람이 맡는다」 한 줄로 바꿔 쓴다. 운영 장부를 깔지 않으면(`other`) 가리키는 칸이 하나도 없는 것이다. 하나라도 있으면 그 줄을 그대로 둔다. 누가 맡는지 모르면 그 줄을 그대로 둔다

**화면 배포만일 때 남기는 줄**: `ops.owner`가 `frontend`면 운영 장부 틀에서 아래 행과 줄만 써서 초안을 만든다. 표에 없는 행 · 묶음 · 「멈춤」 줄은 쓰지 않는다. 남는 행이 없는 묶음은 제목도 쓰지 않는다. 표는 묶음 안의 행과 「멈춤」 줄을 고르는 것이다. 제목 아래 머리 글 · 「적는 법」은 틀 그대로 두고, `paths:`는 아래 7번대로 채운다. 장부 제목 바로 아래에 이 줄을 둔다: 「이 장부는 화면 배포만 다룬다. 여기 없는 행과 묶음은 해당 없음이다(다른 사람이 맡는다).」

| 묶음 | 남기는 것(틀의 글자) |
|---|---|
| 내보내기 | 호스팅(에이전트가 명령이나 API로 다룰 수 있나 · 업체가 맡는 것과 내 쪽에 남는 것) |
| 권한과 비밀값 | 배포 권한 꼴(배포할 때 쓰는 권한: 쓸 때만 잠깐 받는 자격 · 오래 두는 키) · 비밀값 넣는 길 |
| 되돌리기 | 새 화면이 새 API를 부르면 화면과 서버 중 무엇을 먼저 내보내나 · 되돌리는 법 · 되돌리는 기준(숫자) · 되돌리기를 해 봤나 |
| 멈춤 | 「장기 클라우드 키를 CI 비밀 · 레포에 둔다」 · 「비밀값을 이미지 · 빌드 인자에 넣는다」 두 줄과 절 머리 · 끝의 글 |

- 「되돌리는 법」은 틀의 괄호를 빼고 쓴다. 틀의 행과 같은 행인지는 항목 이름의 괄호 앞까지로 견준다
- 채점(아래 8번)에는 다른 답과 같은 틀과 같은 기준표를 넘긴다. 채점 에이전트는 장부 머리의 그 줄로 없는 행을 「해당 없음」으로 본다

0. 배포 흔적: Dockerfile · compose 파일 · 워크플로의 배포 잡(§2-c 확인받기 후보와 같은 찾기) · IaC(`*.tf` · `k8s/` · `helm/`) · 플랫폼 설정(`fly.toml` · `vercel.json` · `netlify.toml` · `render.yaml` · `Procfile` · `app.yaml` · `wrangler.toml` · `serverless.yml`)을 찾는다. 하나라도 있으면 「있음」이다. 흔적이 없으면 운영 장부는 틀을 깔고 결정 칸을 전부 「미정: 배포 전」으로 둔다. 갈래 질문에 넣지 않는다. 흔적이 있으면 운영 장부도 위 「갈래」의 답으로 쓴다
1. 위 「갈래」의 답을 쓴다. 모노레포면 두 층 장부에 같은 답을 쓴다. 답이 없으면 장부를 쓰지 않고 끝 보고에 「장부 없음」을 적는다(다시 묻지 않는다)
2. 처음 · 문서 있음: 요구사항 · 구조 문서 위치를 받아 읽고 결정 칸을 쓴다. 구조 문서의 결정은 다시 쓰지 않는다. 판단이 필요하거나 구조 문서와 어긋나면 쓰기 전에 묻는다
3. 처음 · 문서 없음: 틀만 깔고 결정 칸은 「미정」으로 둔다. 프론트는 스테이징도 미정이라 pages E2E는 피처 테스트다
4. 기존: 코드에서 지금 쓰는 결정을 근거 경로와 함께 적는다. 근거를 못 찾았거나 두 방식이 섞여 있으면 「미정: 찾은 것 / 정할 때」로 적는다. 새 결정을 만들지 않는다. 프론트는 FSD가 아니면 「화면 구조」에 지금 구조를 적는다. 백엔드는 「데이터」의 스키마 정본 자리에 코드에서 찾은 마이그레이션 경로를 적는다(테이블 목록은 적지 않는다). 운영은 배포 파일에서 결정과 근거 경로를 적는다
5. 묶음 · 배우는 칸: 레포에 해당 없는 묶음은 표를 지우고 `## <묶음> — 해당 없음: <이유>` 한 줄로 줄인다. 「미정」 항목을 물을 때 틀의 배우는 칸(`<!-- 안 정하면: … -->`)에서 그 항목 줄을 같이 보인다. 레포 사본을 쓸 때 배우는 칸 주석 블록은 지운다
6. 장부 결정이 레포 규칙 사본과 다르면 쓰기 전에 묻는다(규칙 사본을 레포 판으로 고칠지, 코드를 고칠 과제로 남길지)
7. 쓰기: 위 표의 틀로 장부 초안을 만든다(쓰는 자리와 승인은 8번). `paths:`는 장마다 틀 주석의 팩 값으로 채우고(모노레포면 `root` 접두) 주석을 지운다. 백엔드 세 장은 `paths:`가 서로 다르다(본 장 API · 보안 · 서비스 / `backend-data.md` 마이그레이션 · 저장소 / `backend-ops.md` 설정 · 워커 · 테스트, 하네스 레포 ADR-052 D6). 기존 레포면 장마다 그 장 묶음이 다루는 파일(본 장은 서비스 경로까지)이 실제로 걸리는지 파일로 보고, 안 걸리면 레포 폴더 이름으로 glob을 고친다. 같은 이름 파일이 있으면 덮지 않고 보고한다. 운영 장부 `paths:`는 틀 주석의 기본값에서 시작해, 레포에서 찾은 배포 파일이 걸리는지 보고 고친다
8. 확인: 장부 초안을 레포 밖 세션 임시 폴더에 먼저 쓴다. 승인 전에는 레포에 아무 파일도 쓰지 않는다. 초안을 만든 층마다 `ledger-reviewer` 에이전트를 나란히 부른다. 입력은 층(`LAYER`) · 임시 폴더의 초안 경로(`LEDGER`) · 그 층 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/<층>/ledger/checkpoints.md`(`CRITERIA`) · 그 층 틀(`TEMPLATE`) · 범위 「전체」(`SCOPE`)다. 결과(기준마다 ✅ · ❌ · 「배포 전」 수)를 쓰기 승인 diff와 같이 보인다. ❌는 고치거나 「미정」으로 남긴 이유를 적는다. 초안을 다 만든 뒤 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/ledger-lenses.md`로 빠진 관점이 없는지 한 번 본다. 🙋 승인 뒤에만 레포 `.claude/rules/`에 쓴다
9. 크기: 프론트 장부가 ≈4KB를 넘으면 「장부」 절의 나누는 법대로 나누자고 한다. 백엔드 장부는 ≈4KB를 넘어도 더 나누지 않고, 끝 보고에 장마다 바이트를 적는다(하네스 레포 ADR-052 D6). 운영 장부도 ≈4KB를 넘어도 나누지 않고 끝 보고에 바이트를 적는다
10. 작업 규칙 줄: CLAUDE.md에는 장부 줄을 넣지 않는다(`paths:`로 자동으로 실린다). 레포에 AGENTS.md가 있으면 층마다 한 줄을 🙋 승인 뒤 넣는다. 프론트는 「프론트 코드를 고치기 전에 `.claude/rules/frontend.md`를 읽는다」, 백엔드는 「백엔드 코드를 고치기 전에 `.claude/rules/backend*.md`를 읽는다」, 운영은 「배포 파일을 고치기 전에 `.claude/rules/operations.md`를 읽는다」. Next의 `<!-- BEGIN:nextjs-agent-rules -->` 블록 안에는 넣지 않는다(`next dev`가 다시 쓴다). 운영 줄은 운영 장부를 깔았을 때만 넣는다

불분명하면 결정 칸은 「미정」이다. 추측으로 채우지 않는다.

**CI 워크플로 플레이스홀더** — 복사한 `.github/workflows/ci.yml`을 스크립트로 채운다. 하나라도 남기면 `run:`이 빈 스텝이 되어 GitHub Actions가 워크플로 자체를 거부한다. 팩이 있으면 `{{SETUP_STEPS}}`부터 위 「스택 팩」대로 채운 뒤 부른다.

```bash
python3 "$(claude-harness root)/skills/harness-init/scripts/fill_ci.py" .claude/harness.json .github/workflows/ci.yml
```

- exit 0이 될 때까지 끝난 것이 아니다. exit 1이면 stderr에 남은 플레이스홀더와 이유가 나온다 — 기준 브랜치를 못 정했으면 사람에게 묻고, 나머지는 이유대로 고친 뒤 다시 돌린다.
- `verify`가 **앱별**이면 스크립트는 `VERIFY_*`를 건드리지 않는다. `jobs` 전체를 `ci.yml` 맨 아래 주석 블록 형태로 바꾸고(앱마다 잡 · `paths` 필터 · `ci-gate`. 브랜치 보호 필수 체크는 `ci-gate` 하나) 다시 돌린다.

**`.gitignore` 보강** — `${CLAUDE_PLUGIN_ROOT}/templates/.gitignore.append`의 내용을 **기존 `.gitignore`에 덧붙인다**(덮어쓰지 않는다). 비밀값 파일(`.env`)이 커밋되는 것과 채점 리포트가 다른 클론에서 untracked로 뜨는 것을 막는다.
⚠️ `.claude/`를 통째로 ignore하지 않는다 — `harness.json`·`rules/`·`references/`는 **커밋되어야 자산**이다(안 그러면 dotfiles다).

⚠️ **`rules/`는 `paths:` frontmatter를 반드시 단다**(`non-obvious-patterns.md` · `every-change.md` · `code-smells.md`만 예외 — 상시). 붙이지 않으면 매 세션 전량 로드된다.

## 5. 심지 않는 것

- **구조 지도 파일** — 새로 만들지 않고 `CLAUDE.md` 안에 진입점·의존 방향을 적는다. 레포가 커지면 그때 분리
- **ADR 폴더 구조** — 이미 굴러가는 관행이 있으면 그것을 쓴다. 없으면 만들지 않는다. 결정은 설계 세트(`docs/plans/<기능-날짜>/ADR.md`)와 PR 본문에 남는다
- **`docs/plans/` 빈 폴더** — 만들지 않는다. git은 빈 폴더를 담지 못한다. 자리는 `CLAUDE.md` 「결정 기록」 절에 있고, 첫 작업이 만든다
- **시스템 문서의 첫 장** — 설치 때 쓰지 않는다. 그 관심사를 바꾸는 작업의 마무리 PR이 쓴다
- **하위 CLAUDE.md** — `.claude/rules/` + `paths:`가 1순위다. 하위 CLAUDE.md는 코드가 import하지 않는 폴더일 때만

## 6. 릴리스 세팅 (⑦이 예일 때만)

**쓰는 법만이 아니라 없으면 깔아준다.** 레포 고유값은 **자동 추출**한다 — 지어내지 않는다.

| 단계 | 하는 일 | 자동 추출 |
|---|---|---|
| 의존성 | `@changesets/cli` + changelog 플러그인 | 패키지 매니저는 `harness.json` |
| init·패치 | `.changeset/config.json` 생성 후 수정 | `repo` ← `git remote get-url origin`<br>`baseBranch` ← `bash "$(claude-harness root)/scripts/base-branch.sh"` 출력<br>`access` ← private면 restricted<br>`ignore` ← private 워크스페이스 |
| scripts | `package.json`에 2줄 | — |
| CI | PR에 changeset 추가가 있는지 검사 | 🔴 **없으면 exit 1로 차단**한다. 코멘트만 남기는 게이트는 없느니만 못하다. 우회는 `skip-changeset` 라벨 |

## 7. 검증 (필수)

`verify` 전체를 돌려 **red/green을 그대로 보고**한다.

이어서 이 레포의 허브(세컨드브레인에서 이 프로젝트를 맡는 파일)가 있는지 본다. 허브 파일은 열지 않고 스크립트의 결과만 쓴다. 레포에 세컨드브레인 경로를 적지 않는다.

```bash
python3 "$(claude-harness root)/skills/harness-init/scripts/seat_check.py" hub "<레포 폴더>"
```

| 종료 | 할 일 |
|---|---|
| 0 | 나온 결과(있음 · 건너뜀)를 한 줄로 적는다 |
| 1 | 지휘에 「허브 만들기」를 알리라고 사용자에게 안내한다. 허브를 직접 만들지 않는다 |
| 2 | 「확인 못 함」과 이유를 그대로 알린다. 허브가 없다고 적지 않는다 |

한 번만 돌린다. §4 「기록 창고」에서 이미 돌렸으면 그 결과를 쓴다. 어떤 결과든 레포 설치는 계속한다.

마지막에 **비어 있는 칸을 명시**한다 — `verify.test` 없음 / `verify.$step.test` 없음(이유 한 줄) / `ci.test: deferred` / `tdd.enabled: false` / `release.tool: null` / `stacks.packs: []`(팩 없음) / 레포 고유 ask 줄 없음(§2-c 후보 0) / 장부 없음(층마다: 프론트 팩인데 `.claude/rules/frontend*.md` 없음 · 백엔드 팩인데 `.claude/rules/backend*.md` 없음 · 운영 장부 `.claude/rules/operations.md` 없음. `ops.owner`가 `other`면 운영은 「장부 없음」 대신 「운영 장부 없음: 다른 사람이 맡는다」로, 답을 못 받았으면 「운영: 누가 맡는지 모름」으로 적는다).

> 🔴 **비었다는 사실을 말하지 않으면 조용히 죽는다.** 채우라고 강요하지는 않되, **매번 보이게** 남긴다.
