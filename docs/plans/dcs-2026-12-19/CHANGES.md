# 0.90.0

- `sdd` · `sdd-plan` · `sdd-review`: 작업 하나의 설계 세트(설계서 · 세 장 · 회고 `RETRO.md` · 변경 기록 `CHANGES.md`)를 `docs/plans/<기능-날짜>/`에 둔다. 마무리 때 원격 PR에 세트가 남았는지 확인한 뒤 지우는 커밋을 만든다. 확인하지 못하면 지우지 않고 알린다(하네스 레포 ADR-076)
- 새 규칙 `system-docs.md`: 관심사마다 지금 모습과 이유를 `docs/system/<관심사>.md`에 쓴다. 코드를 바꿔 틀려지면 같은 PR에서 고친다. 용어집 틀은 `docs/system/glossary.md`로 옮겼다
- 새 규칙 `promotion.md`: 되풀이된 일을 구조로 옮기는 문턱을 이 파일에만 적는다. `harness-gaps` · `harness-doctor` · `build-the-lever`와 회고 글은 숫자를 빼고 이 파일을 가리킨다
- `harness.json`에 `docs.archive` 칸을 더한다. `"hub"`면 지휘가 세트의 PR · 커밋 · 경로를 허브에 전하고 ADR 번호를 쓴다. `"pr"`이거나 비면 PR에만 남기고, 결정은 작업 폴더 이름과 주제로 가리킨다
- `pr-write`: PR 본문에 결정마다 고른 안 · 이유 · 버린 대안과 설계 세트 줄을 쓴다
- `harness-init`: 새 규칙 둘과 용어집 틀을 깔고 `docs.archive` 값을 추천한다. 값은 사람이 고른다
- `harness-doctor`: 문서 구조 검사(§12)를 더한다. `harness-score`는 `docs/system/` 문서가 있으면 결정 기록이 있는 것으로 센다
- `conductor`: ADR은 허브 목록 · 기준 브랜치 · 열린 PR에서 찾고, 하나도 못 찾으면 묻는다. 결정 이슈에는 PR 링크를 남긴다
- `explain`: 주간 복습 주제 목록 파일의 꼴을 스킬 글에 적는다
- 개발 쪽: 지울 글에만 있던 eval 실행법과 발동 측정기를 `evals/`로 옮긴다. `docs/BACKLOG.md`와 `docs/metric-candidates.md`를 지운다. 변경 이력은 머지된 PR 목록으로 본다
- 업그레이드 영향: 이미 있는 설계 폴더와 `docs/retro/`는 그대로 둔다. 진행 중인 작업은 옛 자리에서 끝내고 세트를 지우지 않는다. 옛 `docs/glossary.md`가 있으면 새 틀을 깔지 않고 옮기는 명령만 알린다. 새 규칙 둘과 `docs.archive`는 `harness-init` 업그레이드를 돌려야 들어간다. `CLAUDE.md` 「결정 기록」은 승인 뒤에만 바꾼다
- 에이전트가 글대로 하는지는 미확인: 5단계 뒤 전체 확인
