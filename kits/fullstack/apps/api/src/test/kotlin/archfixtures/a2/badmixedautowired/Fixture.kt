package archfixtures.a2.badmixedautowired

import org.springframework.beans.factory.annotation.Autowired
import org.springframework.stereotype.Component

@Component
class FooDependency

// 같은 타입의 @Autowired 생성자 파라미터 옆에 본문 @Autowired lateinit var — 본문 쪽은 위반이다
@Component
class MixedAutowired(
    @Autowired private val first: FooDependency,
) {
    @Autowired
    lateinit var second: FooDependency
}
