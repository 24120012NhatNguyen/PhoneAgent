package vn.rongmay.app

import android.content.Context
import java.util.Random

// Nó nói ít, một dòng ngắn, đúng chỗ bị chạm. Không lặp câu vừa nói.
internal class Voice(private val context: Context, private val random: Random = Random()) {
    private var last = 0

    fun line(touch: Touch, hour: Int): String {
        val pool = if ((hour >= 23 || hour < 5) && random.nextBoolean()) R.array.say_late else when (touch) {
            Touch.HEAD -> R.array.say_head
            Touch.CHIN -> R.array.say_chin
            Touch.BELLY -> R.array.say_belly
            Touch.TAIL -> R.array.say_tail
            Touch.WING -> R.array.say_wing
        }
        val lines = context.resources.getStringArray(pool)
        var pick = random.nextInt(lines.size)
        if (lines[pick].hashCode() == last) pick = (pick + 1) % lines.size
        last = lines[pick].hashCode()
        return lines[pick]
    }
}
