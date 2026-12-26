package vn.rongmay.core.path

import java.time.Instant
import java.time.ZoneId
import java.time.ZonedDateTime
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertIs
import kotlin.test.assertTrue

/** Time/state checks use monotonic nanos; wall-clock labels are only fixtures at the adapter edge. */
class MotionClockTest {
    private fun nanos(instant: String): Long = Instant.parse(instant).toEpochMilli() * 1_000_000L

    @Test public fun firstTimestampIsAccepted(): Unit {
        val clock = MotionClock()
        assertIs<ClockResult.Accepted>(clock.accept(1L))
    }

    @Test public fun equalTimestampIsAccepted(): Unit {
        val clock = MotionClock()
        assertIs<ClockResult.Accepted>(clock.accept(9L))
        assertIs<ClockResult.Accepted>(clock.accept(9L))
    }

    @Test public fun forwardOneNanosecondIsAccepted(): Unit {
        val clock = MotionClock()
        clock.accept(100L)
        assertIs<ClockResult.Accepted>(clock.accept(101L))
    }

    @Test public fun rollbackKeepsLastTimestamp(): Unit {
        val clock = MotionClock()
        clock.accept(100L)
        assertEquals(ClockError.TIMESTAMP_WENT_BACK, assertIs<ClockResult.Rejected>(clock.accept(99L)).error)
        assertIs<ClockResult.Accepted>(clock.accept(100L))
    }

    @Test public fun twoRollbacksDoNotAdvanceState(): Unit {
        val clock = MotionClock()
        clock.accept(500L)
        assertIs<ClockResult.Rejected>(clock.accept(1L))
        assertIs<ClockResult.Rejected>(clock.accept(499L))
        assertIs<ClockResult.Accepted>(clock.accept(501L))
    }

    @Test public fun midnightCrossingUsesMonotonicOrder(): Unit {
        val before = nanos("2028-01-01T23:59:59Z")
        val after = nanos("2028-01-02T00:00:01Z")
        val clock = MotionClock()
        clock.accept(before)
        assertIs<ClockResult.Accepted>(clock.accept(after))
    }

    @Test public fun endOfJanuaryCrossingUsesMonotonicOrder(): Unit {
        val before = nanos("2028-01-31T23:59:59Z")
        val after = nanos("2028-02-01T00:00:01Z")
        val clock = MotionClock()
        clock.accept(before)
        assertIs<ClockResult.Accepted>(clock.accept(after))
    }

    @Test public fun leapDayCrossingUsesMonotonicOrder(): Unit {
        val before = nanos("2028-02-28T23:59:59Z")
        val after = nanos("2028-02-29T00:00:01Z")
        val clock = MotionClock()
        clock.accept(before)
        assertIs<ClockResult.Accepted>(clock.accept(after))
    }

    @Test public fun newYearCrossingUsesMonotonicOrder(): Unit {
        val before = nanos("2028-12-31T23:59:59Z")
        val after = nanos("2029-01-01T00:00:01Z")
        val clock = MotionClock()
        clock.accept(before)
        assertIs<ClockResult.Accepted>(clock.accept(after))
    }

    @Test public fun timezoneLabelsDoNotChangeInstantOrder(): Unit {
        val instant = Instant.parse("2028-03-01T00:00:00Z")
        val hanoi = ZonedDateTime.ofInstant(instant, ZoneId.of("Asia/Ho_Chi_Minh"))
        val utc = ZonedDateTime.ofInstant(instant, ZoneId.of("UTC"))
        assertEquals(hanoi.toInstant(), utc.toInstant())
        val clock = MotionClock()
        clock.accept(instant.toEpochMilli() * 1_000_000L)
        assertIs<ClockResult.Accepted>(clock.accept(hanoi.toInstant().toEpochMilli() * 1_000_000L))
    }

    @Test public fun daylightOffsetLabelsDoNotCreateRollback(): Unit {
        val first = ZonedDateTime.of(2028, 3, 12, 1, 59, 59, 0, ZoneId.of("America/New_York"))
        val second = first.plusSeconds(2)
        assertTrue(second.toInstant().isAfter(first.toInstant()))
        val clock = MotionClock()
        clock.accept(first.toInstant().toEpochMilli() * 1_000_000L)
        assertIs<ClockResult.Accepted>(clock.accept(second.toInstant().toEpochMilli() * 1_000_000L))
    }

}
