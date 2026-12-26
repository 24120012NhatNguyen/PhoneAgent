package vn.rongmay.core.contract

import java.time.OffsetDateTime

public enum class Precision { EXACT, INEXACT }

public sealed interface Evidence {
    public data class Scheduled(
        public val triggerAt: OffsetDateTime,
        public val precision: Precision
    ) : Evidence

    public data class Receipt(public val reference: String) : Evidence {
        init { requireText(reference) }
    }
}

public enum class NextAction { ANSWER, REVIEW, STOP, TRACK, VIEW, EDIT, RETURN, RETRY, DISMISS, RECONCILE }

public sealed class Outcome(public val nextAction: NextAction) {
    public data class NeedsInput(public val question: String, public val draft: String) :
        Outcome(NextAction.ANSWER) {
        init {
            requireText(question)
            requireText(draft)
        }
    }
    public data class NeedsConsent(public val question: String, public val draft: String) :
        Outcome(NextAction.REVIEW) {
        init {
            requireText(question)
            requireText(draft)
        }
    }
    public data class Running(public val canStop: Boolean) :
        Outcome(if (canStop) NextAction.STOP else NextAction.TRACK)
    public data class Succeeded(public val evidence: Evidence, public val action: NextAction) :
        Outcome(action) {
        init { require(action == NextAction.VIEW || action == NextAction.EDIT) }
    }
    public data class HandedOff(public val destination: String) : Outcome(NextAction.RETURN) {
        init { requireText(destination) }
    }
    public data class Failed(public val reason: String) : Outcome(NextAction.RETRY) {
        init { requireText(reason) }
    }
    public data object Cancelled : Outcome(NextAction.DISMISS)
    public data object Unknown : Outcome(NextAction.RECONCILE)
}

public data class SkillResult(
    public val turnId: String,
    public val taskId: String,
    public val revision: Long,
    public val outcome: Outcome
) : VersionedContract {
    init {
        requireText(turnId)
        requireText(taskId)
        require(revision > 0)
    }
}
