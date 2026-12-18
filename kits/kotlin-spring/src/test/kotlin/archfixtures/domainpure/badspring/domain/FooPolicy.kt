package archfixtures.domainpure.badspring.domain

import org.springframework.util.Assert

class FooPolicy {
    fun check(x: Int) = Assert.isTrue(x > 0, "x must be positive")
}
