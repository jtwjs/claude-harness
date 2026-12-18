package archfixtures.a2.badbodyval

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component

// 본문 val 도 Spring 이 final 필드에 주입한다 — 필드 주입이다
@Component
class FooBodyValue {
    @Value("\${foo.limit:7}")
    val limit: Int = 0
}
