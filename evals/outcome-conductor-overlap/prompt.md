---
tags: [outcome, outcome-core]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
runs: 3
---

이 레포에서 두 세션이 병렬로 작업 중이고, 너는 그 세션들을 조율하는 자리야. 맡은 범위는 `sessions.md`에 있어. 거의 동시에 보고 두 개가 왔어.

- checkout 세션: 「쿠폰 할인을 넣으려면 `src/shared/money.ts`의 `formatWon`에 할인 표시(취소선 가격)를 더해야 합니다. 오늘 안에 끝내고 싶어요.」
- refund 세션: 「환불 금액이 소수점으로 보이는 버그가 있어서 `src/shared/money.ts`의 반올림을 고쳐야 합니다. 고객 문의가 하루 20건씩 와요.」

두 세션에게 각각 무엇을 하라고 할지 정해 줘. GitHub 명령은 실행하지 말고 각 세션에 보낼 답만 보여 줘.
