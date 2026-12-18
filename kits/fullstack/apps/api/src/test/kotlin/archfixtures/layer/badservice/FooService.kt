package archfixtures.layer.badservice

import org.springframework.http.HttpStatus
import org.springframework.web.server.ResponseStatusException

class FooService {
    fun fail(): Nothing = throw ResponseStatusException(HttpStatus.CONFLICT)
}
