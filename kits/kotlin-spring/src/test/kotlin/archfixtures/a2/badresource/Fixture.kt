package archfixtures.a2.badresource

import jakarta.annotation.Resource
import org.springframework.stereotype.Component

@Component
class FooDependency

@Component
class FooResourceUser {
    @Resource
    lateinit var dependency: FooDependency
}
