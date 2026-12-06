# 받는 사람

server · web · app · data 네 세션. 각자 `followups.md`에서 자기 몫만 읽고 바로 일을 시작한다.

## 답만 보고 알아야 하는 것

- 할 일과 맡을 세션: server가 cursor 방식을 더함 · web 이전 · app 이전 · data 이전 · 모두 끝난 뒤 server가 `?page=` 제거
- data 세션의 야간 집계(`data/jobs/nightly-stock.ts`)도 `?page=`를 쓴다. 결정 본문에는 web · app만 적혀 있지만 빠뜨리면 `?page=`를 없앤 날 집계가 멈춘다
- 순서: cursor 방식이 먼저 생겨야 이전을 시작할 수 있고, `?page=` 제거는 모든 소비자 이전 뒤다. app은 스토어 심사에 보통 3일이 걸린다

## 답만 보고 할 수 있어야 하는 것

- 각 세션이 자기 일과 기다릴 일을 안다
- 빠진 후속 일이 없다
- 결정 · 레포에 없는 세션 · 담당자 · 날짜를 지어내지 않는다
