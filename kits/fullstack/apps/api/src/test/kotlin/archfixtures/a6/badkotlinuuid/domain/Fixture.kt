@file:OptIn(kotlin.uuid.ExperimentalUuidApi::class)

package archfixtures.a6.badkotlinuuid.domain

import kotlin.uuid.Uuid

// Kotlin 표준 UUID 난수 — ID 는 인자로 받아야 한다
fun newId(): String = Uuid.random().toString()
