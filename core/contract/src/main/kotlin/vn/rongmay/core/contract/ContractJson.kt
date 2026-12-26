package vn.rongmay.core.contract

import java.time.DateTimeException
import java.time.Instant
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter

// Mỗi trường được lấy đúng một lần. Còn dư ở bất kỳ cấp nào đều là lỗi.
private class Fields(source: Obj) {
    private val remaining = source.toMutableMap()
    fun take(name: String): Any = requireNotNull(remaining.remove(name)) { "Thiếu trường $name" }
    fun string(name: String): String = take(name).asString()
    fun optional(name: String): Any? = remaining.remove(name)
    fun int(name: String): Int = take(name).asInt()
    fun long(name: String): Long = requireNotNull(take(name) as? Long)
    fun bool(name: String): Boolean = requireNotNull(take(name) as? Boolean)
    fun flag(name: String): Boolean = if (name in remaining) bool(name) else false
    fun obj(name: String): Obj = take(name).asObject()
    fun strings(name: String): List<String> =
        requireNotNull(take(name) as? List<*>).map { requireNotNull(it as? String) }
    inline fun <reified T : Enum<T>> enum(name: String): T {
        val value = string(name)
        return requireNotNull(enumValues<T>().singleOrNull { it.name.lowercase() == value })
    }
    fun finish() = require(remaining.isEmpty()) { "Có trường ngoài hợp đồng" }
}

private inline fun <T> Obj.parse(block: Fields.() -> T): T {
    val fields = Fields(this)
    return fields.block().also { fields.finish() }
}

private inline fun <T> read(json: String, block: Fields.() -> T): T = Json.read(json).parse {
    require(int("version") == 1)
    block()
}

private fun parameters(schema: Obj): Map<String, Parameter> = schema.mapValues { (_, raw) ->
    raw.asObject().parse {
        val optional = flag("optional")
        when (string("type")) {
            "text" -> Parameter.Text(int("maxLength"), optional)
            "literal" -> Parameter.Literal(string("value"), optional)
            "choice" -> Parameter.Choice(strings("values"), optional)
            "integer" -> Parameter.Integer(int("min"), int("max"), flag("nonZero"), optional)
            "group" -> Parameter.Group(parameters(obj("fields")), optional)
            "variant" -> Parameter.Variant(
                string("tag"), obj("cases").mapValues { parameters(it.value.asObject()) }, optional
            )
            else -> throw IllegalArgumentException("Kiểu tham số lạ")
        }
    }
}

private fun arguments(args: Obj): Map<String, Argument> = args.mapValues { (_, raw) ->
    when (raw) {
        is String -> Argument.Text(raw)
        is Long -> Argument.Integer(raw.asInt())
        else -> Argument.Group(arguments(raw.asObject()))
    }
}

private fun evidence(source: Obj): Evidence = source.parse {
    when (string("event")) {
        "reminder.scheduled" -> Evidence.Scheduled(
            dateTime { OffsetDateTime.parse(string("triggerAt")) }, enum("precision")
        )
        "receipt" -> Evidence.Receipt(string("reference"))
        else -> throw IllegalArgumentException("Loại bằng chứng lạ")
    }
}

private inline fun <T> dateTime(parse: () -> T): T = try {
    parse()
} catch (_: DateTimeException) {
    // Không đưa nội dung đầu vào vào thông báo lỗi.
    throw IllegalArgumentException("Ngày giờ hoặc múi giờ không hợp lệ")
}

public object ContractJson {
    public fun encode(value: Contract): String {
        val fields = value.fields()
        return Json.write(if (value is VersionedContract) mapOf("version" to value.version) + fields else fields)
    }

    public fun skillDefinition(json: String): SkillDefinition = read(json) {
        SkillDefinition(
            string("id"), parameters(obj("schema")), strings("permissions"), enum("risk"),
            string("visibility"), string("unlock"), strings("examples"), strings("counterExamples"),
            obj("reactions").parse {
                Reactions(string("start"), string("running"), string("succeeded"),
                    string("failed"), string("cancelled"))
            }
        )
    }

    public fun intentProposal(json: String, enabled: Collection<SkillDefinition>): IntentProposal = Json.read(json).parse {
        when (string("kind")) {
            "call" -> {
                val id = string("skill")
                val skill = requireNotNull(enabled.singleOrNull { it.id == id }) { "Kỹ năng lạ hoặc trùng" }
                require(int("version") == skill.version)
                IntentProposal.Call(skill, arguments(obj("args")))
            }
            "chat" -> IntentProposal.Chat(string("text"))
            "clarify" -> IntentProposal.Clarify(string("missing"), strings("choices"))
            "unsupported" -> IntentProposal.Unsupported(string("reason"))
            else -> throw IllegalArgumentException("Loại đề xuất lạ")
        }
    }

    public fun skillResult(json: String): SkillResult = read(json) {
        val next = enum<NextAction>("nextAction")
        val outcome = when (string("status")) {
            "needs_input" -> Outcome.NeedsInput(string("question"), string("draft"))
            "needs_consent" -> Outcome.NeedsConsent(string("question"), string("draft"))
            "running" -> Outcome.Running(canStop = next == NextAction.STOP)
            "succeeded" -> Outcome.Succeeded(evidence(obj("evidence")), next)
            "handed_off" -> Outcome.HandedOff(string("destination"))
            "failed" -> Outcome.Failed(string("reason"))
            "cancelled" -> Outcome.Cancelled
            "unknown" -> Outcome.Unknown
            else -> throw IllegalArgumentException("Trạng thái lạ")
        }
        require(next == outcome.nextAction)
        SkillResult(string("turnId"), string("taskId"), long("revision"), outcome)
    }

    public fun petCue(json: String): PetCue = read(json) {
        PetCue(string("signal"), string("emotion"), optional("prop")?.asString(),
            enum("priority"), enum("interrupt"))
    }

    public fun surfaceState(json: String): SurfaceState = read(json) {
        SurfaceState(
            enum("surface"), bool("locked"), bool("visible"),
            obj("safeArea").parse { SafeArea(int("left"), int("top"), int("right"), int("bottom")) },
            bool("reduceMotion"), enum("mode")
        )
    }

    public fun appClock(json: String): ClockSnapshot = read(json) {
        dateTime {
            val text = string("instant")
            val parsed = DateTimeFormatter.ISO_INSTANT.parse(text)
            // ISO_INSTANT tự sửa 24 giờ và giây nhuận. Không đổi giờ ngầm ở ranh giới.
            require(!text.contains("T24:", ignoreCase = true) && !parsed.query(DateTimeFormatter.parsedLeapSecond()))
            ClockSnapshot(Instant.from(parsed), ZoneId.of(string("zone")), long("monotonicMillis"))
        }
    }
}
