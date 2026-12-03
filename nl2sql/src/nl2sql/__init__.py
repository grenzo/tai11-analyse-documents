"""Moteur Text-to-SQL du TAI 11 (paquet autonome, testable sans le web)."""

from nl2sql.contract import CONTRACT_VERSION, QuestionRequest, QuestionResponse
from nl2sql.engine import Engine, EngineError

__all__ = ["CONTRACT_VERSION", "Engine", "EngineError", "QuestionRequest", "QuestionResponse"]
