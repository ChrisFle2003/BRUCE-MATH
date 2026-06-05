from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .calculator import (
    EXPR_NUMBER_PATTERN,
    NUMBER_PATTERN,
    evaluate_expression_no_eval,
    execute_operation,
    extract_expression_candidate,
    extract_operation_and_slots,
    normalize_math_input,
    normalize_result,
    normalize_slots,
    numbers_equal,
    parse_number,
    tokenize_expression,
    to_rpn,
    eval_rpn,
)
from .language import detect_intent, detect_language, detect_language_hint, detect_subject
from .module_loader import (
    iter_module_candidates,
    load_json,
    module_priority,
    resolve_formula,
    resolve_module,
    resolve_template,
    select_template_id,
)
from .safety import ERROR_CODES, apply_safe_shutdown, localized_reason, safe_shutdown_template
from .template_engine import render_template
from .trace_logger import (
    build_base_trace,
    generate_trace_id,
    list_trace_records as list_trace_records_impl,
    lookup_trace_by_id as lookup_trace_by_id_impl,
    persist_trace_append_only as persist_trace_append_only_impl,
)
from .verifier import verify_result

@dataclass
class ProcessResult:
    output: str
    trace: dict[str, Any]


class BruceCore:
    """Minimal deterministic BRUCE pipeline for arithmetic MVP."""

    def __init__(self, repo_root: Path | None = None, decimal_style: str = "dot") -> None:
        self.repo_root = repo_root or Path(__file__).resolve().parent.parent
        if decimal_style not in {"dot", "comma", "auto"}:
            raise ValueError("decimal_style must be 'dot', 'comma', or 'auto'")
        self.decimal_style = decimal_style

    def process(self, user_input: Any) -> ProcessResult:
        trace = self._base_trace(user_input if isinstance(user_input, str) else user_input)
        if not isinstance(user_input, str):
            trace["normalized_input"] = ""
            language_hint = "de"
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["INVALID_INPUT"],
                reason="Eingabe muss Text sein.",
                language=language_hint,
                failed_at="input_validation",
            )

        clean_input = user_input.strip()
        trace["normalized_input"] = normalize_math_input(clean_input) if clean_input else ""
        language_hint = detect_language_hint(clean_input)

        if not clean_input:
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["INVALID_INPUT"],
                reason="Eingabe ist leer.",
                language=language_hint,
                failed_at="input_validation",
            )

        language = detect_language(clean_input)
        trace["language"] = language
        trace["language_code"] = language.get("detected", "unknown")
        if language["detected"] == "unknown":
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["LANGUAGE_UNKNOWN"],
                reason="Sprache nicht erkannt.",
                language=language_hint,
                failed_at="language_detection",
            )
        detected_language = str(language["detected"])

        subject = detect_subject(clean_input)
        trace["subject"] = subject
        trace["subject_code"] = subject.get("detected", "unknown")
        if subject["detected"] == "unknown":
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["SUBJECT_UNKNOWN"],
                reason="Fachbereich nicht erkannt.",
                language=detected_language,
                failed_at="subject_detection",
            )

        intent = detect_intent(clean_input, subject["detected"])
        trace["intent"] = intent
        trace["intent_code"] = intent.get("detected", "unknown")
        if intent["detected"] == "unknown":
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["INTENT_UNKNOWN"],
                reason="Intent unklar.",
                language=detected_language,
                failed_at="intent_detection",
            )

        operation_slots = extract_operation_and_slots(clean_input)
        expression_result: int | float | None = None
        if operation_slots is None:
            expression_candidate = extract_expression_candidate(clean_input)
            if expression_candidate is None:
                return self._safe_shutdown(
                    trace=trace,
                    error_code=ERROR_CODES["INTENT_UNKNOWN"],
                    reason="Rechenmuster nicht erkannt.",
                    language=detected_language,
                    failed_at="slot_extraction",
                )
            try:
                expression_result = evaluate_expression_no_eval(expression_candidate)
            except ZeroDivisionError:
                return self._safe_shutdown(
                    trace=trace,
                    error_code=ERROR_CODES["DIVISION_BY_ZERO"],
                    reason="Division durch 0 ist nicht erlaubt.",
                    language=detected_language,
                    failed_at="expression_evaluation",
                )
            except ValueError:
                return self._safe_shutdown(
                    trace=trace,
                    error_code=ERROR_CODES["EXPRESSION_INVALID"],
                    reason="Rechenausdruck ist ungueltig.",
                    language=detected_language,
                    failed_at="expression_evaluation",
                )
            operation = "expression_eval"
            raw_slots = {"expression": expression_candidate}
            slots = {"expression": expression_candidate}
        else:
            operation = operation_slots["operation"]
            raw_slots = operation_slots["slots"]
            try:
                slots = normalize_slots(operation=operation, raw_slots=raw_slots)
            except ValueError:
                return self._safe_shutdown(
                    trace=trace,
                    error_code=ERROR_CODES["TOOL_FAILED"],
                    reason="Slots konnten nicht normalisiert werden.",
                    language=detected_language,
                    failed_at="slot_normalization",
                )
        trace["operation"] = operation
        trace["raw_slots"] = dict(raw_slots)
        trace["slots"] = slots

        module = self._resolve_module(clean_input, operation)
        if module is None:
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["MODULE_NOT_FOUND"],
                reason="Kein passendes Modul gefunden.",
                language=detected_language,
                failed_at="module_resolution",
            )
        if module.get("status") != "active":
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["SAFE_SHUTDOWN"],
                reason="Passendes Modul ist nicht aktiv.",
                language=detected_language,
                failed_at="module_resolution",
            )

        trace["hierarchy_id"] = module.get("hierarchy_id")
        trace["module"] = {"id": module.get("id"), "version": module.get("version")}
        trace["module_id"] = module.get("id")

        formula = self._resolve_formula(formula_id=module.get("formula_id"), formula_version=module.get("formula_version"))
        if formula is None:
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["FORMULA_VERSION_MISSING"],
                reason="Formel-Version fehlt.",
                language=detected_language,
                failed_at="formula_resolution",
            )
        trace["formula"] = {"id": formula.get("formula_id"), "version": formula.get("version")}
        trace["formula_id"] = formula.get("formula_id")

        template_id = self._select_template_id(module, language.get("detected", "de"))
        template = self._resolve_template(template_id=template_id)
        if template is None:
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["TEMPLATE_NOT_FOUND"],
                reason="Template fehlt.",
                language=detected_language,
                failed_at="template_resolution",
            )
        trace["template"] = {"id": template.get("template_id"), "version": template.get("version")}
        trace["template_id"] = template.get("template_id")

        if operation == "expression_eval":
            result = expression_result
        else:
            try:
                a_value = parse_number(slots["a"])
                b_value = parse_number(slots["b"])
                result = execute_operation(operation, a_value, b_value)
            except ZeroDivisionError:
                return self._safe_shutdown(
                    trace=trace,
                    error_code=ERROR_CODES["DIVISION_BY_ZERO"],
                    reason="Division durch 0 ist nicht erlaubt.",
                    language=detected_language,
                    failed_at="tool_execution",
                )
            except Exception:
                return self._safe_shutdown(
                    trace=trace,
                    error_code=ERROR_CODES["TOOL_FAILED"],
                    reason="Calculator fehlgeschlagen.",
                    language=detected_language,
                    failed_at="tool_execution",
                )

        verified = self._verify_result(operation, slots, result, formula)
        if not verified:
            return self._safe_shutdown(
                trace=trace,
                error_code=ERROR_CODES["VERIFICATION_FAILED"],
                reason="Verifikation fehlgeschlagen.",
                language=detected_language,
                failed_at="verification",
            )

        normalized_result = normalize_result(result)
        rendered_result = self._format_result_for_output(
            normalized_result,
            language=trace["language"]["detected"],
        )

        trace["tool_call"] = {
            "tool": module.get("tool_required", "calculator"),
            "operation": module.get("operation", "multiply"),
            "result": normalized_result,
        }
        trace["result"] = normalized_result
        trace["verification"] = {"status": "ok"}
        trace["claim_scope"] = "verified_core_arithmetic_module"

        output_text = self._render_template(template, raw_slots, rendered_result)
        trace["output"] = output_text
        trace["status"] = "success"
        trace["failed_at"] = None
        trace["safe_shutdown_reason"] = None

        return ProcessResult(output=output_text, trace=trace)

    def _base_trace(self, user_input: str) -> dict[str, Any]:
        return build_base_trace(user_input)

    def _safe_shutdown(
        self,
        trace: dict[str, Any],
        error_code: str,
        reason: str,
        language: str = "de",
        failed_at: str = "unknown",
    ) -> ProcessResult:
        output = apply_safe_shutdown(
            trace=trace,
            error_code=error_code,
            reason=reason,
            language=language,
            failed_at=failed_at,
        )
        return ProcessResult(output=output, trace=trace)

    @staticmethod
    def _detect_language_hint(text: str) -> str:
        return detect_language_hint(text)

    @staticmethod
    def _safe_shutdown_template(language: str) -> str:
        return safe_shutdown_template(language)

    @staticmethod
    def _localized_reason(error_code: str, language: str, default_reason: str) -> str:
        return localized_reason(error_code, language, default_reason)

    @staticmethod
    def _trace_id() -> str:
        return generate_trace_id()

    @staticmethod
    def _detect_language(text: str) -> dict[str, Any]:
        return detect_language(text)

    @staticmethod
    def _detect_subject(text: str) -> dict[str, Any]:
        return detect_subject(text)

    @staticmethod
    def _detect_intent(text: str, subject: str) -> dict[str, Any]:
        return detect_intent(text, subject)

    @staticmethod
    def _extract_operation_and_slots(text: str) -> dict[str, Any] | None:
        return extract_operation_and_slots(text)

    @staticmethod
    def _normalize_math_input(text: str) -> str:
        return normalize_math_input(text)

    @staticmethod
    def _extract_expression_candidate(text: str) -> str | None:
        return extract_expression_candidate(text)

    @staticmethod
    def _select_template_id(module: dict[str, Any], language: str) -> str | None:
        return select_template_id(module, language)

    @staticmethod
    def _tokenize_expression(expression: str) -> list[str]:
        return tokenize_expression(expression)

    @staticmethod
    def _to_rpn(tokens: list[str]) -> list[str]:
        return to_rpn(tokens)

    @staticmethod
    def _eval_rpn(rpn: list[str]) -> int | float:
        return eval_rpn(rpn)

    @staticmethod
    def _evaluate_expression_no_eval(expression: str) -> int | float:
        return evaluate_expression_no_eval(expression)

    @staticmethod
    def _execute_operation(operation: str, a: int | float, b: int | float) -> int | float:
        return execute_operation(operation, a, b)

    @staticmethod
    def _verify_result(
        operation: str,
        slots: dict[str, Any],
        result: int | float | None,
        formula: dict[str, Any],
    ) -> bool:
        return verify_result(operation=operation, slots=slots, result=result, formula=formula)

    @staticmethod
    def _render_template(template: dict[str, Any], slots: dict[str, Any], result: int | float) -> str:
        return render_template(template=template, slots=slots, result=result)

    @staticmethod
    def _normalize_result(result: int | float) -> int | float:
        return normalize_result(result)

    def _format_result_for_output(self, result: int | float, language: str) -> int | str:
        if isinstance(result, int):
            return result
        text = str(result)
        style = self.decimal_style
        if style == "auto":
            style = "comma" if language == "de" else "dot"
        if style == "comma":
            return text.replace(".", ",")
        return text

    @staticmethod
    def _normalize_slots(operation: str, raw_slots: dict[str, Any]) -> dict[str, Any]:
        return normalize_slots(operation, raw_slots)

    @staticmethod
    def _parse_number(value: Any) -> int | float:
        return parse_number(value)

    @staticmethod
    def _numbers_equal(a: int | float, b: int | float) -> bool:
        return numbers_equal(a, b)

    @staticmethod
    def _load_json(path: Path) -> dict[str, Any] | None:
        return load_json(path)

    def _resolve_module(self, text: str, operation: str) -> dict[str, Any] | None:
        return resolve_module(repo_root=self.repo_root, text=text, operation=operation)

    def _iter_module_candidates(self) -> list[tuple[Path, dict[str, Any]]]:
        return iter_module_candidates(self.repo_root)

    @staticmethod
    def _module_priority(module: dict[str, Any]) -> int:
        return module_priority(module)

    def _resolve_formula(self, formula_id: str | None, formula_version: str | None) -> dict[str, Any] | None:
        return resolve_formula(repo_root=self.repo_root, formula_id=formula_id, formula_version=formula_version)

    def _resolve_template(self, template_id: str | None) -> dict[str, Any] | None:
        return resolve_template(repo_root=self.repo_root, template_id=template_id)

    def persist_trace_append_only(self, trace: dict[str, Any], trace_root: Path | None = None) -> Path:
        root = trace_root or (self.repo_root / "traces")
        return persist_trace_append_only_impl(trace=trace, trace_root=root)

    def _append_trace_index(self, trace_root: Path, trace: dict[str, Any], trace_path: Path) -> None:
        index_path = trace_root / "index.jsonl"
        record = {
            "trace_id": trace.get("trace_id"),
            "timestamp": trace.get("timestamp"),
            "status": trace.get("status"),
            "module_id": (trace.get("module") or {}).get("id"),
            "path": str(trace_path),
        }
        with index_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False))
            handle.write("\n")

    def lookup_trace_by_id(self, trace_id: str, trace_root: Path | None = None) -> dict[str, Any] | None:
        root = trace_root or (self.repo_root / "traces")
        return lookup_trace_by_id_impl(trace_id=trace_id, trace_root=root, repo_root=self.repo_root)

    def list_trace_records(
        self,
        trace_root: Path | None = None,
        status: str | None = None,
        day: str | None = None,
        module_id: str | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        root = trace_root or (self.repo_root / "traces")
        return list_trace_records_impl(
            trace_root=root,
            repo_root=self.repo_root,
            status=status,
            day=day,
            module_id=module_id,
            limit=limit,
        )


def process_query(
    user_input: str,
    repo_root: Path | None = None,
    decimal_style: str = "dot",
) -> dict[str, Any]:
    core = BruceCore(repo_root=repo_root, decimal_style=decimal_style)
    result = core.process(user_input)
    return {"output": result.output, "trace": result.trace}
