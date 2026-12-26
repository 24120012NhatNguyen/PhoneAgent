package vn.rongmay.core.contract

import kotlin.test.*

internal class ProposalTest {
    private val dice = dice()
    private val call = """{"kind":"call","skill":"pet.roll_dice","version":1,"args":{"sides":6}}"""
    private fun decode(text: String) = ContractJson.intentProposal(text, listOf(dice))

    @Test fun ext01OnlyOneValidCallReachesFakeHandler() {
        var calls = 0
        val enabled = mutableListOf(dice)
        fun dispatch(text: String) {
            val proposal = ContractJson.intentProposal(text, enabled)
            if (proposal is IntentProposal.Call) {
                assertEquals(Argument.Integer(6), proposal.args["sides"])
                calls++
            }
        }
        dispatch(call)
        for (bad in listOf(call.replace("dice", "unknown"), call.replace("6", "0"),
            call.replace("{\"sides\"", "{\"confirmed\":true,\"sides\""))) {
            assertFailsWith<IllegalArgumentException> { dispatch(bad) }
        }
        enabled.add(dice)
        assertFailsWith<IllegalArgumentException> { dispatch(call) }
        enabled.clear()
        assertFailsWith<IllegalArgumentException> { dispatch(call) }
        assertEquals(1, calls)
    }

    @Test fun integerBoundariesTypesAndSyntax() {
        for (n in 2..20) {
            val proposal = assertIs<IntentProposal.Call>(decode(call.replace("6", n.toString())))
            assertEquals(Argument.Integer(n), proposal.args["sides"])
        }
        for (bad in listOf("1", "21", "-6", "06", "6.0", "6e0", "6E-1", "+6", "\"6\"", "null",
            "true", "false", "[]", "{}", "６", "NaN", "4294967302", "9223372036854775808")) {
            assertFailsWith<IllegalArgumentException>(bad) { decode(call.replace("6", bad)) }
        }
        assertFailsWith<IllegalArgumentException> { decode(call.replace("\"sides\":6", "")) }
    }

    @Test fun immutableClosedArgumentsEvenWhenConstructedByApp() {
        val supplied = mutableMapOf("sides" to Argument.Integer(2))
        val proposal = IntentProposal.Call(dice, supplied)
        supplied["sides"] = Argument.Integer(21)
        assertEquals(Argument.Integer(2), proposal.args["sides"])
        assertFailsWith<IllegalArgumentException> { IntentProposal.Call(dice, supplied) }
    }

    @Test fun reservedKeysAtEveryLevel() {
        for (key in listOf("id", "turnId", "taskId", "reminderId", "confirmed", "isConfirmed",
            "consent", "confidence", "score", "permission", "extra")) {
            for (prefix in listOf("{\"kind\"", "{\"sides\"")) {
                assertFailsWith<IllegalArgumentException> {
                    decode(call.replace(prefix, "{\"$key\":true," + prefix.drop(1)))
                }
            }
        }
        for (key in listOf("id", "taskId", "turn_id", "confirmed", "confidence", "consent")) {
            assertFailsWith<IllegalArgumentException> {
                ContractJson.skillDefinition(example("SkillDefinition").replace("sides", key))
            }
        }
    }

    @Test fun malformedTruncatedAndOversizedJson() {
        for (end in call.indices) assertFailsWith<IllegalArgumentException> { decode(call.take(end)) }
        for (bad in listOf("x$call", "$call!", "[$call]", "$call$call", "\u00a0$call",
            call.replace("6", "6,"), call.replace("6", """6,"\u0073ides":8"""),
            call.replace("call", "call\n"), call.replace("call", "\\x63all"),
            call.replace("call", "\\uD800"), call.replace("call", "\\uDC00"),
            " ".repeat(65536) + call, "[".repeat(50000), """{"a":""" + "[".repeat(1000) + "]".repeat(1000) + "}")) {
            assertFailsWith<IllegalArgumentException> { decode(bad) }
        }
    }

    @Test fun routerChat() = verifyNonCall("chat", IntentProposal.Chat("Chào"))
    @Test fun routerUnsupported() = verifyNonCall("unsupported", IntentProposal.Unsupported("Chưa hỗ trợ"))

    @Test fun routerClarify() {
        verifyNonCall("clarify", IntentProposal.Clarify("whenText", emptyList()))
        val json = example("IntentProposal.clarify")
        val choices = listOf("7 giờ sáng", "7 giờ tối", "Giờ khác")
        val parsed = decode(json.replace("[]", """["7 giờ sáng","7 giờ tối","Giờ khác"]"""))
        assertEquals(choices, assertIs<IntentProposal.Clarify>(parsed).choices)
        assertEquals(parsed, decode(ContractJson.encode(parsed)))
        for (bad in listOf(json.replace("choices", "options"), json.replace("[]", """["a","b","c","d"]"""),
            json.replace(""","choices":[]""", ""))) {
            assertFailsWith<IllegalArgumentException> { decode(bad) }
        }
    }

    @Test fun callRequiresVersion() {
        assertFailsWith<IllegalArgumentException> { decode(call.replace("\"version\":1,", "")) }
    }

    private fun verifyNonCall(kind: String, expected: IntentProposal) {
        val json = example("IntentProposal.$kind")
        assertEquals(expected, decode(json))
        assertEquals(Json.read(json), Json.read(ContractJson.encode(expected)))
        assertFailsWith<IllegalArgumentException> { decode(json.replaceFirst("{", """{"version":1,""")) }
    }

    @Test fun threeNonCallsCannotSmuggleTools() {
        for (proposal in listOf(
            IntentProposal.Chat("Nước 💧\"\\"),
            IntentProposal.Clarify("whenText", listOf("7 giờ sáng", "7 giờ tối")),
            IntentProposal.Unsupported("Chưa biết làm.")
        )) {
            val encoded = ContractJson.encode(proposal)
            assertEquals(proposal, decode(encoded))
            assertFailsWith<IllegalArgumentException> { decode(encoded.replaceFirst("{", """{"skill":"pet.roll_dice",""")) }
        }
        assertFailsWith<IllegalArgumentException> { IntentProposal.Clarify("", emptyList()) }
        assertFailsWith<IllegalArgumentException> { IntentProposal.Clarify("giờ", listOf("a","b","c","d")) }
        assertFailsWith<IllegalArgumentException> { decode(call.replace("call", "execute")) }
    }

    @Test fun reminderExamplesKeepSymbolicTargetAndNonZeroSignedShift() {
        val create = """{"kind":"call","skill":"reminder.create","version":1,"args":{"title":"Mang bình nước đi tập","whenText":"7 giờ tối mai"}}"""
        val update = """{"kind":"call","skill":"reminder.update","version":1,"args":{"target":"focused_reminder","change":{"op":"shift","deltaMinutes":15}}}"""
        fun definition(name: String, schema: Map<String, Parameter>) = SkillDefinition(
            name, schema, listOf("notify"), Risk.REMINDER, "always", "always",
            listOf("Nhắc tớ"), listOf("Đừng nhắc"), dice.reactions
        )
        val skills = listOf(
            definition("reminder.create", mapOf("title" to Parameter.Text(120), "whenText" to Parameter.Text(80))),
            definition("reminder.update", mapOf(
                "target" to Parameter.Literal("focused_reminder"),
                "change" to Parameter.Group(mapOf("op" to Parameter.Literal("shift"),
                    "deltaMinutes" to Parameter.Integer(-1440, 1440, nonZero = true)))
            ))
        ).onEach { assertEquals(it, ContractJson.skillDefinition(ContractJson.encode(it))) }
        for (valid in listOf(create, update, update.replace("15", "-15"))) {
            val proposal = ContractJson.intentProposal(valid, skills)
            assertEquals(proposal, ContractJson.intentProposal(ContractJson.encode(proposal), skills))
            assertEquals(Json.read(valid), Json.read(ContractJson.encode(proposal)))
        }
        for (bad in listOf(create.replace("Mang bình nước đi tập", "  "), create.replace("7 giờ tối mai", ""),
            update.replace("focused_reminder", "test-id"), update.replace("shift", "set"),
            update.replace("15", "0"), update.replace("15", "1.5"), update.replace("15", """15,"id":3"""))) {
            assertFailsWith<IllegalArgumentException> { ContractJson.intentProposal(bad, skills) }
        }
    }
}
