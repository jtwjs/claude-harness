package archfixtures.a2.bad

import org.springframework.beans.factory.annotation.Autowired
import org.springframework.stereotype.Component

@Component
class FooDependency

@Component
class FooUser {
    @Autowired
    lateinit var dependency: FooDependency
}
