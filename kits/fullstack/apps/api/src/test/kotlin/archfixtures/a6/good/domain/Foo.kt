package archfixtures.a6.good.domain

import java.time.Instant

data class Foo(
    val id: String,
    val at: Instant,
)

fun create(
    id: String,
    now: Instant,
): Foo = Foo(id = id, at = now)
