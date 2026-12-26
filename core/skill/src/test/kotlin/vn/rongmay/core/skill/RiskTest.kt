package vn.rongmay.core.skill

import kotlin.test.*
import vn.rongmay.core.contract.*
import vn.rongmay.core.skill.Decision.*

internal class RiskTest {
    private fun cell(risk: Risk, input: Turn, confirm: Boolean) {
        val f = Fixture(definition(risk))
        f.state = ready.copy(locked = true, permissions = emptySet())
        assertIs<NeedUnlock>(f.decide(input))
        assertTrue(f.registry.available(f.state).isEmpty())
        f.state = ready.copy(permissions = setOf("read"))
        assertEquals(setOf("write"), assertIs<NeedPermission>(f.decide(input)).missing)
        assertTrue(f.registry.available(f.state).isEmpty())
        assertTrue(f.calls.isEmpty())

        f.state = ready
        assertEquals(listOf(f.skill), f.registry.available(ready))
        val decision = f.decide(input)
        val permit = if (confirm) {
            val review = assertIs<NeedConfirmation>(decision)
            assertEquals(f.skill.call(), review.preview.call)
            assertEquals(input, review.preview.turn)
            assertTrue(f.calls.isEmpty())
            assertIs<Allow>(f.gate.confirm(review))
        } else assertIs<Allow>(decision)
        assertEquals(success, f.executor.execute(permit).outcome)
        assertEquals(permit.request, f.calls.single())
    }

    @Test fun playDirect() = cell(Risk.PLAY, turn, false)
    @Test fun playVoice() = cell(Risk.PLAY, voice, false)
    @Test fun timerDirect() = cell(Risk.TIMER, turn, false)
    @Test fun timerVoice() = cell(Risk.TIMER, voice, false)
    @Test fun photosDirect() = cell(Risk.LOCAL_DATA, turn, false)
    @Test fun photosVoice() = cell(Risk.LOCAL_DATA, voice, false)
    @Test fun reminderDirect() = cell(Risk.REMINDER, turn, false)
    @Test fun reminderVoice() = cell(Risk.REMINDER, voice, true)
    @Test fun changeDirect() = cell(Risk.CONFIRM, turn, true)
    @Test fun changeVoice() = cell(Risk.CONFIRM, voice, true)
    @Test fun cloudDirect() = cell(Risk.CLOUD, turn, true)
    @Test fun cloudVoice() = cell(Risk.CLOUD, voice, true)
}
