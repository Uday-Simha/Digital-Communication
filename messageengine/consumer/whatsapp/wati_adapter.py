# # wati_adapter.py
from typing import Tuple, Dict, Any, Optional
import httpx
import mimetypes
from io import BytesIO

class WATIProvider:
    def __init__(self, api_key: str, cookie: str, tenant_id: str, from_number: str):
        self.api_key = api_key
        self.cookie = cookie
        self.tenant_id = tenant_id
        self.from_number = from_number
        self.base_url = f"https://live-mt-server.wati.io/{tenant_id}/api/v1"

    def _get_headers(self):
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Cookie': self.cookie
        }

    async def send(
        self,
        to: str,
        content: Dict[str, Any]
    ) -> Tuple[Optional[str], Dict[str, Any]]:
        """
        Send WhatsApp message via WATI
        Returns: (message_id, raw_response)
        On failure, returns (None, {"error": ...})
        """
        to = to.lstrip('+')
        headers = self._get_headers()
        print(f"Sending WhatsApp to {to} with content: {content}")

        try:
            # 🟣 Media Message
            if content.get("media_url"):
                url = f"{self.base_url}/sendSessionFile/{to}"
                caption = content.get("caption", "")
                message_text = content.get("text", "")

                try:
                    async with httpx.AsyncClient() as download_client:
                        file_response = await download_client.get(content["media_url"])
                        file_response.raise_for_status()
                        file_bytes = file_response.content

                    file_name = content["media_url"].split("?")[0].split("/")[-1]
                    mime_type, _ = mimetypes.guess_type(file_name)
                    if not mime_type:
                        mime_type = "application/octet-stream"

                    files = {"file": (file_name, BytesIO(file_bytes), mime_type)}
                    data = {"messageText": message_text or caption, "caption": caption}

                    async with httpx.AsyncClient(timeout=60) as client:
                        response = await client.post(url, headers=headers, data=data, files=files)
                        print(f"Response status: {response.status_code}, body: {response.text}")

                except Exception as e:
                    print(f"❌ Failed to send media message: {e}")
                    return None, {"error": str(e)}

            # 🟢 Text Message
            elif content.get("text"):
                url = f"{self.base_url}/sendSessionMessage/{to}"
                payload = {"messageText": content["text"]}
                async with httpx.AsyncClient(timeout=15) as client:
                    response = await client.post(url, headers=headers, data=payload)

            # 🔵 Button Message
            elif content.get("button_url"):
                url = f"{self.base_url}/sendSessionMessage/{to}"
                payload = {
                    "messageText": f"Click here: {content['button_url']}",
                    "buttonText": content.get("button_text", "Click here")
                }
                async with httpx.AsyncClient(timeout=15) as client:
                    response = await client.post(url, headers=headers, json=payload)
            else:
                return None, {"error": "No valid content provided"}

            # 🧩 Parse Response
            try:
                response.raise_for_status()
                result = response.json()
            except Exception as e:
                return None, {"error": f"Invalid response: {str(e)}"}

            if not isinstance(result, dict):
                return None, {"error": "Unexpected response format"}

            if str(result.get("result")).lower() == "false":
                print(f"WATI reported failure: {result}")
                return None, result

            message_id = None
            if isinstance(result.get("message"), dict):
                message_id = result["message"].get("whatsappMessageId")

            if not message_id:
                print(f"No message ID in response: {result}")
                return None, result

            return message_id, result

        except httpx.HTTPStatusError as e:
            print(f"HTTP Error: {e.response.status_code}: {e.response.text[:200]}")
            return None, {"error": f"{e.response.status_code}: {e.response.text[:200]}"}

        except httpx.RequestError as e:
            print(f"Request failed: {str(e)}")
            return None, {"error": f"Request failed: {str(e)}"}

        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            return None, {"error": str(e)}




# from typing import Tuple, Dict, Any
# import httpx
# import base64
# import mimetypes
# from io import BytesIO
# from common.errors import RetryableError, NonRetryableError

# class WATIProvider:
#     def __init__(self, api_key: str, cookie: str, tenant_id: str, from_number: str):
#         self.api_key = api_key
#         self.cookie = cookie
#         self.tenant_id = tenant_id
#         self.from_number = from_number
#         self.base_url = f"https://live-mt-server.wati.io/{tenant_id}/api/v1"

#     def _get_headers(self):
#         return {
#             'Authorization': f'Bearer {self.api_key}',
#             'Cookie': self.cookie
#         }

#     async def send(self, 
#                   to: str,
#                   content: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
#         """
#         Send WhatsApp message via WATI
#         Returns: (message_id, raw_response)
#         """
#         # Strip any leading + from phone number
#         to = to.lstrip('+')
        
#         headers = self._get_headers()
#         print(f"Sending WhatsApp to {to} with content: {content}")
        
#         try:
#             if content.get("media_url"):  # Media message with URL
#                 url = f"{self.base_url}/sendSessionFile/{to}"
                
#                 caption = content.get("caption", "")
#                 message_text = content.get("text", "")

#                 print(f"Sending media message - URL: {url}, downloading from {content['media_url']}")

#                 try:
#                     # Step 1: Download file from the URL
#                     async with httpx.AsyncClient() as download_client:
#                         file_response = await download_client.get(content["media_url"])
#                         file_response.raise_for_status()
#                         file_bytes = file_response.content

#                     # Step 2: Guess MIME type based on file extension
#                     file_name = content["media_url"].split("?")[0].split("/")[-1]
#                     mime_type, _ = mimetypes.guess_type(file_name)
#                     if not mime_type:
#                         mime_type = "application/octet-stream"  # fallback

#                     print(f"Detected MIME type: {mime_type}")

#                     # Step 3: Prepare multipart form-data
#                     files = {
#                         "file": (file_name, BytesIO(file_bytes), mime_type)
#                     }

#                     data = {
#                         "messageText": message_text or caption,
#                         "caption": caption
#                     }

#                     print(f"Uploading to WATI - URL: {url}, filename: {file_name}, mime_type: {mime_type}")

#                     # Step 4: Send to WATI
#                     async with httpx.AsyncClient(timeout=60) as client:
#                         response = await client.post(url, headers=headers, data=data, files=files)
#                         print(f"Response status: {response.status_code}, body: {response.text}")

#                 except Exception as e:
#                     print(f"❌ Failed to send media message: {e}")
                    
#             elif content.get("text"):  # Text message
#                 print(f"Sending text message to {to}")
#                 url = f"{self.base_url}/sendSessionMessage/{to}"
#                 payload = {"messageText": content["text"]}

#                 print(f"Payload: {payload}, URL: {url}, Headers: {headers}")
                
#                 async with httpx.AsyncClient(timeout=15) as client:
#                     response = await client.post(url, headers=headers, data=payload)
#                     print(f"Response status: {response.status_code}, body: {response.text}")
                    
#             elif content.get("button_url"):  # Button message
#                 url = f"{self.base_url}/sendSessionMessage/{to}"
#                 payload = {
#                     "messageText": f"Click here: {content['button_url']}",
#                     "buttonText": content.get("button_text", "Click here")
#                 }
                
#                 async with httpx.AsyncClient(timeout=15) as client:
#                     response = await client.post(url, headers=headers, json=payload)
#             else:
#                 raise ValueError("No valid content provided")

#             response.raise_for_status()
#             result = response.json()
#             if not isinstance(result, dict):
#                 print(f"Unexpected response type: {type(result)}")
#                 return None, {"error": "Unexpected response format"}

#             if str(result.get("result")).lower() == "false":
#                 print(f"WATI reported failure: {result}")
#                 return None, result  # 👈 return None instead of raising

#             message_id = None
#             if isinstance(result.get("message"), dict):
#                 message_id = result["message"].get("whatsappMessageId")

#             if not message_id:
#                 print(f"No message ID in response: {result}")
#                 return None, result  # 👈 again, return None

#             return message_id, result 


#         except httpx.HTTPStatusError as e:
#             if e.response.status_code in (429, 500, 502, 503, 504):
#                 raise RetryableError(f"{e.response.status_code}: {e.response.text[:200]}")
#             raise NonRetryableError(f"{e.response.status_code}: {e.response.text[:200]}")
        
#         except httpx.RequestError as e:
#             raise RetryableError(f"Request failed: {str(e)}")


            
#             # if result.get("result") == "False":
#             #     raise NonRetryableError(f"WATI Error: {result.get('info', 'Unknown error')}")

#             # # Extract message ID from response
#             # print(f"WATI send response: {result}")
#             # message_id = result.get("message", {}).get("whatsappMessageId") or None
#             # if not message_id:
#             #     raise NonRetryableError("No message ID in response")

#             # return message_id, result