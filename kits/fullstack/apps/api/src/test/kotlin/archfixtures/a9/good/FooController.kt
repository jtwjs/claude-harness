package archfixtures.a9.good

import io.swagger.v3.oas.annotations.Operation
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RestController

@RestController
class FooController {
    @Operation(summary = "조회")
    @GetMapping("/foo")
    fun get(): String = "x"

    @Operation(summary = "작성")
    @PostMapping("/foo")
    fun create(): String = "x"

    // 핸들러가 아닌 public 메서드는 대상이 아니다
    fun helper(): String = "x"
}
