from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass

import httpx

from services.llm_gateway.app.auth.device_flow_service import COPILOT_HEADERS
from services.llm_gateway.app.auth.token_manager import CopilotTokenManager
from services.llm_gateway.app.providers.base import (
    ProviderClassifyResult,
    ProviderInvocationError,
)
from services.llm_gateway.app.providers.deterministic import DeterministicProvider

logger = logging.getLogger(__name__)

_DEFAULT_COPILOT_BASE_URL = "https://api.individual.githubcopilot.com"


@dataclass(frozen=True)
class CopilotProvider:
    provider_id: str
    token_manager: CopilotTokenManager
    fallback_provider: DeterministicProvider

    def _build_chat_messages(
        self,
        *,
        text: str,
        labels: list[str],
        system_prompt: str | None,
    ) -> list[dict[str, str]]:
        system_content = system_prompt or (
            "You are a text classification assistant. "
            "Select exactly one label from the provided labels. "
            "Respond with ONLY a JSON object: {\"label\": \"<LABEL>\", \"confidence\": <0.0-1.0>}"
        )
        user_content = (
            f"Classify the following text into one of these labels: {', '.join(labels)}\n\n"
            f"Text: {text}\n\n"
            f"Respond with ONLY a JSON object: {{\"label\": \"<LABEL>\", \"confidence\": <0.0-1.0>}}"
        )
        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
        ]

    def _parse_llm_response(
        self,
        raw_content: str,
        labels: list[str],
    ) -> tuple[str, float]:
        """Extract label + confidence from the LLM response text."""
        clean = raw_content.strip()
        # Try to extract JSON from the response (may be wrapped in markdown)
        if "```" in clean:
            for block in clean.split("```"):
                stripped = block.strip()
                if stripped.startswith("json"):
                    stripped = stripped[4:].strip()
                if stripped.startswith("{"):
                    clean = stripped
                    break

        try:
            parsed = json.loads(clean)
            label = str(parsed.get("label", "")).strip().upper()
            confidence = float(parsed.get("confidence", 0.85))
            confidence = max(0.0, min(1.0, confidence))
            if label in [l.upper() for l in labels]:
                # Return the original-cased label
                for original in labels:
                    if original.upper() == label:
                        return original, confidence
            return labels[0], confidence
        except (json.JSONDecodeError, ValueError, TypeError):
            # Fallback: check if any label appears in the raw text
            upper_content = clean.upper()
            for lbl in labels:
                if lbl.upper() in upper_content:
                    return lbl, 0.75
            return labels[0] if labels else "UNKNOWN", 0.5

    def classify(
        self,
        *,
        text: str,
        labels: list[str],
        model: str | None,
        system_prompt: str | None = None,
    ) -> ProviderClassifyResult:
        token_state = self.token_manager.get_access_token()
        if not token_state.access_token:
            raise ProviderInvocationError("copilot_token_unavailable")

        # Check if the token is the placeholder
        if token_state.access_token == "CHANGE_ME":
            raise ProviderInvocationError("copilot_token_placeholder")

        # Resolve base URL: token-derived > env COPILOT_BASE_URL > default
        base_url = (
            token_state.api_base_url
            or os.environ.get("COPILOT_BASE_URL")
            or _DEFAULT_COPILOT_BASE_URL
        )
        endpoint = f"{base_url.rstrip('/')}/chat/completions"

        messages = self._build_chat_messages(
            text=text, labels=labels, system_prompt=system_prompt,
        )
        request_body = {
            "model": model or "gpt-4o",
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 256,
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(
                    endpoint,
                    json=request_body,
                    headers={
                        "Authorization": f"Bearer {token_state.access_token}",
                        "Content-Type": "application/json",
                        **COPILOT_HEADERS,
                    },
                )
                resp.raise_for_status()
                body = resp.json()

            raw_content = body["choices"][0]["message"]["content"]
            label, confidence = self._parse_llm_response(raw_content, labels)

            return ProviderClassifyResult(
                label=label,
                confidence=confidence,
                rationale=f"copilot_live_response|model={model}",
                provider=self.provider_id,
                model=model,
            )

        except httpx.HTTPStatusError as exc:
            logger.warning(
                "Copilot API returned %s: %s",
                exc.response.status_code,
                exc.response.text[:200],
            )
            raise ProviderInvocationError(
                f"copilot_api_error:{exc.response.status_code}"
            ) from exc
        except httpx.TimeoutException as exc:
            logger.warning("Copilot API timed out: %s", exc)
            raise ProviderInvocationError("copilot_api_timeout") from exc
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            logger.warning("Failed to parse Copilot API response: %s", exc)
            raise ProviderInvocationError(
                f"copilot_response_parse_error:{exc}"
            ) from exc
        except Exception as exc:
            logger.warning("Unexpected Copilot API error: %s", exc)
            raise ProviderInvocationError(
                f"copilot_unexpected_error:{exc}"
            ) from exc

