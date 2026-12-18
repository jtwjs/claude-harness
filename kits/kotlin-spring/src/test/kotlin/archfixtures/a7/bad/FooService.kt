package archfixtures.a7.bad

import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional

@Service
class FooService {
    fun run() = save()

    @Transactional
    private fun save() = Unit
}
