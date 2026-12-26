package vn.rongmay.app

// Thời hạn dùng elapsedRealtime để tính cả thời gian máy ngủ.
internal class PetSession {
    var running = false
        private set
    var hiddenUntil = 0L
        private set

    private var wakeCheckAt = 0L
    private var unlockCheckAt = 0L

    fun start() {
        running = true
        hiddenUntil = 0
    }

    fun hide(now: Long) { if (running) hiddenUntil = now + 30 * 60_000L }

    fun stop() {
        running = false
        wakeCheckAt = 0
        unlockCheckAt = 0
        hiddenUntil = 0
    }

    // Mỗi tín hiệu đặt đúng một hạn. USER_PRESENT có thể đến trước khi
    // Keyguard cập nhật, nên lần kiểm sớm không được xóa hạn của SCREEN_ON.
    fun nextCheck(now: Long, interactive: Boolean, awake: Boolean, userPresent: Boolean,
                  screenOn: Boolean = false): Long? {
        if (!running || !interactive || awake) {
            wakeCheckAt = 0
            unlockCheckAt = 0
        }
        if (!running || !interactive) return null
        if (!awake) {
            if (screenOn) wakeCheckAt = now + 1500
            if (userPresent) unlockCheckAt = now + 500
            val next = when {
                wakeCheckAt <= now -> unlockCheckAt
                unlockCheckAt <= now -> wakeCheckAt
                else -> minOf(wakeCheckAt, unlockCheckAt)
            }
            return if (next > now) next - now else null
        }
        return if (now < hiddenUntil) hiddenUntil - now else 1500L
    }

    fun shouldShow(now: Long, unlocked: Boolean, enoughSpace: Boolean, granted: Boolean = true): Boolean {
        if (!granted) stop()
        return running && unlocked && enoughSpace && now >= hiddenUntil
    }
}
