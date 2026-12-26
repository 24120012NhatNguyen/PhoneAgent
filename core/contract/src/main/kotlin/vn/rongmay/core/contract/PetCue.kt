package vn.rongmay.core.contract

public enum class Priority(public val rank: Int) {
    SELF_PLAY(1), SURPRISE(2), TASK_FEEDBACK(3), DIRECT_INPUT(4), STOP_PRIVACY(5);

    public fun outranks(other: Priority): Boolean = rank > other.rank
}

public enum class Interrupt { IMMEDIATE, HIGHER_PRIORITY, AFTER_BEAT, STOP_PRIVACY_ONLY }

public data class PetCue(
    public val signal: String,
    public val emotion: String,
    public val prop: String?,
    public val priority: Priority,
    public val interrupt: Interrupt
) : VersionedContract {
    init {
        requireText(signal)
        requireText(emotion)
        prop?.let(::requireText)
    }
}
