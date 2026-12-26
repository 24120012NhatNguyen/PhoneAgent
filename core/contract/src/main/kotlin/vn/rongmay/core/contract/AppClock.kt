package vn.rongmay.core.contract

import java.time.Instant
import java.time.ZoneId

public fun interface AppClock {
    public fun snapshot(): ClockSnapshot
}

public data class ClockSnapshot(
    public val instant: Instant,
    public val zone: ZoneId,
    public val monotonicMillis: Long
) : VersionedContract, AppClock {
    init { require(monotonicMillis >= 0) }
    override fun snapshot(): ClockSnapshot = this
}

public class FakeClock(start: ClockSnapshot) : AppClock {
    public var instant: Instant = start.instant
    public var zone: ZoneId = start.zone
    public var monotonicMillis: Long = start.monotonicMillis
        set(value) {
            require(value >= field)
            field = value
        }

    override fun snapshot(): ClockSnapshot = ClockSnapshot(instant, zone, monotonicMillis)
}
