# Step 15: uncommitted-retro-draft

## 읽어야 할 파일

- `docs/plans/plugin-pr-fold-2026-12-27/ADR.md`의 「결정할 것」 8번
- `plugins/claude-harness/skills/sdd/references/`의 `reflect.md` · `ship.md` · `review.md` · `flow.md` · `doc-trial.md` · `rule-judgment.md`, `plugins/claude-harness/skills/sdd/SKILL.md`
- `plugins/claude-harness/skills/conductor/references/session-end.md` · `plugins/claude-harness/skills/harness-gaps/SKILL.md`
- `docs/after-install.md` 48줄 · `plugins/claude-harness/templates/.claude/references/track-brief.md` 10줄

## 의도

- 사용자가 회고 초안을 커밋하지 않기로 정했다(2026-12-27, 하네스의 모든 작업). 회고는 프로젝트 허브에만 남는다. 감수한 대가: 보고에서 빠지고 초안도 잃으면 되살릴 수 없다
- 더하는 글보다 지우는 글이 많아야 한다. 지식 저장소가 없는 프로젝트를 까닭으로 새 예외나 대비책을 더하지 않는다

## 작업

1. 초안의 자리를 `reflect.md` 「1. 회고 1장」에 한 번만 정한다: `~/.local/share/claude-harness/retro/<레포>/<작업 폴더 이름>.md`. 작업 폴더 이름은 `phases/<묶음>/index.json`의 `docs` 값의 마지막 폴더(`<기능-날짜>`)다. 브랜치 이름을 쓰지 않는 까닭: 빗금이 들어가고, 끝난 이름을 다시 쓰면 옛 초안을 새 작업의 것으로 읽는다. `<레포>`를 구하는 법은 `review.md` 「회차 기록」의 원문 파일과 같다. 폴더가 없으면 만든다. 커밋하지 않는다. 작업마다 파일 하나다. PR이 여럿이면 PR마다 절을 하나씩 둔다. 두 세션이 같이 보고, 압축 뒤에 다시 읽는다. 다른 글은 자리를 다시 적지 않고 이 절을 가리킨다
2. 지우는 때를 정한다. 사용자에게 묻지 않는다
   - 지휘와 저장소가 있으면: 지휘가 허브의 그 달 회고 파일에서 그 PR의 절을 찾은 뒤에만 지운다. 「올림 반영」 줄만 보고 지우지 않는다. PR이 여럿이면 모두 찾은 뒤다. 회고 파일의 자리와 꼴은 설계서의 것을 쓴다. `session-end.md` 「작업의 끝」 4번에 넣는다. 대화를 비운 뒤에도 되게, 폴더에 남은 파일 목록으로 본다
   - 혼자이고 저장소가 있으면: 결과가 「보냄, 받은 키」일 때 그 세션이 지운다. 그 밖의 결과면 남긴다
   - 저장소가 없으면: 보고를 낸 뒤 지운다
3. 원격이나 PR을 안 쓰는 레포가 설계 세트의 `RETRO.md`에 회고를 쓴다는 예외를 지운다(`reflect.md` · `ship.md` 두 곳). 회고를 커밋하는 길이다. 세트를 지우지 않고 알리는 것은 그대로다
4. `ship.md`
   - 초안은 `phases/`를 지워도 남는다. 초안을 `phases/`와 같이 잃는다고 보고 쓴 글(지우기 전에 회고와 규칙 후보를 뽑기 · 고치면 커밋하기 · 잃으면 앞 커밋에서 읽기 · `phases/`를 지운 뒤의 것은 보고에만 잇기)을 지우거나 줄인다. PR 뒤에 생긴 일도 초안에 적고, 보고를 쓸 때 초안에서 옮긴다
   - 설계 세트와 `reviews`에서 뽑는 것은 전처럼 지우기 전에 한다
   - 커밋에서 초안을 찾는 명령은 옛 PR을 읽는 길로만 남긴다. 초안이 커밋에 든 PR이라고 밝힌다
   - 같은 PR에 태우는 것에서 회고 초안을 뺀다
5. `review.md`: 머리의 「회고 초안에 적는다」 줄과 「회차 기록」의 세지 않는 실행 줄에서, 커밋 때문에 늦춰 적으라는 말을 지운다. 초안은 커밋하지 않으니 생긴 때 바로 적는다. `phases/`를 지운 뒤에도 같다. 회차 기록(`reviews`)을 쓰는 때는 바꾸지 않는다
6. `session-end.md` 「작업의 끝」 2번: 보고에 없는 칸은 위 1의 파일에서 읽는다. 작업 폴더 이름은 보고나 커밋 메시지의 `설계 세트:` 줄에서 읽는다. 파일이 없으면 그 칸은 `못 받음`이다. 커밋에서 초안을 찾는 글은 지운다
7. `harness-gaps/SKILL.md` 164줄: 새 PR이면 허브 → 위 1의 파일 → 그 PR의 커밋 메시지 차례다. 커밋에 든 초안은 옛 PR일 때만 찾는다
8. `flow.md` · `sdd/SKILL.md` · `docs/after-install.md` · `track-brief.md`에서 초안이 `phases/`에 있다는 말을 고친다

## Acceptance Criteria

- `git grep -nE 'retro\.md|RETRO\.md' -- plugins docs` 의 남은 줄이 모두 옛 PR을 읽는 길이다
- 초안을 커밋하라거나, 지우는 커밋의 앞 커밋에서 새 PR의 초안을 읽으라는 줄이 0개다. 규칙 틀 `CLAUDE.md.tmpl` 30줄은 16단계가 고친다
- 자리의 전체 경로는 `reflect.md` 한 곳에만 있다
- 바뀐 플러그인 글의 글자 수가 줄었다(고치기 전후 `wc -m` 합)
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- 규칙 파일(`.claude/rules/**` · 규칙 틀 · `CLAUDE.md` · `CLAUDE.md.tmpl` · `templates/seat/CLAUDE.md.tmpl`)을 고치지 않는다. 허락을 기다리는 중이다
- 코드를 고치지 않는다
- 이미 올린 커밋을 고쳐 쓰지 않는다
- 개인 컴퓨터의 실제 경로를 글에 넣지 않는다(`~/`로 시작하는 자리는 된다)
