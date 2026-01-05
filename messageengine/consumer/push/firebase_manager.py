# consumer/firebase_manager.py

import json
import firebase_admin
from firebase_admin import credentials

from sqlalchemy import select
from database import AsyncSessionLocal
from models.transaction_models import STPORGProviderConnectionDetails, STPProvider
import logging

LOG = logging.getLogger(__name__)

FIREBASE_APPS = {}
FIREBASE_CREDS = {}


def safe_json_load(value):
    """
    Safely load JSON, even when double-encoded.
    Handles:
      - dict (return directly)
      - JSON string
      - Double-encoded JSON string
    """
    if isinstance(value, dict):
        return value

    if isinstance(value, str):
        try:
            obj = json.loads(value)
        except:
            return None

        # If json.loads returns a string → decode again
        if isinstance(obj, str):
            try:
                return json.loads(obj)
            except:
                return obj

        return obj

    return None


async def load_firebase_app(channel: str, provider: str, organization_id: int):

    print(f"Loading Firebase app for Org {organization_id}", channel, provider)

    if organization_id in FIREBASE_APPS:
        return FIREBASE_APPS[organization_id]

    async with AsyncSessionLocal() as session:
        try:
            result = await session.execute(
                select(STPORGProviderConnectionDetails)
                .join(
                    STPProvider,
                    STPProvider.ProviderId == STPORGProviderConnectionDetails.ProviderId
                )
                .where(
                    STPProvider.ChannelId == channel,
                    STPORGProviderConnectionDetails.ProviderId == provider,
                    STPORGProviderConnectionDetails.OrganizationId == organization_id,
                    STPORGProviderConnectionDetails.IsActive == True
                )
            )

            row = result.scalar_one_or_none()
            if not row:
                LOG.error(f"No Firebase provider credentials for Org {organization_id}")
                return None

            # --------------------------------------
            # 1️⃣ Load payloadData (already dict)
            # --------------------------------------
            payload = row.payloadData
            if not isinstance(payload, dict):
                LOG.error(f"payloadData is NOT dict for Org {organization_id}")
                return None

            # --------------------------------------
            # 2️⃣ Load FIREBASE_KEY (dict or string)
            # --------------------------------------
            firebase_key_raw = payload.get("FIREBASE_KEY")
            print("FIREBASE_KEY RAW =", firebase_key_raw)

            creds_dict = safe_json_load(firebase_key_raw)
            if not creds_dict or not isinstance(creds_dict, dict):
                LOG.error(f"FIREBASE_KEY invalid or not dict for Org {organization_id}")
                return None

            # --------------------------------------
            # 3️⃣ Fix private_key newlines
            # --------------------------------------
            if "private_key" not in creds_dict:
                LOG.error(f"private_key missing in FIREBASE_KEY for Org {organization_id}")
                return None

            creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")

            FIREBASE_CREDS[organization_id] = creds_dict

            # --------------------------------------
            # 4️⃣ Initialize Firebase App
            # --------------------------------------
            app_name = f"org_{organization_id}"

            cred = credentials.Certificate(creds_dict)
            firebase_app = firebase_admin.initialize_app(cred, name=app_name)

            FIREBASE_APPS[organization_id] = firebase_app

            LOG.info(f"Firebase initialized for org {organization_id}")
            return firebase_app

        except Exception as ex:
            LOG.exception(f"Failed to load Firebase for org {organization_id}: {ex}")
            return None
