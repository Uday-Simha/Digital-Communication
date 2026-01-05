# consumer/brevo_adapter.py
import httpx
from typing import Tuple, Dict, Any, List, Optional
from common.errors import RetryableError, NonRetryableError

class BrevoEmail:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.url = "https://api.brevo.com/v3/smtp/email"

    async def send(self, to: str, subject: str, html: str, from_email: str, cc=None, bcc=None,attachments: Optional[List[Dict[str, str]]] = None) -> Tuple[str, Dict[str, Any]]:
        print("Sending email via Brevo to:", to)
        headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json"
        }
        
        # Build base payload
        payload = {
            "sender": {"email": from_email},
            "to": [{"email": to}],
            "subject": subject,
            "htmlContent": html
        }

        # Add cc if provided
        if cc:
            if isinstance(cc, str):
                payload["cc"] = [{"email": cc}]
            elif isinstance(cc, (list, tuple)):
                payload["cc"] = [{"email": email} for email in cc]

        # Add bcc if provided
        if bcc:
            if isinstance(bcc, str):
                payload["bcc"] = [{"email": bcc}]
            elif isinstance(bcc, (list, tuple)):
                payload["bcc"] = [{"email": email} for email in bcc]

        if attachments:
            payload["attachment"] = attachments        

        # print("payload:", payload)
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(self.url, headers=headers, json=payload)
            print("Response status:", resp.status_code)
            print("Response body:", resp.text)
        # parse body if possible
        try:
            body = resp.json()
        except Exception:
            body = {}

        if resp.status_code in (200, 201):
            # Brevo returns messageId in body (example: {"messageId":"<...>"})
            provider_message_id = body.get("messageId") or body.get("id") or body.get("message_id") or "accepted"
            return provider_message_id, body
        if resp.status_code in (429, 500, 502, 503, 504):
            raise RetryableError(f"{resp.status_code}: {resp.text[:200]}")
        raise NonRetryableError(f"{resp.status_code}: {resp.text[:200]}")
