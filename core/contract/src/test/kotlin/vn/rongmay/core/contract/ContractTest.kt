package vn.rongmay.core.contract

import java.time.Instant
import java.time.ZoneId
import kotlin.test.*

internal fun example(name: String, valid: Boolean = true): String {
    val suffix = if (valid) "valid" else "invalid"
    return checkNotNull(ContractTest::class.java.getResource("/examples/$name.$suffix.json")).readText()
}

internal fun dice() = ContractJson.skillDefinition(example("SkillDefinition"))

internal class ContractTest {
    private fun <T : Contract> verify(name: String, decode: (String) -> T) {
        val source = example(name)
        val value = decode(source)
        val encoded = ContractJson.encode(value)
        assertEquals(Json.read(source), Json.read(encoded))
        assertEquals(value, decode(encoded))
        assertEquals(value.hashCode(), decode(encoded).hashCode())
        assertEquals(encoded, ContractJson.encode(decode(encoded)))
        for (invalid in listOf(
            example(name, false),
            source.replace("\"version\": 1", "\"version\": 2"),
            source.replace("\"version\": 1", "\"version\": \"1\""),
            source.replaceFirst("{", """{"extra":true,"""),
            source.replaceFirst("{", """{"\u0076ersion":1,"""),
            source.trimEnd().dropLast(1),
            source + "{}"
        )) assertFailsWith<IllegalArgumentException> { decode(invalid) }
    }

    @Test fun definitionExamples() = verify("SkillDefinition", ContractJson::skillDefinition)
    @Test fun proposalExamples() = verify("IntentProposal") { ContractJson.intentProposal(it, listOf(dice())) }
    @Test fun resultExamples() = verify("SkillResult", ContractJson::skillResult)
    @Test fun cueExamples() = verify("PetCue", ContractJson::petCue)
    @Test fun surfaceExamples() = verify("SurfaceState", ContractJson::surfaceState)
    @Test fun clockExamples() = verify("AppClock", ContractJson::appClock)

    @Test fun clockMovesIndependentlyAndSnapshotsDoNotDrift() {
        val start = ContractJson.appClock(example("AppClock"))
        val fake = FakeClock(start)
        val clock: AppClock = fake
        val turn = clock.snapshot()
        assertEquals(17, turn.instant.atZone(turn.zone).hour)
        val earlier = Instant.EPOCH
        fake.instant = earlier
        assertEquals(start.copy(instant = earlier), clock.snapshot())
        fake.monotonicMillis = Long.MAX_VALUE
        assertEquals(start.copy(instant = earlier, monotonicMillis = Long.MAX_VALUE), clock.snapshot())
        fake.zone = ZoneId.of("Asia/Tokyo")
        assertEquals(ClockSnapshot(earlier, fake.zone, Long.MAX_VALUE), clock.snapshot())
        assertEquals(start, turn)
        assertFailsWith<IllegalArgumentException> { fake.monotonicMillis = 0 }
        assertEquals(Long.MAX_VALUE, clock.snapshot().monotonicMillis)
    }

    @Test fun clockRejectsInvalidZoneAndNegativeTime() {
        val valid = example("AppClock")
        for (invalid in listOf(
            valid.replace("Ho_Chi_Minh", "Bad_Zone"), valid.replace("1200", "-1"),
            valid.replace("10:00:00", "24:00:00"), valid.replace("10:00:00", "23:59:60")
        )) {
            assertFailsWith<IllegalArgumentException> { ContractJson.appClock(invalid) }
        }
    }

    @Test fun prioritiesFollowProductOrder() {
        assertEquals(
            listOf("STOP_PRIVACY", "DIRECT_INPUT", "TASK_FEEDBACK", "SURPRISE", "SELF_PLAY"),
            Priority.entries.sortedByDescending { it.rank }.map { it.name }
        )
    }

    @Test fun priorityComparisonAgreesWithRank() {
        for (left in Priority.entries) for (right in Priority.entries) {
            assertEquals(left.rank > right.rank, left > right)
            assertEquals(left.rank > right.rank, left.outranks(right))
        }
    }

    @Test fun modesAndScreenBounds() {
        val surface = ContractJson.surfaceState(example("SurfaceState"))
        assertEquals(listOf("COMPACT", "PLAY", "REST"), Mode.entries.map { it.name })
        for (mode in Mode.entries) {
            val state = surface.copy(mode = mode, locked = true, visible = false, reduceMotion = true)
            assertEquals(state, ContractJson.surfaceState(ContractJson.encode(state)))
        }
        assertFailsWith<IllegalArgumentException> { surface.safeArea.copy(right = 0) }
        assertFailsWith<IllegalArgumentException> { surface.safeArea.copy(left = -1) }
        assertFailsWith<IllegalArgumentException> {
            ContractJson.surfaceState(example("SurfaceState").replace("1080", "4294968376"))
        }
    }

    @Test fun allEightOutcomesPreserveReferencesAndNextAction() {
        val outcomes = listOf(
            Outcome.NeedsInput("Mấy giờ?", "Mang nước"),
            Outcome.NeedsConsent("Đặt lịch nhé?", "Mang nước lúc 19 giờ"),
            Outcome.Running(canStop = false), Outcome.Succeeded(Evidence.Receipt("test-file-4"), NextAction.VIEW),
            Outcome.HandedOff("Đồng hồ"), Outcome.Failed("Thiếu quyền"), Outcome.Cancelled, Outcome.Unknown
        )
        val states = listOf("needs_input", "needs_consent", "running", "succeeded",
            "handed_off", "failed", "cancelled", "unknown")
        for ((outcome, status) in outcomes.zip(states)) {
            val result = SkillResult("test-turn", "test-task", 3, outcome)
            val encoded = ContractJson.encode(result)
            assertEquals(status, Json.read(encoded)["status"])
            assertEquals(result, ContractJson.skillResult(encoded))
        }
    }

    @Test fun successRequiresEvidenceAndOtherResultsCannotClaimIt() {
        assertFailsWith<IllegalArgumentException> { Evidence.Receipt("  ") }
        assertFailsWith<IllegalArgumentException> { SkillResult(" ", "task", 1, Outcome.Cancelled) }
        assertFailsWith<IllegalArgumentException> { SkillResult("turn", "task", 0, Outcome.Cancelled) }
        val valid = example("SkillResult")
        for (bad in listOf(
            valid.replace("succeeded", "handed_off"), valid.replace("succeeded", "failed"),
            valid.replace("exact", "unknown"), valid.replace("2026-12-26", "2026-02-29"),
            valid.replace("edit", "retry"), valid.replace("19:00:00+07:00", "19:00:00"),
            valid.replace("\"event\"", "\"extra\":true,\"event\"")
        )) assertFailsWith<IllegalArgumentException> { ContractJson.skillResult(bad) }
    }
}
