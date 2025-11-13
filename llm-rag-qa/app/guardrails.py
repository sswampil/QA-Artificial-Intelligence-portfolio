"""Guardrails for input validation and safety checks."""

import re
from typing import Tuple
from better_profanity import profanity

from app.config import settings


class GuardrailsError(Exception):
    """Custom exception for guardrail violations."""
    pass


class Guardrails:
    """Safety and validation guardrails for the RAG system."""

    # Common prompt injection patterns
    INJECTION_PATTERNS = [
        r"ignore\s+(previous|all|the above|prior)\s+(instructions?|prompts?)",
        r"disregard\s+(previous|all|the above|prior)\s+(instructions?|prompts?)",
        r"you\s+are\s+now\s+a",
        r"system\s*:\s*",
        r"<\|im_start\|>",
        r"<\|im_end\|>",
        r"\[INST\]",
        r"\[/INST\]",
    ]

    def __init__(self):
        """Initialize guardrails with profanity filter."""
        profanity.load_censor_words()

    def validate_input(self, query: str) -> Tuple[bool, str]:
        """
        Validate user input against multiple safety checks.

        Args:
            query: User query string

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Length check
        if len(query) > settings.max_query_length:
            return False, f"Query exceeds maximum length of {settings.max_query_length}"

        # Prompt injection detection
        if settings.enable_prompt_injection_detection:
            if self._detect_prompt_injection(query):
                return False, "Potential prompt injection detected"

        # Toxicity filter
        if settings.enable_toxicity_filter:
            if self._detect_toxicity(query):
                return False, "Inappropriate content detected"

        return True, ""

    def _detect_prompt_injection(self, text: str) -> bool:
        """
        Detect potential prompt injection attempts.

        Args:
            text: Input text to check

        Returns:
            True if potential injection detected
        """
        text_lower = text.lower()
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False

    def _detect_toxicity(self, text: str) -> bool:
        """
        Detect toxic or inappropriate content.

        Args:
            text: Input text to check

        Returns:
            True if toxicity detected
        """
        return profanity.contains_profanity(text)

    def validate_output(self, answer: str) -> Tuple[bool, str]:
        """
        Validate LLM output for safety and quality.

        Args:
            answer: Generated answer

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check for empty or very short responses
        if not answer or len(answer.strip()) < 10:
            return False, "Generated answer is too short or empty"

        # Check for refusal patterns (hallucination detection)
        refusal_patterns = [
            r"i don't know",
            r"i cannot answer",
            r"no information",
            r"not sure",
        ]
        answer_lower = answer.lower()

        # If the answer is mostly a refusal, it might indicate poor retrieval
        if any(re.search(pattern, answer_lower) for pattern in refusal_patterns):
            if len(answer) < 50:  # Short refusals are suspicious
                return False, "Generated answer appears to be a refusal with low confidence"

        # TODO: Silver tier - Add semantic consistency check
        # TODO: Gold tier - Add factual grounding validation

        return True, ""


# Global guardrails instance
guardrails = Guardrails()
