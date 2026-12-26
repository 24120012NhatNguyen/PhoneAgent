package vn.rongmay.core.store

import java.time.LocalDate
import java.time.ZoneId

public class PreferenceKey<T : Any> private constructor(
    name: String, internal val type: Int, internal val parse: (String) -> T
) {
    internal val file = "pin-" + checked(name)

    public companion object {
        public fun int(name: String): PreferenceKey<Int> = PreferenceKey(name, 1, String::toInt)
        public fun text(name: String): PreferenceKey<String> = PreferenceKey(name, 2) { it }
    }
}

public data class Pin<T : Any>(
    public val value: T,
    public val date: LocalDate,
    public val zone: ZoneId,
    public val source: String
) {
    init { require(source.isNotBlank()) }
}

public fun <T : Any> LocalStore.recall(key: PreferenceKey<T>): Pin<T>? = reading {
    decode(key.file) {
        if (readInt() != key.type) throw StoreError.Conflict()
        Pin(key.parse(readUTF()), LocalDate.ofEpochDay(readLong()), ZoneId.of(readUTF()), readUTF())
    }
}

public fun <T : Any> LocalStore.remember(key: PreferenceKey<T>, pin: Pin<T>, confirmed: Boolean): Unit = changing {
    if (confirmed) {
        recall(key)
        save(key.file, encode {
            writeInt(key.type)
            writeUTF(pin.value.toString())
            writeLong(pin.date.toEpochDay())
            writeUTF(pin.zone.id)
            writeUTF(pin.source)
        })
    }
}

public fun LocalStore.forget(key: PreferenceKey<*>): Unit = changing { erase(key.file) }
