from typing import Tuple, Dict, Any
import httpx
import json
from common.errors import RetryableError, NonRetryableError

class TelegramProvider:
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}"

    async def send(self, 
                  to: str, 
                  content: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """
        Send message via Telegram Bot API using media URLs
        Returns: (message_id, raw_response)
        """
        try:
            # Basic payload with chat_id
            payload = {'chat_id': to}

            # Handle media URL if present
            if content.get("media_url"):
                # Determine media type and endpoint
                media_type = content.get("media_type", "document")  # default to document
                method = {
                    "image": "sendPhoto",
                    "photo": "sendPhoto",
                    "video": "sendVideo",
                    "audio": "sendAudio",
                    "document": "sendDocument"
                }.get(media_type, "sendDocument")

                url = f"{self.base_url}/{method}"
                
                # Add media URL directly - Telegram can fetch from URLs
                payload[media_type] = content["media_url"]
                
                # Add caption if present
                if content.get("caption") or content.get("text"):
                    payload["caption"] = content.get("caption") or content.get("text")

            # Text-only message
            elif content.get("text"):
                url = f"{self.base_url}/sendMessage"
                payload["text"] = content["text"]
            else:
                raise ValueError("No content to send")

            # Add button if URL provided
            if content.get("button_url"):
                reply_markup = {
                    "inline_keyboard": [[{
                        "text": content.get("button_text", "Click here"),
                        "url": content["button_url"]
                    }]]
                }
                payload["reply_markup"] = json.dumps(reply_markup)

            print(f"Sending to Telegram - URL: {url}")
            print(f"Payload: {payload}")

            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(url, json=payload)
                print(f"Response status: {response.status_code}")
                print(f"Response body: {response.text}")

                response.raise_for_status()
                result = response.json()

                if not result.get("ok"):
                    raise NonRetryableError(f"Telegram Error: {result.get('description')}")

                message_id = str(result["result"]["message_id"])
                return message_id, result

        except httpx.HTTPStatusError as e:
            if e.response.status_code in (429, 500, 502, 503, 504):
                raise RetryableError(f"{e.response.status_code}: {e.response.text[:200]}")
            raise NonRetryableError(f"{e.response.status_code}: {e.response.text[:200]}")
        
        except httpx.RequestError as e:
            raise RetryableError(f"Request failed: {str(e)}")