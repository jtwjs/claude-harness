# Step 3: init-parallel-line

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-3, AC-5
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-5 · 「상세 설계」
- plugins/claude-harness/skills/harness-init/SKILL.md

## 의도

- 채우는 수용 조건: AC-3, AC-5. 원본이 없는 지시를 받은 세션이 간단한 일은 바로 하고 새로 정하는 것만 묻게 하고, 옛 줄을 업그레이드에서 바꾸게 한다

## 작업

- 아래 글자를 그대로 넣는다. 다른 줄은 고치지 않는다(R-4)
- 글자가 지금 파일과 안 맞거나 두 번 이상 나오면 고치지 않고 검증 세션에 알린다

### 1. `plugins/claude-harness/skills/harness-init/SKILL.md`

지금 글자:

```
원본이 없는 지시는 사용자에게 묻는다
```

새 글자:

```
원본 자리가 안 적혀 있으면, 맡은 범위 안의 되돌릴 수 있는 일은 그대로 하고, 새로 정하거나 바꾸는 것은 확정으로 보지 않고 전한 세션에 묻는다. 적혀 있는데 열 수 없으면 하네스 플러그인 docs/track-common.md 「금지」를 따른다
```

이 글은 백틱 하나로 감싼 줄 안에 있다. 그래서 안의 경로에 백틱을 쓰지 않는다. 사용자가 고른 글자다(PRD 「결정」의 「원본을 볼 수 없는 지시」).

### 2. 같은 파일 §3 ⑧

아래 문장을 지운다. 앞 문장과 뒤 문장(「아니오면 깔지 않는다」)은 빈칸 하나로 잇는다.

```
업그레이드 모드에서 옛 줄(`지휘 세션(<레포>-conductor)`이나 `이슈 번호를 열어 확인한 뒤 따른다`가 든 줄)을 만나면 이 줄로 바꾼다.
```

### 3. `plugins/claude-harness/skills/harness-init/SKILL.md`

넣을 자리: §0 표의 「| `CLAUDE.md` 「결정 기록」 절 |」로 시작하는 줄 바로 아래

새 줄:

```
| `CLAUDE.md`의 `병렬 트랙:` 줄 | 줄이 있는데 §3 ⑧의 줄에 있는 문장 가운데 빠진 것이 있으면(옛 줄에는 `지휘 세션(<레포>-conductor)` · `이슈 번호를 열어` · `사용자에게 묻는다`가 들었다) 지금 줄과 ⑧의 줄을 나란히 보여 주고 🙋 승인 뒤 바꾼다. 레포가 그 줄에 더한 말은 남긴다. 거절하면 그대로 두고 적지 않는다. 다음 업그레이드에서 다시 묻는다. 줄이 없으면 넣지 않는다 |
```


- `tdd: false`. 사유: 이 레포는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh`가 종료 0이다(`.claude/harness.json`의 `verify.test`. `verify.typecheck`는 비어 있다). 검증 세션이 돌린다
- `grep -cF '원본이 없는 지시는 사용자에게 묻는다' plugins/claude-harness/skills/harness-init/SKILL.md || true`의 출력이 `0`이다
- `grep -cF '새로 정하거나 바꾸는 것은 확정으로 보지 않고 전한 세션에 묻는다' plugins/claude-harness/skills/harness-init/SKILL.md`의 출력이 `1`이다
- `grep -c '^| `CLAUDE.md`의 `병렬 트랙:` 줄 |' plugins/claude-harness/skills/harness-init/SKILL.md`의 출력이 `1`이다
- `grep -cF '만나면 이 줄로 바꾼다' plugins/claude-harness/skills/harness-init/SKILL.md || true`의 출력이 `0`이다
- 이 step의 구현 커밋에서 `git show --numstat --format= HEAD`의 둘째 열(지운 줄)이 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 위 `grep` · `git show`는 돌려도 된다
2. ARCHITECTURE 「불변 규칙」과 바뀐 줄을 대조한다
3. 결과는 검증 세션이 `phases/plugin-gap-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `.claude/harness.json`도 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 사람 이름 · 홈 경로 · 세션을 여는 도구의 이름을 글과 커밋에 쓰지 않는다
