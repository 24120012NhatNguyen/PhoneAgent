package vn.rongmay.core.skill

import vn.rongmay.core.contract.*

internal fun definition(
    risk: Risk,
    id: String = "test.action",
    schema: Map<String, Parameter> = if (risk == Risk.TIMER) {
        mapOf("durationSeconds" to Parameter.Integer(0, 3600))
    } else emptyMap(),
    permissions: List<String> = listOf("read", "write"),
    visibility: String = "always",
    unlock: String = "always"
) = SkillDefinition(
    id, schema, permissions, risk, visibility, unlock, listOf("Thử"), emptyList(),
    Reactions("start", "running", "done", "failed", "cancelled")
)

internal val turn = Turn("turn-1", "task-1", 1)
internal val voice = turn.copy(sessionId = "session")
internal val target = Target("item", 3, "19 giờ → 19 giờ 15, ngày 26/12")
internal val timer = TimerPlan(90, repeating = false, local = true, canNotify = true, precise = true, activeCount = 0)
internal val ready = DeviceState(
    locked = false, permissions = setOf("read", "write"), revision = 1,
    capable = true, command = true, listeningSessionId = "session",
    privateScreen = true, timer = timer, target = target
)
internal val success = Outcome.Succeeded(Evidence.Receipt("ok"), NextAction.VIEW)
internal fun SkillDefinition.call(seconds: Int = 90) = IntentProposal.Call(
    this, if ("durationSeconds" in schema) mapOf("durationSeconds" to Argument.Integer(seconds)) else emptyMap()
)

internal class Fixture(val skill: SkillDefinition, handler: (Execution) -> Outcome = { success }) {
    var state = ready
    val registry = SkillRegistry()
    val gate = PolicyGate(registry) { _, _ -> state }
    val executor = gate.executor
    val calls = mutableListOf<Request>()

    init {
        registry.register(skill) {
            calls += it.request
            handler(it)
        }
    }

    fun decide(input: Turn = turn) = gate.decide(input, skill.call())
}
