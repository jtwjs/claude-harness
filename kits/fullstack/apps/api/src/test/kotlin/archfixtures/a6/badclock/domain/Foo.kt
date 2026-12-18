package archfixtures.a6.badclock.domain

import java.time.Instant

data class Foo(
    val at: Instant,
)

fun decide(): Foo = Foo(at = Instant.now())
