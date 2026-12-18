@file:OptIn(kotlin.uuid.ExperimentalUuidApi::class)

package archfixtures.a6.badkotlinuuidv7.domain

import kotlin.uuid.Uuid

// v7 은 현재 시각과 난수를 함께 읽는다 — ID 는 인자로 받아야 한다
fun newId(): String = Uuid.generateV7().toString()
