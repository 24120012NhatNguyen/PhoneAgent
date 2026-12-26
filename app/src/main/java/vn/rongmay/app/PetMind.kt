package vn.rongmay.app

import java.util.Random
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.exp
import kotlin.math.sin

internal enum class Touch { HEAD, CHIN, BELLY, TAIL, WING }

internal enum class Stance { SIT, SLEEP, FLY, WALK, CLING, HANG, PEEK }

// Lò xo tính theo thời gian thật, bước con 8 ms để khung rớt không làm nổ.
internal class Spring(private val stiffness: Float, private val damping: Float, initial: Float = 0f) {
    var value = initial
        private set
    var velocity = 0f
        private set

    fun step(target: Float, seconds: Float) {
        var left = seconds.coerceIn(0f, .25f)
        while (left > 0f) {
            val dt = minOf(left, .008f)
            velocity += (stiffness * (target - value) - damping * velocity) * dt
            value += velocity * dt
            left -= dt
        }
    }

    fun kick(speed: Float) { velocity += speed }

    fun snap(target: Float) {
        value = target
        velocity = 0f
    }

    fun resting(target: Float, slack: Float) = abs(value - target) < slack && abs(velocity) < slack * 8
}

// Đời sống của con rồng: thở, chớp, liếc, động tai, quẫy đuôi, và đáp lại cái chạm.
// Không biết gì về Android, nhận giờ từ ngoài nên kiểm được trên JVM.
internal class PetMind(private val random: Random = Random()) {
    val posture = Posture()
    var stance = Stance.SIT
    var still = false          // chế độ giảm chuyển động
    var night = 0f             // 0 ngày, 1 đêm: con ngươi nở hơn
    var reaction: Touch? = null
        private set

    private val tilt = Spring(70f, 9f)
    private val lift = Spring(90f, 11f)
    private val earL = Spring(160f, 9f)
    private val earR = Spring(150f, 9f)
    private val tail = Spring(30f, 4.5f)
    private val wing = Spring(120f, 10f)
    private val squash = Spring(260f, 13f)
    private val lean = Spring(120f, 7f)
    private val gazeX = Spring(320f, 30f)
    private val gazeY = Spring(320f, 30f)
    private val pupil = Spring(90f, 14f, 1f)

    private var last = 0L
    private var clock = 0f
    private var nextBlink = 1200L
    private var blinkStart = -1000L
    private var blinkLength = 220L
    private var nextAct = 1800L
    private var act = Act.NONE
    private var actUntil = 0L
    private var side = 1f
    private var reactionStart = 0L
    private var reactionUntil = 0L
    private var lookX = 0f
    private var lookY = 0f
    private var looking = false

    private enum class Act { NONE, GLANCE, TILT, TAIL, SHIVER, SLOW_BLINK, PERK, STRETCH }

    // Mắt đi trước, đầu theo sau.
    fun look(x: Float, y: Float) {
        looking = true
        lookX = x.coerceIn(-1f, 1f)
        lookY = y.coerceIn(-1f, 1f)
    }

    fun lookAway() { looking = false }

    fun react(touch: Touch, now: Long) {
        reaction = touch
        reactionStart = now
        reactionUntil = now + when (touch) {
            Touch.HEAD -> 2000L
            Touch.CHIN -> 2400L
            Touch.BELLY -> 1300L
            Touch.TAIL -> 1900L
            Touch.WING -> 1100L
        }
        act = Act.NONE
        when (touch) {
            Touch.HEAD -> { squash.kick(.9f); earL.kick(2.2f); earR.kick(-2.2f) }
            Touch.CHIN -> { lift.kick(-.25f); tail.kick(.8f) }
            Touch.BELLY -> { squash.kick(1.6f); lean.kick(.9f) }
            Touch.TAIL -> { squash.kick(-2f); earL.kick(-4f); earR.kick(4f); tail.kick(5f) }
            Touch.WING -> { wing.kick(5f); squash.kick(-.7f) }
        }
    }

    // Vừa đáp xuống chỗ đứng: bẹp một chút rồi bật lại, tai đến sau.
    fun land() {
        if (still) return
        squash.kick(2.2f)
        earL.kick(2.6f)
        earR.kick(-2.4f)
        tail.kick(-2f)
    }

    private fun between(low: Int, high: Int) = low + random.nextInt(high - low)

    // Trả số ms nên chờ tới khung sau, hoặc null nếu đứng yên hẳn.
    fun tick(now: Long): Long? {
        val seconds = if (last == 0L) 0f else ((now - last) / 1000f).coerceIn(0f, .25f)
        if (last == 0L) {
            nextBlink = now + 900
            nextAct = now + 1600
        }
        last = now
        clock += seconds
        if (reaction != null && now >= reactionUntil) reaction = null
        val asleep = stance == Stance.SLEEP
        val p = posture

        var tiltTo = 0f
        var liftTo = 0f
        var earTo = 0f
        var earRTo = 0f
        var tailTo = 0f
        var wingTo = 0f
        var leanTo = 0f
        var lidTo = 0f
        var happy = false
        var gx = 0f
        var gy = 0f
        var dilate = 1f + .16f * night
        p.breath = 0f

        if (!still) {
            val period = if (asleep) 4.6f else if (stance == Stance.FLY) 1.1f else 3.4f
            p.breath = sin(clock * 2 * PI.toFloat() / period) * if (asleep) 1.35f else 1f
            // Đuôi và tai trễ pha so với nhịp thở: không gì trên người cử động cùng một lúc.
            tailTo = sin(clock * 2 * PI.toFloat() / 5.3f) * if (asleep) .02f else .1f
            earTo = -sin(clock * 2 * PI.toFloat() / period - .9f) * .03f
            earRTo = sin(clock * 2 * PI.toFloat() / period - 1.6f) * .03f
            tiltTo = sin(clock * 2 * PI.toFloat() / 7.9f) * if (asleep) .008f else .028f
        }

        if (!still && !asleep && reaction == null && now >= nextAct) {
            act = Act.entries[1 + random.nextInt(Act.entries.size - 1)]
            side = if (random.nextBoolean()) 1f else -1f
            actUntil = now + between(700, 1900)
            nextAct = now + between(2600, 6200)
            when (act) {
                Act.PERK -> { if (side > 0) earL.kick(-3.4f) else earR.kick(3.4f) }
                Act.SHIVER -> wing.kick(2.6f * side)
                Act.SLOW_BLINK -> { blinkStart = now; blinkLength = 900 }
                else -> {}
            }
        }
        if (now >= actUntil) act = Act.NONE
        when (act) {
            Act.GLANCE -> { gx = .85f * side; gy = .1f }
            Act.TILT -> { tiltTo = .11f * side; gx = .3f * side; dilate += .12f }
            // Vươn vai: dang cánh, ngửa đầu, rồi thu lại.
            Act.STRETCH -> { wingTo = -.15f; liftTo = -.022f; lidTo = .55f }
            Act.TAIL -> tailTo = sin(clock * 9f) * .12f
            Act.PERK -> { gy = -.5f; dilate += .1f }
            else -> {}
        }

        when (stance) {
            Stance.FLY -> {
                val beat = if (still) 0f else sin(clock * 2 * PI.toFloat() * 2.4f)
                wingTo = beat * .2f
                earTo += .1f
                earRTo -= .1f
                tailTo = beat * .09f
                liftTo = -beat * .008f
                dilate += .15f
            }
            Stance.WALK -> if (!still) {
                val step = sin(clock * 2 * PI.toFloat() * 2.2f)
                liftTo = abs(step) * -.018f
                tiltTo = step * .03f
                tailTo = -step * .12f
                leanTo = step * .012f
            }
            Stance.SLEEP -> { lidTo = 1f }
            // Treo thì đung đưa như quả lắc.
            Stance.HANG -> if (!still) leanTo = sin(clock * 1.5f) * .028f
            else -> {}
        }

        val since = (now - reactionStart) / 1000f
        val fade = exp(-since * 1.1f)
        when (reaction) {
            Touch.HEAD -> {
                lidTo = 1f; happy = true
                tiltTo = sin(since * 7f) * .09f * fade + .05f
                liftTo = .012f
                earTo = .2f; earRTo = -.2f
                tailTo = sin(since * 5f) * .09f
            }
            Touch.CHIN -> {
                lidTo = .92f
                liftTo = -.03f
                tiltTo = -.09f + if (still) 0f else sin(since * 26f) * .004f
                earTo = .12f; earRTo = -.12f
                tailTo = sin(since * 3f) * .1f
            }
            Touch.BELLY -> {
                happy = since > .45f
                lidTo = if (happy) 1f else 0f
                leanTo = sin(since * 21f) * .05f * fade
                tiltTo = sin(since * 15f) * .08f * fade
                dilate += .25f
                wingTo = sin(since * 24f) * .1f * fade
            }
            Touch.TAIL -> {
                // Giật mình, ngoái nhìn, rồi nheo mắt ngờ vực.
                if (since < .55f) {
                    dilate = .62f; earTo = -.22f; earRTo = .22f; liftTo = -.035f
                } else {
                    lidTo = .48f; tiltTo = .1f
                }
                gx = .9f; gy = .7f
                tailTo = sin(since * 17f) * .16f * fade
            }
            Touch.WING -> {
                wingTo = sin(since * 18f) * .24f * fade
                liftTo = -.02f * fade
                dilate += .18f
            }
            null -> {}
        }
        if (looking && reaction == null) {
            gx = lookX
            gy = lookY
            tiltTo += lookX * .07f
            dilate += .2f
        }

        // Chớp mắt lệch nhịp thở, thỉnh thoảng chớp đúp.
        if (!still && !asleep && now >= nextBlink) {
            blinkStart = now
            blinkLength = 220
            nextBlink = now + if (random.nextInt(6) == 0) 360 else between(2200, 6000)
        }
        val phase = (now - blinkStart).toFloat() / blinkLength
        val blink = if (phase < 0f || phase > 1f) 0f else (1f - abs(phase * 2 - 1f)) * 1.6f

        if (still) {
            tilt.snap(if (reaction == null) 0f else tiltTo)
            lift.snap(0f); earL.snap(if (reaction == null) 0f else earTo); earR.snap(if (reaction == null) 0f else earRTo)
            tail.snap(0f); wing.snap(0f); squash.snap(0f); lean.snap(0f)
            gazeX.snap(gx); gazeY.snap(gy); pupil.snap(dilate)
        } else {
            tilt.step(tiltTo, seconds)
            lift.step(liftTo, seconds)
            earL.step(earTo, seconds)
            earR.step(earRTo, seconds)
            tail.step(tailTo, seconds)
            wing.step(wingTo, seconds)
            squash.step(0f, seconds)
            lean.step(leanTo, seconds)
            gazeX.step(gx, seconds)
            gazeY.step(gy, seconds)
            pupil.step(dilate, seconds)
        }
        p.headTilt = tilt.value
        p.headY = lift.value
        p.headX = gazeX.value * .006f
        p.earL = earL.value
        p.earR = earR.value
        p.tail = tail.value
        p.wingL = wing.value
        p.wingR = -wing.value
        p.squash = squash.value * .1f
        p.lean = lean.value
        p.gazeX = gazeX.value
        p.gazeY = gazeY.value
        p.dilate = pupil.value
        p.happy = happy
        p.lid = maxOf(blink.coerceAtMost(1f), if (still) lidTo else lidStep(lidTo, seconds))

        val calm = reaction == null && !looking && act == Act.NONE && blink == 0f &&
            squash.resting(0f, .03f) && earL.resting(earTo, .02f) && earR.resting(earRTo, .02f) &&
            tilt.resting(tiltTo, .01f) && gazeX.resting(gx, .03f) && stance != Stance.FLY && stance != Stance.WALK
        return when {
            still -> if (reaction != null) 120L else null
            !calm -> 16L
            asleep -> 90L
            // Đứng yên: chỉ còn nhịp thở, 20 khung là đủ mượt ở cỡ này.
            else -> 48L
        }
    }

    private var lidValue = 0f
    private fun lidStep(target: Float, seconds: Float): Float {
        val rate = seconds * 9f
        lidValue += (target - lidValue).coerceIn(-rate, rate)
        return lidValue
    }
}
