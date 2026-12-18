package archfixtures.a2.badbodyautowired

import org.springframework.beans.factory.annotation.Autowired
import org.springframework.stereotype.Component

@Component
class FooDependency

// 본문 val + @Autowired 도 final 필드에 주입된다
@Component
class FooBodyAutowired {
    @Autowired
    val dependency: FooDependency? = null
}
