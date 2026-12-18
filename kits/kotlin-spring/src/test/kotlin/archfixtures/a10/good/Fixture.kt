package archfixtures.a10.good

import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Configuration

class FooPaidClient {
    fun charge(amount: Long): Long = amount
}

class FooPaidGateway(
    private val client: FooPaidClient,
) {
    fun charge(amount: Long): Long = client.charge(amount)
}

class FooService(
    private val gateway: FooPaidGateway,
) {
    fun checkout(amount: Long): Long = gateway.charge(amount)
}

// 유료 클라이언트를 붙이는 평범한 방식들 — 위반이 아니다
// 1) 설정 클래스가 빈을 만든다
@Configuration
class PaidConfig {
    @Bean
    fun fooPaidClient(): FooPaidClient = FooPaidClient()
}

// 2) 인터페이스와 구현(구현 이름도 PaidClient 로 끝난다)
interface BarPaidClient {
    fun charge(amount: Long): Long
}

class HttpBarPaidClient : BarPaidClient {
    override fun charge(amount: Long): Long = amount
}

// 3) 게이트웨이 안의 익명 객체(바이트코드로는 BarPaidGateway$chargeLater$1 같은 별도 클래스)
class BarPaidGateway(
    private val client: BarPaidClient,
) {
    fun chargeLater(amount: Long): Runnable =
        object : Runnable {
            override fun run() {
                client.charge(amount)
            }
        }
}

// 4) 흔한 *Impl 이름 — 인터페이스가 PaidClient · PaidGateway 로 끝나면 구현도 그쪽이다
interface BazPaidClient {
    fun charge(amount: Long): Long
}

class BazPaidClientImpl : BazPaidClient {
    override fun charge(amount: Long): Long = amount
}

interface BazPaidGateway {
    fun charge(amount: Long): Long
}

class BazPaidGatewayImpl(
    private val client: BazPaidClient,
) : BazPaidGateway {
    override fun charge(amount: Long): Long = client.charge(amount)
}
