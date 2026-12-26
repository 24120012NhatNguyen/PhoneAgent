package vn.rongmay.core.skill

import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class ConsentTest {
    private val cloud = definition(Risk.CLOUD, "cloud.explain", mapOf(
        "utterance" to Parameter.Text(100), "context" to Parameter.Group(
            mapOf("focusedType" to Parameter.Text(20)), optional = true
        )
    ))
    private val f = Fixture(cloud)
    private val fields = mutableMapOf<String, Argument>("utterance" to Argument.Text("Lùi 15 phút"))
    private fun review(input: Turn = turn) =
        assertIs<NeedConfirmation>(f.gate.decide(input, IntentProposal.Call(cloud, fields)))

    @Test fun onlyReviewedPayloadOnceAndOnlyForThatTurn() {
        val original = review()
        fields["context"] = Argument.Group(mapOf("focusedType" to Argument.Text("reminder")))
        assertFalse("context" in original.preview.call.args)
        val edited = review()
        assertIs<Denied>(f.gate.confirm(original))
        val allow = assertIs<Allow>(f.gate.confirm(edited))
        assertIs<Denied>(f.gate.confirm(edited))
        val other = review(Turn("other", "new-job", 1))
        assertIs<Denied>(f.gate.confirm(edited))
        repeat(2) { assertEquals(success, f.executor.execute(allow).outcome) }
        assertSame(edited.preview, f.calls.single())
        assertEquals(fields, f.calls.single().call.args)
        assertNull(f.calls.single().target)
        assertNull(f.calls.single().timer)
        assertIs<Allow>(f.gate.confirm(other))
    }

    @Test fun editsIncludingUndoInvalidateApprovalAndOldCallbacks() {
        val allow = assertIs<Allow>(f.gate.confirm(review()))
        fields["utterance"] = Argument.Text("Đổi giờ")
        val edited = review()
        fields["utterance"] = Argument.Text("Lùi 15 phút")
        val restored = review()
        assertIs<Denied>(f.gate.confirm(edited))
        assertIs<Outcome.Failed>(f.executor.execute(allow).outcome)
        f.state = ready.copy(revision = 2)
        assertIs<Denied>(f.gate.confirm(restored))
        assertTrue(f.calls.isEmpty())
    }

    @Test fun anotherSkillOrInvalidJsonInvalidatesPreview() {
        val first = review()
        val other = definition(Risk.CONFIRM)
        f.registry.register(other) { error("Chưa duyệt") }
        val second = assertIs<NeedConfirmation>(f.gate.decide(turn, other.call()))
        assertIs<Denied>(f.gate.confirm(first))
        assertIs<Denied>(f.gate.decideJson(turn, "{"))
        assertIs<Denied>(f.gate.confirm(second))
    }

    @Test fun focusedItemAndVersionMustStillMatch() {
        val change = Fixture(definition(Risk.CONFIRM))
        change.state = ready.copy(target = null)
        assertIs<NeedClarification>(change.decide())
        change.state = ready.copy(missing = "Có hai lịch, sửa lịch nào?")
        assertIs<NeedClarification>(change.decide())
        change.state = ready
        val review = assertIs<NeedConfirmation>(change.decide())
        assertEquals(target, review.preview.target)
        change.state = ready.copy(target = target.copy(revision = 4))
        assertIs<Denied>(change.gate.confirm(review))
        change.state = ready
        val fresh = assertIs<NeedConfirmation>(change.decide())
        val allow = assertIs<Allow>(change.gate.confirm(fresh))
        change.state = ready.copy(target = target.copy(id = "other"))
        assertIs<Outcome.Failed>(change.executor.execute(allow).outcome)
        assertTrue(change.calls.isEmpty())
    }

    @Test fun confirmRejectsTaskTakenByAnotherTurn() {
        val card = review()
        val other = review(turn.copy(turnId = "other"))
        val permit = assertIs<Allow>(f.gate.confirm(other))
        assertEquals(success, f.executor.execute(permit).outcome)
        assertIs<Denied>(f.gate.confirm(card))
        assertIs<Denied>(f.gate.confirm(card))
        assertEquals(other.preview, f.calls.single())
    }

    @Test fun anotherGateEditingSameTurnInvalidatesOldCard() {
        val first = review()
        val other = PolicyGate(f.registry) { _, _ -> ready }
        fields["utterance"] = Argument.Text("Đổi nội dung")
        val newCall = IntentProposal.Call(cloud, fields)
        val second = assertIs<NeedConfirmation>(other.decide(turn, newCall))
        assertIs<Denied>(f.gate.confirm(first))
        assertIs<Denied>(f.gate.confirm(second))
        assertIs<Allow>(other.confirm(second))
    }
}
