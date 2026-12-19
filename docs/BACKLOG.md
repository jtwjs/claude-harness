# BACKLOG

승격 **조건만** 적는다. 조건은 **셀 수 있어야** 한다 — "놓친 사례 3건"처럼 세는 주체가 없는 조건은 쓰지 않는다.

| 항목 | 승격 조건 |
|---|---|
| `review-code` 차원별 병렬 리뷰 (모양 후보: PStack `interrogate` — 적대자 병렬 + 메인 재실행 검증, ADR-016 D7에서 미룬 (a)안) | 리뷰 통과 후 머지된 diff에서 나온 `fix:` 커밋 **3건** (`git log --grep='^fix:'`) |
| `build-rules` | PR **100개+** 누적 후 (repo 첫날 실행 금지) |
| `security-scan` | 프로덕션 트래픽이 붙은 레포가 생겼을 때 |
| `oncall-agent` | 운영 알림·CI 권한을 받았을 때 |
| `review-{task}.json` 리포트 계약 | **3번째 레포**에서 순환 재검증이 실제로 일어난 뒤 |
| `references/testing-patterns.md` | 구현 세션이 테스트 셋업(픽스처·목·DB 준비)을 몰라 막힌 사례 **3회** — 회고 「막힌 지점」으로 센다 |
| `implementation-patterns.md` 7번째 패턴 | 같은 종류 지적이 `code-reviewer` 리뷰에서 **3회** 반복 (`harness-gaps`·재교정) |
| 세션 handoff 파일 규약 (강의 Harness Engineering 맥락 축) | 압축·`/clear` 뒤 사람이 같은 지시를 다시 한 사례 **3건** (`harness-gaps`·재지시 — 압축된 세션은 스스로 못 알아채니 사람의 재지시로 센다) |
| 다른 모델 교차 리뷰 (Codex 등) | `review-code` 행과 같은 계수 — 그때 차원별 병렬과 다른 모델 중 고른다 |
| `harness-score` Sanity 단계(죽은 코드 먼저) | 지도(`CODEBASE_MAP`)가 가리킨 경로가 죽은 코드였던 사례 **3건** (`harness-gaps`) |
| step `model` 기본값 승격 (기본 → opus. step별 `model` 필드는 이미 있다) | 같은 step이 판정에서 2번 이상 되돌려 보내진 사례 **3건** — 회고 「막힌 지점」으로 센다. 올리기 전에 step 분해부터 의심한다 |
| 운영 DB 가드 — Bash 밖 경로(MCP DB 도구·docker compose·설정 파일 Edit) | 이 경로로 운영 DB 에 붙은 사례 **1건** — 사고 1번이 곧 조건이다 |
| 조사 전 HEAD ↔ `origin/<base>` 비교 한 줄(`git rev-list --count HEAD..origin/<base>`가 0보다 크면 먼저 알린다) | 뒤처진 worktree에서 조사해 틀린 결론을 적은 사례 **3건** (`harness-gaps`·재교정). 2026-10-21 1건 |
| 레포 전용 검증 스킬 생성 — 앱을 사용자처럼 돌려 증거(스크린샷 · 출력)를 남기는 스킬을 레포마다 만든다 (출처: PStack `create-verification-skill`, ADR-016 D10) | `sdd-review` 「실제 동작」 축이 `확인 필요 — 미실행`으로 끝난 건 **3건** (`~/.claude/harness-data/phases/<레포>/*.json`의 `reviews[].issues`에서 「실제 동작」과 「미실행」이 같이 든 줄로 센다) |

> 지표 후보는 [`metric-candidates.md`](metric-candidates.md)로 옮겼다(ADR-074).
>
> **"3번부터."** 두 번까지는 우연이고 세 번째가 패턴이다.
>
> 세는 주체가 `harness-gaps`인 행은 `.claude/observations.md`의 `횟수` 칸이 근거다. **기억이 아니라 파일을 읽어서 센다.**
