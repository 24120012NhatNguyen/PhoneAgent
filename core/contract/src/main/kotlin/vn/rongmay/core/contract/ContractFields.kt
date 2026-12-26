package vn.rongmay.core.contract

import java.time.format.DateTimeFormatter

private fun Enum<*>.wire(): String = name.lowercase()

internal fun Contract.fields(): Obj = when (this) {
    is SkillDefinition -> mapOf(
        "id" to id, "schema" to schema.encodeSchema(),
        "permissions" to permissions, "risk" to risk.wire(),
        "visibility" to visibility, "unlock" to unlock,
        "examples" to examples, "counterExamples" to counterExamples,
        "reactions" to with(reactions) {
            mapOf("start" to start, "running" to running, "succeeded" to succeeded,
                "failed" to failed, "cancelled" to cancelled)
        }
    )
    is IntentProposal.Call -> mapOf(
        "kind" to "call", "skill" to skill, "args" to args.mapValues { it.value.raw() }
    )
    is IntentProposal.Chat -> mapOf("kind" to "chat", "text" to text)
    is IntentProposal.Clarify -> mapOf("kind" to "clarify", "missing" to missing, "choices" to choices)
    is IntentProposal.Unsupported -> mapOf("kind" to "unsupported", "reason" to reason)
    is SkillResult -> mapOf(
        "turnId" to turnId, "taskId" to taskId, "revision" to revision,
        "nextAction" to outcome.nextAction.wire()
    ) + outcome.fields()
    is PetCue -> buildMap {
        put("signal", signal)
        put("emotion", emotion)
        prop?.let { put("prop", it) }
        put("priority", priority.wire())
        put("interrupt", interrupt.wire())
    }
    is SurfaceState -> mapOf(
        "surface" to surface.wire(), "locked" to locked, "visible" to visible,
        "safeArea" to with(safeArea) {
            mapOf("left" to left, "top" to top, "right" to right, "bottom" to bottom)
        },
        "reduceMotion" to reduceMotion, "mode" to mode.wire()
    )
    is ClockSnapshot -> mapOf(
        "instant" to instant.toString(), "zone" to zone.id, "monotonicMillis" to monotonicMillis
    )
}

private fun Map<String, Parameter>.encodeSchema(): Obj = mapValues { it.value.fields() }

private fun Parameter.fields(): Obj = when (this) {
    is Parameter.Text -> mapOf("type" to "text", "maxLength" to maxLength)
    is Parameter.Literal -> mapOf("type" to "literal", "value" to value)
    is Parameter.Choice -> mapOf("type" to "choice", "values" to values)
    is Parameter.Integer -> buildMap {
        put("type", "integer")
        put("min", min)
        put("max", max)
        if (nonZero) put("nonZero", true)
    }
    is Parameter.Group -> mapOf("type" to "group", "fields" to fields.encodeSchema())
    is Parameter.Variant -> mapOf(
        "type" to "variant", "tag" to tag, "cases" to cases.mapValues { it.value.encodeSchema() }
    )
}.let { if (optional) it + ("optional" to true) else it }

private fun Argument.raw(): Any = when (this) {
    is Argument.Text -> value
    is Argument.Integer -> value
    is Argument.Group -> fields.mapValues { it.value.raw() }
}

private fun Outcome.fields(): Obj = when (this) {
    is Outcome.NeedsInput -> mapOf("status" to "needs_input", "question" to question, "draft" to draft)
    is Outcome.NeedsConsent -> mapOf("status" to "needs_consent", "question" to question, "draft" to draft)
    is Outcome.Running -> mapOf("status" to "running")
    is Outcome.Succeeded -> mapOf("status" to "succeeded", "evidence" to evidence.fields())
    is Outcome.HandedOff -> mapOf("status" to "handed_off", "destination" to destination)
    is Outcome.Failed -> mapOf("status" to "failed", "reason" to reason)
    Outcome.Cancelled -> mapOf("status" to "cancelled")
    Outcome.Unknown -> mapOf("status" to "unknown")
}

private fun Evidence.fields(): Obj = when (this) {
    is Evidence.Scheduled -> mapOf(
        "event" to "reminder.scheduled",
        "triggerAt" to triggerAt.format(DateTimeFormatter.ISO_OFFSET_DATE_TIME),
        "precision" to precision.wire()
    )
    is Evidence.Receipt -> mapOf("event" to "receipt", "reference" to reference)
}
