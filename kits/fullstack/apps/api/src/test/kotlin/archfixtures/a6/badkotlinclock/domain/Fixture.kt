@file:OptIn(kotlin.time.ExperimentalTime::class)

package archfixtures.a6.badkotlinclock.domain

import kotlin.time.Clock

// Kotlin 표준 시계도 현재 시각을 직접 읽는다 — 인자로 받아야 한다
fun stamp(): Long = Clock.System.now().toEpochMilliseconds()
