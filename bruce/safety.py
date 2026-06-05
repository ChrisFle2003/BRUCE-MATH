from __future__ import annotations

from typing import Any


SAFE_SHUTDOWN_TEXT_DE = (
    "Ich kann diese Eingabe mit den vorhandenen Modulen nicht sicher beantworten.\n\n"
    "Grund:\n{reason}\n\n"
    "Naechster sinnvoller Schritt:\n"
    "Neues Modul anlegen oder Eingabe genauer formulieren."
)

SAFE_SHUTDOWN_TEXT_EN = (
    "I cannot answer this input safely with the available modules.\n\n"
    "Reason:\n{reason}\n\n"
    "Next useful step:\n"
    "Create a new module or reformulate the input more precisely."
)

ERROR_CODES = {
    "INVALID_INPUT": "INVALID_INPUT",
    "LANGUAGE_UNKNOWN": "LANGUAGE_UNKNOWN",
    "SUBJECT_UNKNOWN": "SUBJECT_UNKNOWN",
    "INTENT_UNKNOWN": "INTENT_UNKNOWN",
    "MODULE_NOT_FOUND": "MODULE_NOT_FOUND",
    "TEMPLATE_NOT_FOUND": "TEMPLATE_NOT_FOUND",
    "FORMULA_VERSION_MISSING": "FORMULA_VERSION_MISSING",
    "EXPRESSION_INVALID": "EXPRESSION_INVALID",
    "TOOL_FAILED": "TOOL_FAILED",
    "VERIFICATION_FAILED": "VERIFICATION_FAILED",
    "DIVISION_BY_ZERO": "DIVISION_BY_ZERO",
    "SAFE_SHUTDOWN": "SAFE_SHUTDOWN",
}


def safe_shutdown_template(language: str) -> str:
    if language == "en":
        return SAFE_SHUTDOWN_TEXT_EN
    return SAFE_SHUTDOWN_TEXT_DE


def localized_reason(error_code: str, language: str, default_reason: str) -> str:
    if language != "en":
        return default_reason
    reason_by_code_en = {
        "INVALID_INPUT": "Input is empty.",
        "LANGUAGE_UNKNOWN": "Language not recognized.",
        "SUBJECT_UNKNOWN": "Subject area not recognized.",
        "INTENT_UNKNOWN": "Intent is unclear.",
        "MODULE_NOT_FOUND": "No matching module found.",
        "TEMPLATE_NOT_FOUND": "Template is missing.",
        "FORMULA_VERSION_MISSING": "Formula version is missing.",
        "EXPRESSION_INVALID": "Expression is invalid.",
        "TOOL_FAILED": "Calculator failed.",
        "VERIFICATION_FAILED": "Verification failed.",
        "DIVISION_BY_ZERO": "Division by zero is not allowed.",
        "SAFE_SHUTDOWN": "Safe shutdown triggered.",
    }
    return reason_by_code_en.get(error_code, default_reason)


def apply_safe_shutdown(
    trace: dict[str, Any],
    error_code: str,
    reason: str,
    language: str = "de",
    failed_at: str = "unknown",
) -> str:
    trace["error"] = {"code": error_code, "message": reason}
    trace["error_code"] = error_code
    trace["status"] = "safe_shutdown"
    trace["failed_at"] = failed_at
    trace["safe_shutdown_reason"] = error_code
    trace["result"] = None
    trace["verification"] = {"status": "not_reached"}
    trace["claim_scope"] = "no_claim_safe_shutdown"
    localized = localized_reason(error_code=error_code, language=language, default_reason=reason)
    trace["error"]["message"] = localized
    output = safe_shutdown_template(language=language).format(reason=localized)
    trace["output"] = output
    return output
