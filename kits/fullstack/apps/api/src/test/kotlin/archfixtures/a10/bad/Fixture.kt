package archfixtures.a10.bad

class FooPaidClient {
    fun charge(amount: Long): Long = amount
}

class FooPaidGateway(
    private val client: FooPaidClient,
) {
    fun charge(amount: Long): Long = client.charge(amount)
}

// 게이트웨이를 건너뛰고 유료 클라이언트를 바로 부른다
class FooService(
    private val client: FooPaidClient,
) {
    fun checkout(amount: Long): Long = client.charge(amount)
}
