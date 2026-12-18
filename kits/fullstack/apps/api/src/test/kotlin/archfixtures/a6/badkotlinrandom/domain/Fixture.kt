package archfixtures.a6.badkotlinrandom.domain

import kotlin.random.Random

// Kotlin 표준 난수 — 같은 입력에 다른 결과가 나온다
fun pick(size: Int): Int = Random.nextInt(size)
