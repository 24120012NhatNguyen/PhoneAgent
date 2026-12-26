package vn.rongmay.app

import kotlin.test.*

class RigTest {
    private val spec = SpriteSpec("x", 200, 200, 100f, 190f, 200, listOf(
        Joint(Part.HEAD, 100f, 60f, 50f, 45f, 100f, 100f),
        Joint(Part.TAIL, 170f, 180f, 30f, 20f, 130f, 170f),
        Joint(Part.WING_L, 30f, 80f, 30f, 40f, 70f, 100f)
    ), emptyList())
    private val rig = Rig(spec)
    private val place = Placement()

    @Test fun restPoseDoesNotWarpTheDrawing() {
        val mesh = FloatArray(rig.vertexFloats)
        rig.mesh(Posture(), place, mesh)
        var i = 0
        for (row in 0..rig.rows) for (col in 0..rig.cols) {
            assertEquals(200f * col / rig.cols, mesh[i++], .01f)
            assertEquals(200f * row / rig.rows, mesh[i++], .01f)
        }
    }

    @Test fun headTiltMovesTheHeadButNotTheFeet() {
        val posture = Posture().apply { headTilt = .2f }
        val w = FloatArray(Rig.PARTS)
        val out = FloatArray(2)
        rig.weightsAt(100f, 40f, w)
        rig.bend(posture, 100f, 40f, w, 0, out)
        assertTrue(out[0] > 108f)
        rig.weightsAt(100f, 190f, w)
        rig.bend(posture, 100f, 190f, w, 0, out)
        assertEquals(100f, out[0], .01f)
        assertEquals(190f, out[1], .01f)
    }

    @Test fun touchZonesNameTheBodyPart() {
        val w = FloatArray(Rig.PARTS)
        assertEquals(Touch.HEAD, rig.zoneAt(100f, 30f, w))
        assertEquals(Touch.CHIN, rig.zoneAt(100f, 90f, w))
        assertEquals(Touch.TAIL, rig.zoneAt(170f, 180f, w))
        assertEquals(Touch.WING, rig.zoneAt(25f, 80f, w))
        assertEquals(Touch.BELLY, rig.zoneAt(100f, 160f, w))
    }
}
