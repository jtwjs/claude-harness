package archfixtures.a6.baduuid.domain

import java.util.UUID

data class Foo(
    val id: String,
)

fun create(): Foo = Foo(id = UUID.randomUUID().toString())
