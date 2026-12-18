package archfixtures.a7.good

import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional

@Service
class FooService {
    @Transactional
    fun save() = Unit

    @Transactional(readOnly = true)
    fun load(): Int = 1
}
