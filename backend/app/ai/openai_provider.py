import json
from typing import Any

import httpx

from app.ai.base import AIProvider, TicketForTriage, TriageResult
from app.models import AssignedTeam, Category, Priority


class OpenAICompatibleProvider(AIProvider):
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    def triage(self, ticket: TicketForTriage, prompt_template: str, prompt_version: str) -> TriageResult:
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": prompt_template},
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "ticket_id": ticket.ticket_id,
                            "customer_plan": ticket.customer_plan,
                            "subject": ticket.subject,
                            "message": ticket.message,
                            "channel": ticket.channel,
                            "created_at": ticket.created_at.isoformat(),
                        }
                    ),
                },
            ],
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        with httpx.Client(timeout=30) as client:
            response = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
        body = response.json()
        content = body["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        return self._normalize_result(parsed, prompt_version, body)

    def _normalize_result(self, parsed: dict[str, Any], prompt_version: str, body: dict[str, Any]) -> TriageResult:
        category = self._enum_value(parsed.get("category"), Category, Category.GENERAL_SUPPORT.value)
        priority = self._enum_value(parsed.get("priority"), Priority, Priority.MEDIUM.value)
        assigned_team = self._enum_value(parsed.get("assigned_team"), AssignedTeam, AssignedTeam.SUPPORT.value)
        confidence = float(parsed.get("confidence_score", 0.65))
        token_estimate = int(body.get("usage", {}).get("total_tokens") or parsed.get("token_estimate") or 0)
        return TriageResult(
            category=category,
            priority=priority,
            assigned_team=assigned_team,
            summary=str(parsed.get("summary") or "Support ticket requires review."),
            suggested_reply=str(parsed.get("suggested_reply") or "Hi, thanks for reaching out. We are reviewing this now."),
            confidence_score=max(0.0, min(confidence, 1.0)),
            model=str(body.get("model") or self.model),
            prompt_version=prompt_version,
            token_estimate=token_estimate,
        )

    def _enum_value(self, value: Any, enum_cls: type, default: str) -> str:
        if value is None:
            return default
        normalized = str(value)
        for member in enum_cls:
            if normalized == member.value or normalized == member.name:
                return member.value
        return default
