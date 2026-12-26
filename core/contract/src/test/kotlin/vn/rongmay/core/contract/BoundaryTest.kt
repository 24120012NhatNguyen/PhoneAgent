package vn.rongmay.core.contract

import java.time.Instant
import java.time.ZoneId
import kotlin.test.*

internal class BoundaryTest {
    @Test fun parserLimitsCountTheRootAndIncludeWhitespace() {
        fun nested(depth: Int) = """{"a":""" + "[".repeat(depth - 1) + "]".repeat(depth - 1) + "}"
        Json.read(nested(16))
        assertFailsWith<IllegalArgumentException> { Json.read(nested(17)) }
        val maximum = "{}".padEnd(16_384)
        Json.read(maximum)
        assertFailsWith<IllegalArgumentException> { Json.read(maximum + " ") }
        assertFailsWith<IllegalArgumentException> { ContractJson.encode(IntentProposal.Chat("\\".repeat(9000) + "a")) }
    }

    @Test fun noLossOnEscapesAndUnicode() {
        val source = """{"text":"\uD83D\uDCA7\/\n\t\r\b\f\u0000\\\""}"""
        val expected = "💧/\n\t\r\b\u000c\u0000\\\""
        assertEquals(expected, Json.read(source)["text"])
        assertEquals(expected, Json.read(Json.write(mapOf("text" to expected)))["text"])
        for (bad in listOf("\\u000", "\\u０００１", "\\uD800", "\\udc00", "\\", "\u0000", "\n", "\uDC00")) {
            assertFailsWith<IllegalArgumentException> { Json.read("""{"text":"$bad"}""") }
        }
    }

    @Test fun longInvalidSkillIdIsRejectedWithoutRecursion() {
        val source = example("SkillDefinition").replace("pet.roll_dice", "a.".repeat(6000))
        assertFailsWith<IllegalArgumentException> { ContractJson.skillDefinition(source) }
    }

    @Test fun snapshotRoundTripAtInstantLimits() {
        for (instant in listOf(Instant.MIN, Instant.MAX, Instant.ofEpochSecond(-1, 123456789))) {
            val snapshot = ClockSnapshot(instant, ZoneId.of("UTC"), Long.MAX_VALUE)
            assertEquals(snapshot, ContractJson.appClock(ContractJson.encode(snapshot)))
        }
    }

    @Test fun nestedSchemasAndArgumentsAreSnapshots() {
        val fields = mutableMapOf<String, Parameter>("steps" to Parameter.Integer(1, 3))
        val group = Parameter.Group(fields)
        fields.clear()
        assertEquals(setOf("steps"), group.fields.keys)
        val inputs = mutableMapOf<String, Argument>("steps" to Argument.Integer(2))
        val args = Argument.Group(inputs)
        inputs.clear()
        assertEquals(Argument.Integer(2), args.fields["steps"])
        assertFailsWith<UnsupportedOperationException> { (args.fields as MutableMap).clear() }
    }

    @Test fun unknownOutcomeCannotRetryAndRunningMayOfferStop() {
        val unknown = ContractJson.encode(SkillResult("turn", "task", 1, Outcome.Unknown))
        assertFailsWith<IllegalArgumentException> {
            ContractJson.skillResult(unknown.replace("reconcile", "retry"))
        }
        val running = unknown.replace("unknown", "running").replace("reconcile", "stop")
        assertEquals(NextAction.STOP, ContractJson.skillResult(running).outcome.nextAction)
    }

    @Test fun noPropAndNoExtraNestedFields() {
        val cue = ContractJson.petCue(example("PetCue")).copy(prop = null)
        assertEquals(cue, ContractJson.petCue(ContractJson.encode(cue)))
        assertFailsWith<IllegalArgumentException> {
            ContractJson.surfaceState(example("SurfaceState").replace("\"left\"", "\"x\":1,\"left\""))
        }
        assertFailsWith<IllegalArgumentException> {
            ContractJson.skillDefinition(example("SkillDefinition").replace("\"max\"", "\"extra\":1,\"max\""))
        }
    }
}

internal class TextTest {
    private val reminder = SkillDefinition("reminder.create", mapOf(
        "title" to Parameter.Text(120), "whenText" to Parameter.Text(80)
    ), listOf("notify"), Risk.REMINDER, "always", "always", listOf("Nhắc"), emptyList(), dice().reactions)

    private fun parseTitle(title: String) = ContractJson.intentProposal(
        """{"kind":"call","skill":"reminder.create","version":1,"args":{"title":"$title","whenText":"7 giờ tối mai"}}""",
        listOf(reminder)
    )

    @Test fun controlsAreForbiddenEvenInsideVisibleText() {
        for (code in (0..31) + (127..159)) {
            val escape = "\\u" + code.toString(16).padStart(4, '0')
            assertFailsWith<IllegalArgumentException> { parseTitle(escape) }
            assertFailsWith<IllegalArgumentException> { parseTitle("A" + code.toChar()) }
            assertFailsWith<IllegalArgumentException> { IntentProposal.Chat("A" + code.toChar()) }
        }
    }

    @Test fun receiptAndBothIdsRejectControlsIndependently() {
        val result = SkillResult("turn", "task", 1, Outcome.Succeeded(Evidence.Receipt("ref"), NextAction.VIEW))
        for (field in listOf("turn", "task", "ref")) {
            val json = ContractJson.encode(result).replace("\"$field\"", "\"\\u001b[31m\"")
            assertFailsWith<IllegalArgumentException> { ContractJson.skillResult(json) }
        }
    }

    @Test fun invisibleTextIsNotATitle() {
        for (text in listOf(
            "\u200b", "\ufeff", " \u200d\u00a0", "\u0301", "\ufe0f", "\uDB40\uDD00",
            "\u2800", "\u115f", "\u1160", "\u3164", "\uffa0"
        )) {
            assertFailsWith<IllegalArgumentException> { parseTitle(text) }
            assertFailsWith<IllegalArgumentException> { Evidence.Receipt(text) }
        }
    }

    @Test fun visibleTextPreservesJoinersAndCombiningMarks() {
        for (text in listOf("👩‍🚀", "Lu\u031Bo\u031B\u0323m", "💧")) {
            val proposal = assertIs<IntentProposal.Call>(parseTitle(text))
            assertEquals(Argument.Text(text), proposal.args["title"])
            assertEquals(proposal, ContractJson.intentProposal(ContractJson.encode(proposal), listOf(reminder)))
        }
    }
}
