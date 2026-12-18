package archfixtures.a2.badmixedvalue

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component

// 생성자 @Value String(생성자 주입) 옆에 본문 @Value String(필드 주입) — 본문 쪽은 위반이다
@Component
class MixedValue(
    @Value("\${foo.a}") private val a: String,
) {
    @Value("\${foo.b}")
    lateinit var b: String
}
