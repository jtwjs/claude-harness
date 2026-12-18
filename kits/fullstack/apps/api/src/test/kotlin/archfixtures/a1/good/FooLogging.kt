package archfixtures.a1.good

import org.slf4j.LoggerFactory

class FooLogging {
    private val log = LoggerFactory.getLogger(javaClass)

    fun shout() = log.info("x")
}
