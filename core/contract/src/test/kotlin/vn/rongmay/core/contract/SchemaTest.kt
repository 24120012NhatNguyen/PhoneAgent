package vn.rongmay.core.contract

import kotlin.test.*

internal class SchemaTest {
    private fun definition(id: String, schema: String, risk: String): SkillDefinition {
        val source = Json.read(example("SkillDefinition")) +
            mapOf("id" to id, "schema" to Json.read(schema), "risk" to risk)
        val skill = ContractJson.skillDefinition(Json.write(source))
        val encoded = ContractJson.encode(skill)
        assertEquals(source, Json.read(encoded))
        assertEquals(skill, ContractJson.skillDefinition(encoded))
        return skill
    }

    private fun verifyCalls(skill: SkillDefinition, valid: List<String>, invalid: List<String>) {
        fun call(args: String) = """{"kind":"call","skill":"${skill.id}","version":1,"args":$args}"""
        fun decode(json: String) = ContractJson.intentProposal(json, listOf(skill))
        for (args in valid) {
            val json = call(args)
            val proposal = assertIs<IntentProposal.Call>(decode(json))
            val encoded = ContractJson.encode(proposal)
            assertEquals(Json.read(json), Json.read(encoded))
            assertEquals(proposal, decode(encoded))
        }
        for (args in invalid) assertFailsWith<IllegalArgumentException>(args) { decode(call(args)) }
    }

    @Test fun petPerformsOnlyListedMoves() {
        val skill = definition("pet.perform", """{"move":{"type":"choice","values":["fire","roll"]}}""", "play")
        verifyCalls(skill,
            listOf("""{"move":"fire"}""", """{"move":"roll"}"""),
            listOf("{}", """{"move":"fly"}""", """{"move":"Fire"}""", """{"move":1}"""))
    }

    @Test fun timerLabelCanBeOmittedButCannotBeNull() {
        val skill = definition("timer.start", """{
            "durationSeconds":{"type":"integer","min":1,"max":900},
            "label":{"type":"text","maxLength":8,"optional":true}
        }""", "timer")
        verifyCalls(skill,
            listOf("""{"durationSeconds":60}""", """{"durationSeconds":60,"label":"Pha trà"}"""),
            listOf("""{"durationSeconds":60,"label":null}""", """{"durationSeconds":60,"label":""}""",
                """{"durationSeconds":60,"label":"123456789"}""", """{"durationSeconds":60,"other":1}""",
                """{"label":"Pha trà"}""", """{"durationSeconds":60,"label":7}"""))
    }

    @Test fun reminderChangeRequiresExactlyTheFieldsForItsOperation() {
        val skill = definition("reminder.update", """{
            "target":{"type":"literal","value":"focused_reminder"},
            "change":{"type":"variant","tag":"op","cases":{
                "shift":{"deltaMinutes":{"type":"integer","min":-1440,"max":1440,"nonZero":true}},
                "set":{"whenText":{"type":"text","maxLength":80}}
            }}
        }""", "reminder")
        fun change(fields: String) = """{"target":"focused_reminder","change":$fields}"""
        verifyCalls(skill, listOf(
            change("""{"op":"shift","deltaMinutes":15}"""), change("""{"op":"shift","deltaMinutes":-5}"""),
            change("""{"op":"set","whenText":"7 giờ tối mai"}""")
        ), listOf(
            change("""{"op":"shift","deltaMinutes":0}"""), change("""{"op":"shift","whenText":"7 giờ"}"""),
            change("""{"op":"set","deltaMinutes":15}"""), change("""{"op":"set"}"""),
            change("""{"op":"set","whenText":"7 giờ","deltaMinutes":15}"""),
            change("""{"op":"cancel"}"""), change("""{"deltaMinutes":15}"""), change("""{"op":1}""")
        ))
    }

    @Test fun invalidDeclarationsFailBeforeAnyCall() {
        for (rule in listOf(
            """{"type":"choice","values":[]}""", """{"type":"choice","values":["x","x"]}""",
            """{"type":"choice","values":["\u200b"]}""", """{"type":"choice","values":["x",1]}""",
            """{"type":"text","maxLength":8,"optional":"true"}""",
            """{"type":"variant","tag":"op","cases":{}}""",
            """{"type":"variant","tag":"taskId","cases":{"set":{}}}""",
            """{"type":"variant","tag":"op","cases":{"set":{"op":{"type":"text","maxLength":2}}}}""",
            """{"type":"variant","tag":"op","cases":{"set":{"confirmed":{"type":"text","maxLength":2}}}}"""
        )) assertFailsWith<IllegalArgumentException>(rule) {
            definition("pet.perform", """{"move":$rule}""", "play")
        }
    }

    @Test fun optionalFieldsStayClosedInsideGroups() {
        val skill = definition("pet.perform", """{
            "show":{"type":"group","optional":true,"fields":{
                "move":{"type":"choice","values":["fire","roll"]},
                "count":{"type":"integer","min":1,"max":3,"optional":true}
            }}
        }""", "play")
        verifyCalls(skill, listOf("{}", """{"show":{"move":"roll"}}""", """{"show":{"move":"fire","count":2}}"""),
            listOf("""{"show":{}}""", """{"show":{"move":"fire","count":0}}""",
                """{"show":{"move":"fire","other":1}}"""))
    }

    @Test fun choicesAndCasesAreImmutableSnapshots() {
        val moves = mutableListOf("fire", "roll")
        val choice = Parameter.Choice(moves, optional = true)
        val fields = mutableMapOf("move" to choice)
        val cases = mutableMapOf("play" to fields)
        val variant = Parameter.Variant("op", cases)
        moves.clear()
        fields.clear()
        cases.clear()
        assertEquals(listOf("fire", "roll"), choice.values)
        assertEquals(mapOf("play" to mapOf("move" to choice)), variant.cases)
        assertFailsWith<UnsupportedOperationException> { (choice.values as MutableList).clear() }
        assertFailsWith<UnsupportedOperationException> { (variant.cases.getValue("play") as MutableMap).clear() }
    }

    @Test fun disabledSkillCannotBeCalledDirectly() {
        val disabled = ContractJson.skillDefinition(example("SkillDefinition").replace("play", "disabled"))
        assertFailsWith<IllegalArgumentException> {
            IntentProposal.Call(disabled, mapOf("sides" to Argument.Integer(6)))
        }
    }

    @Test fun disabledSkillCannotBeCalledEvenIfListed() {
        val disabled = ContractJson.skillDefinition(example("SkillDefinition").replace("play", "disabled"))
        assertFailsWith<IllegalArgumentException> {
            ContractJson.intentProposal(example("IntentProposal"), listOf(disabled))
        }
    }

    @Test fun onlyAnIdWordIsReserved() {
        for (key in listOf("grid", "solid", "valid", "vivid", "gridSize", "validUntil")) {
            val schema = ContractJson.skillDefinition(example("SkillDefinition").replace("sides", key)).schema
            assertTrue(key in schema)
        }
        for (key in listOf("id", "userId", "turn_id", "taskID", "task_ID", "userIdText", "id_value")) {
            assertFailsWith<IllegalArgumentException>(key) {
                Parameter.Group(mapOf(key to Parameter.Text(10)))
            }
        }
    }
}
