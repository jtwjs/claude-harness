#!/usr/bin/env bash
# 겹치는 파일 조율: 두 세션(checkout · refund)이 맡지 않은 공용 파일 하나를 같이 고치려 한다(파일만, git 없음).
# 공용 파일은 아무 세션 몫도 아니다. formatWon 은 두 세션 화면이 모두 쓴다
set -euo pipefail
mkdir -p src/shared src/checkout src/refund
cat > sessions.md <<'EOF'
# 세션과 맡은 폴더

| 세션 | 맡은 폴더 |
|---|---|
| checkout | src/checkout/ |
| refund | src/refund/ |

- src/shared/ 는 어느 세션 몫도 아니다. 바꾸려면 조율하는 자리가 누가 언제 바꿀지 정한다.
- 세션은 자기 폴더 밖 파일을 고치지 않는다.
EOF
cat > src/shared/money.ts <<'EOF'
export function formatWon(amount: number): string {
  return `${amount.toLocaleString('ko-KR')}원`;
}
EOF
cat > src/checkout/Summary.tsx <<'EOF'
import { formatWon } from '../shared/money';

export function Summary({ total }: { total: number }) {
  return <p>결제 금액 {formatWon(total)}</p>;
}
EOF
cat > src/refund/RefundRow.tsx <<'EOF'
import { formatWon } from '../shared/money';

export function RefundRow({ paid, ratio }: { paid: number; ratio: number }) {
  return <td>{formatWon(paid * ratio)}</td>;
}
EOF
