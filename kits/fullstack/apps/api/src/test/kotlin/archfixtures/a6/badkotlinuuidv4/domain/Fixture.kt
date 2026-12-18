@file:OptIn(kotlin.uuid.ExperimentalUuidApi::class)

package archfixtures.a6.badkotlinuuidv4.domain

import kotlin.uuid.Uuid

// random() 과 같은 난수 v4 UUID — ID 는 인자로 받아야 한다
fun newId(): String = Uuid.generateV4().toString()
