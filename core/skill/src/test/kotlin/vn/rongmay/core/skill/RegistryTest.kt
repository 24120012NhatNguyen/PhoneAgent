package vn.rongmay.core.skill

import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class RegistryTest {
    private val dice = SkillDefinition(
        "pet.roll_dice", mapOf("sides" to Parameter.Integer(2, 20)), emptyList(),
        Risk.PLAY, "in_nest", "earned",
        listOf(
            "Lượm, tung xúc xắc sáu mặt", "tung xuc xac 4 mat", "Lắc viên sáu mặt",
            "Roll xúc xắc 20 mặt", "Gieo một viên tám mặt", "Tung giúp tớ viên hai mặt",
            "Lắc xúc xắc 10 mặt đi", "Tung d12"
        ),
        listOf("Đừng tung xúc xắc", "Xúc xắc có mấy mặt?", "Hôm qua tớ tung được sáu"),
        Reactions("take_dice", "shake", "roll_once", "lower_ears", "put_away")
    )
    private val registry = SkillRegistry()
    private var state = ready.copy(conditions = setOf("in_nest", "earned"))
    private val gate = PolicyGate(registry) { _, _ -> state }
    private val json = """{"kind":"call","skill":"pet.roll_dice","version":1,"args":{"sides":6}}"""

    private fun registerDice(roll: (IntRange) -> Int) = registry.register(dice) { execution ->
        val sides = (execution.request.call.args.getValue("sides") as Argument.Integer).value
        Outcome.Succeeded(Evidence.Receipt(roll(1..sides).toString()), NextAction.VIEW)
    }

    @Test fun addRollRetryAndRemove() {
        var rolls = 0
        registerDice { range -> rolls++; range.last }
        assertFailsWith<IllegalArgumentException> { registerDice { error("Trùng") } }
        assertEquals(listOf(dice), registry.available(state))
        assertEquals("roll_once", registry.available(state).single().reactions.succeeded)
        for (sides in listOf(2, 6, 20)) {
            val input = Turn("t-$sides", "job-$sides", 1)
            val allow = assertIs<Allow>(gate.decideJson(input, json.replace(":6", ":$sides")))
            val result = gate.executor.execute(allow)
            assertEquals(Evidence.Receipt("$sides"), assertIs<Outcome.Succeeded>(result.outcome).evidence)
            assertEquals(result, gate.executor.execute(allow))
        }
        assertEquals(3, rolls)
        val stale = assertIs<Allow>(gate.decideJson(turn, json))
        assertTrue(registry.remove(dice.id))
        assertFalse(registry.remove(dice.id))
        assertTrue(registry.available(state).isEmpty())
        assertIs<Denied>(gate.decideJson(Turn("separate", "other", 1), json))
        registerDice { error("Không được gọi bản thay thế") }
        assertIs<Outcome.Failed>(gate.executor.execute(stale).outcome)
        assertEquals(3, rolls)
    }

    @Test fun rejectBadJsonAndForgedDefinitions() {
        registerDice { error("Không được tung") }
        val invalid = listOf(
            "", "{", " ".repeat(16385), json.replace("roll_dice", "unknown"),
            json.replace("version\":1", "version\":2"),
            json.replace("\"sides\":6", ""), json.replace(":6", ":0"), json.replace(":6", ":1"),
            json.replace(":6", ":21"), json.replace(":6", ":\"6\""),
            json.replace(":6", """:6,"confirmed":true"""), json.replace(":6", """:6,"extra":1"""),
            json.replace("\"args\"", """"confirmed":true,"args""""),
            json.replace("\"args\"", """"taskId":"x","args"""")
        )
        for (raw in invalid) assertIs<Denied>(gate.decideJson(turn, raw))
        val fake = definition(Risk.PLAY, dice.id, mapOf("sides" to Parameter.Integer(0, 99)))
        assertIs<Denied>(gate.decide(turn, IntentProposal.Call(fake, mapOf("sides" to Argument.Integer(0)))))
        for (text in dice.counterExamples) assertIs<Denied>(gate.decide(turn, IntentProposal.Chat(text)))
        assertIs<Denied>(gate.decide(turn, IntentProposal.Unsupported("Chưa hỗ trợ")))
        val ask = gate.decide(turn, IntentProposal.Clarify("sides", emptyList()))
        assertEquals("sides", assertIs<NeedClarification>(ask).missing)
    }

    @Test fun conditionsAndDisabledApplyToRegistryAndGate() {
        registerDice { error("Chưa mở khóa") }
        registry.register(definition(Risk.DISABLED)) { error("Đã tắt") }
        for (condition in listOf("in_nest", "earned")) {
            state = state.copy(conditions = setOf(condition))
            assertTrue(registry.available(state).isEmpty())
            assertIs<Denied>(gate.decideJson(turn, json))
        }
        assertIs<Denied>(gate.decide(turn, definition(Risk.PLAY).call()))
        assertTrue(registry.available(ready.copy(capable = false)).isEmpty())
    }
}
