# messageengine/consumer/limit_utils.py
from datetime import datetime, timedelta
from typing import Optional, Dict

from sqlalchemy import and_, func, or_
from models.transaction_models import (
    DigiCommSenderIdentity,
    DigiCommLimitOverride,
    DigiCommLimitProfileRule,
    DigiCommLimitProfile,
    STPNotificationLogs,
    STPChannels,
    SYSMessageMetrics,
)


def get_sender_identity(session, organization_id: int, channel: str, provider: str, requested_sender_key: Optional[str] = None) -> Optional[Dict]:
    """Return the active sender identity matching the provider/channel/org. If requested_sender_key is provided, try to match it."""
    q = session.query(DigiCommSenderIdentity).filter(
        DigiCommSenderIdentity.OrganizationId == organization_id,
        DigiCommSenderIdentity.ChannelId == channel,
        DigiCommSenderIdentity.ProviderId == provider,
        DigiCommSenderIdentity.IsActive == True,
    )
    if requested_sender_key:
        q = q.filter(DigiCommSenderIdentity.SenderKey == requested_sender_key)
    sender = q.order_by(DigiCommSenderIdentity.RecId.desc()).first()
    if not sender and requested_sender_key:
        # fallback to any active sender for this provider/channel
        sender = (
            session.query(DigiCommSenderIdentity)
            .filter(
                DigiCommSenderIdentity.OrganizationId == organization_id,
                DigiCommSenderIdentity.ChannelId == channel,
                DigiCommSenderIdentity.ProviderId == provider,
                DigiCommSenderIdentity.IsActive == True,
            )
            .order_by(DigiCommSenderIdentity.RecId.desc())
            .first()
        )
    if not sender:
        return None
    return {
        "sender_id": sender.DigiCommSenderId,
        "sender_key": sender.SenderKey,
        "sender_type": sender.SenderType,
        "meta": sender.MetaData,
        "display_name": sender.DisplayName,
    }


def _now():
    return datetime.utcnow()


def _period_start(period: str):
    now = _now()
    if period == "day":
        return datetime(now.year, now.month, now.day)
    if period == "month":
        return datetime(now.year, now.month, 1)
    if period == "year":
        return datetime(now.year, 1, 1)
    # fallback to epoch
    return datetime(1970, 1, 1)


def _count_sent_messages(session, organization_id: int, channel: str, provider: Optional[str], since: datetime) -> int:
    """Count messages sent for org/channel since 'since'. Tries STPNotificationLogs first then SYSMessageMetrics as fallback."""
    # Try STPNotificationLogs join to STPChannels
    ch = session.query(STPChannels).filter(STPChannels.ChannelId == channel).first()
    count = 0
    if ch:
        try:
            count = (
                session.query(func.count(STPNotificationLogs.RecId))
                .filter(
                    STPNotificationLogs.OrganizationId == organization_id,
                    STPNotificationLogs.CreatedDatetime >= since,
                    STPNotificationLogs.ChannelRefRecId == ch.RecId,
                    STPNotificationLogs.NotificationsLogsStatus == 'sent',
                )
                .scalar()
            )
            if count is not None:
                return int(count)
        except Exception:
            # ignore and fallback
            pass

    # Fallback: use SYSMessageMetrics by CreatedDatetime and OrganizationId
    try:
        count = (
            session.query(func.count(SYSMessageMetrics.RecId))
            .filter(
                SYSMessageMetrics.OrganizationId == organization_id,
                SYSMessageMetrics.CreatedDatetime >= since,
            )
            .scalar()
        )
        return int(count or 0)
    except Exception:
        return 0


def get_effective_limits(session, organization_id: int, channel: str, provider: Optional[str], sender_key: Optional[str] = None) -> Dict:
    """Return resolved limits dict with keys e.g. per_day, per_minute, per_month, etc.
    Priority: DigiCommLimitOverride (scope match + effective dates) -> DigiCommLimitProfileRule (sender/provider/tenant rules by priority)

    Returns a dict with: per_second, per_minute, per_hour, per_day, per_month, and metadata keys:
      - "source": 'override'|'profile_rule'|'none'
      - "scope_key": (value from rule/override ScopeKey)
      - "scope_id": the matched ScopeId (e.g., sender key or campaign id) or None
    """
    now = _now()

    # 1) Check overrides scoped to SenderId or Tenant etc
    overrides = (
        session.query(DigiCommLimitOverride)
        .filter(
            DigiCommLimitOverride.OrganizationId == organization_id,
            DigiCommLimitOverride.ChannelId == channel,
            DigiCommLimitOverride.IsActive == True,
            # Effective window
            or_(DigiCommLimitOverride.EffectiveFrom == None, DigiCommLimitOverride.EffectiveFrom <= now),
            or_(DigiCommLimitOverride.EffectiveTo == None, DigiCommLimitOverride.EffectiveTo >= now),
        )
        .order_by(DigiCommLimitOverride.RecId.desc())
        .all()
    )
    # Filter overrides by provider and scope
    for ov in overrides:
        if ov.ScopeKey == 'SenderId' and sender_key and ov.ScopeId == sender_key:
            return {"per_day": ov.PerDay, "per_minute": ov.PerMinute, "per_month": ov.PerMonth, "per_second": ov.PerSecond, "per_hour": ov.PerHour, "source": "override", "scope_key": ov.ScopeKey, "scope_id": ov.ScopeId}
        if ov.ScopeKey == 'Tenant':
            return {"per_day": ov.PerDay, "per_minute": ov.PerMinute, "per_month": ov.PerMonth, "per_second": ov.PerSecond, "per_hour": ov.PerHour, "source": "override", "scope_key": ov.ScopeKey, "scope_id": None}
        if ov.ProviderId and provider and ov.ProviderId == provider:
            return {"per_day": ov.PerDay, "per_minute": ov.PerMinute, "per_month": ov.PerMonth, "per_second": ov.PerSecond, "per_hour": ov.PerHour, "source": "override", "scope_key": "Provider", "scope_id": ov.ProviderId}

    # 2) Check limit profile rules (DigiCommLimitProfileRule) joined with profile category
    rules = (
        session.query(DigiCommLimitProfileRule)
        .join(DigiCommLimitProfile, DigiCommLimitProfileRule.ProfileId == DigiCommLimitProfile.RecId)
        .filter(
            DigiCommLimitProfileRule.OrganizationId == organization_id,
            DigiCommLimitProfileRule.ChannelId == channel,
            DigiCommLimitProfileRule.IsActive == True,
            DigiCommLimitProfile.IsActive == True,
        )
        .order_by(DigiCommLimitProfileRule.Priority.desc(), DigiCommLimitProfileRule.RecId.desc())
        .all()
    )

    # try to find most specific rule
    for r in rules:
        if r.ScopeKey == 'SenderId' and sender_key and r.ScopeId == sender_key:
            return {"per_day": r.PerDay, "per_minute": r.PerMinute, "per_month": r.PerMonth, "per_second": r.PerSecond, "per_hour": r.PerHour, "source": "profile_rule", "scope_key": r.ScopeKey, "scope_id": r.ScopeId}
        if r.ScopeKey == 'Tenant':
            return {"per_day": r.PerDay, "per_minute": r.PerMinute, "per_month": r.PerMonth, "per_second": r.PerSecond, "per_hour": r.PerHour, "source": "profile_rule", "scope_key": r.ScopeKey, "scope_id": None}
        if r.ProviderId and provider and r.ProviderId == provider:
            return {"per_day": r.PerDay, "per_minute": r.PerMinute, "per_month": r.PerMonth, "per_second": r.PerSecond, "per_hour": r.PerHour, "source": "profile_rule", "scope_key": "Provider", "scope_id": r.ProviderId}

    # No rules found: return empty limits (means unlimited)
    return {"per_day": None, "per_minute": None, "per_month": None, "per_second": None, "per_hour": None, "source": "none", "scope_key": None, "scope_id": None}


def is_sending_allowed(session, organization_id: int, channel: str, provider: Optional[str], sender_key: Optional[str], amount: int = 1) -> (bool, Dict):
    """Return (allowed, info) — info includes limits and current usage. """
    limits = get_effective_limits(session, organization_id, channel, provider, sender_key)

    now = _now()

    # Day check
    if limits.get("per_day"):
        start = _period_start("day")
        used = _count_sent_messages(session, organization_id, channel, provider, since=start)
        if used + amount > (limits.get("per_day") or 0):
            return False, {"limits": limits, "used_day": used}

    # Month
    if limits.get("per_month"):
        start = _period_start("month")
        used = _count_sent_messages(session, organization_id, channel, provider, since=start)
        if used + amount > (limits.get("per_month") or 0):
            return False, {"limits": limits, "used_month": used}

    # Hour / second checks could be added similarly

    return True, {"limits": limits}
