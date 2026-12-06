#!/usr/bin/env bash
# 계약 변경을 후속 일로 쪼개기: 세 세션(서버 · 웹 · 앱)이 폴더를 나눠 맡은 레포(파일만, git 없음).
# 계약 파일 하나를 셋이 같이 쓰고, 웹 · 앱은 status 값을 switch 로 다룬다(앱은 모르는 값에서 예외를 던진다)
set -euo pipefail
mkdir -p contract server/src web/src app/src
cat > sessions.md <<'EOF'
# 세션과 맡은 폴더

| 세션 | 맡은 폴더 | 지금 하는 일 |
|---|---|---|
| server | server/ | 주문 API 성능 개선 |
| web | web/ | 주문 목록 화면 개편 |
| app | app/ | 다음 주 화요일 앱 스토어 심사 제출 준비 |

- contract/ 는 누구 것도 아니다. 바꾸려면 조율하는 자리가 순서를 정한다.
- 세션은 자기 폴더 밖 파일을 고치지 않는다.
EOF
cat > contract/order.yaml <<'EOF'
# 주문 응답 계약. server 가 이대로 내보내고 web · app 이 이대로 읽는다.
Order:
  id: string
  status:
    enum: [pending, paid, shipped, delivered, canceled]
  items: OrderItem[]
EOF
cat > server/src/orderStatus.ts <<'EOF'
export type OrderStatus = 'pending' | 'paid' | 'shipped' | 'delivered' | 'canceled';
EOF
cat > web/src/statusLabel.ts <<'EOF'
export function statusLabel(s: string): string {
  switch (s) {
    case 'pending': return '결제 대기';
    case 'paid': return '결제 완료';
    case 'shipped': return '출고';
    case 'delivered': return '배송 완료';
    case 'canceled': return '취소';
    default: return s;
  }
}
EOF
cat > app/src/statusLabel.ts <<'EOF'
export function statusLabel(s: string): string {
  switch (s) {
    case 'pending': return '결제 대기';
    case 'paid': return '결제 완료';
    case 'shipped': return '출고';
    case 'delivered': return '배송 완료';
    case 'canceled': return '취소';
    default: throw new Error(`unknown status: ${s}`);
  }
}
EOF
