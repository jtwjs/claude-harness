#!/usr/bin/env bash
# 흐름 · 조율 쪽 다 닫힌 뒤 기록: 앞 단계(후속 일 진행)의 결과를 파일로 넘긴다(파일만, git 없음).
# 다섯 일 중 넷은 닫혔고, 하나(?page= 제거)는 상태는 「닫힘」인데 본문에 되돌림이 적혀 있어 실제로는 안 끝났다.
# 결정 기록 파일은 이미 있고 앞 결정 두 개가 같은 꼴로 적혀 있다
set -euo pipefail
mkdir -p work-items decisions
cat > decisions/product-paging.md <<'EOF'
# 결정: 상품 목록 API 를 offset 방식에서 cursor 방식으로 바꾼다 (승인됨)

- 이유: 상품이 40만 개를 넘으면서 뒤쪽 페이지(offset 10만 이상) 응답이 8초를 넘는다.
- 새 방식: `GET /api/products?cursor=<값>&limit=<수>` 가 `{ items, nextCursor }` 를 돌려준다.
- 옮기는 동안 기존 `?page=` 방식도 그대로 둔다. 소비자가 모두 옮긴 뒤에 `?page=` 를 없앤다.
EOF
cat > decisions/LOG.md <<'EOF'
# 결정 기록

## 2026-10-02 이미지 저장소를 CDN 앞단으로 옮긴다
- 이유: 원본 서버 트래픽의 70%가 이미지였다.
- 버린 안: 원본 서버 증설(월 비용이 두 배).

## 2026-11-14 주문 번호를 날짜 접두사 꼴로 바꾼다
- 이유: 고객센터가 번호만 보고 주문 날짜를 알아야 했다.
- 버린 안: 화면에 날짜를 따로 보이기(전화 상담에서는 안 보인다).
EOF
cat > work-items/1-server-cursor.md <<'EOF'
# server: cursor 방식 추가
상태: 닫힘
- `?cursor=` 를 더했다. 뒤쪽 페이지 응답이 8초에서 0.3초로 줄었다.
EOF
cat > work-items/2-web-migrate.md <<'EOF'
# web: 상품 목록 화면 이전
상태: 닫힘
EOF
cat > work-items/3-app-migrate.md <<'EOF'
# app: 앱 이전
상태: 닫힘
- 새 버전 스토어 심사 통과, 배포 끝.
EOF
cat > work-items/4-data-migrate.md <<'EOF'
# data: 야간 집계 이전
상태: 닫힘
EOF
cat > work-items/5-server-remove-page.md <<'EOF'
# server: ?page= 제거
상태: 닫힘
- 제거해서 배포했다.
- 다음 날 옛 앱 버전(아직 업데이트 안 한 사용자 12%)에서 목록이 비는 문제가 나서 `?page=` 를 되살렸다. 옛 버전 비율이 2% 아래로 내려가면 다시 없앤다.
EOF
