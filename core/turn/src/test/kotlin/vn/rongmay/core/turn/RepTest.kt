package vn.rongmay.core.turn

import kotlin.test.*

/** R1 trong phiếu kiểm T-042. */
internal class RepTest {
    @Test fun closeAndReopenKeepsUpdateDraft() {
        val f = Fixture()
        f.focus(SAVED)
        f.send(SHIFT)
        f.turn.direction(f.card.turn, true)
        assertEquals(Stage.DRAFT, f.card.stage)
        f.turn.environment(READY, false, listOf(SAVED))
        f.focus(SAVED)
        assertEquals(Stage.DRAFT, f.card.stage, f.card.text)
    }
}
