# messageengine/consumer/quota_manager.py
"""
Quota Ledger Manager:
- Tracks allocated/consumed/borrowed quota per period
- Flushes Redis usage to persistent DB at period end
- Recovers from DB on startup
- Manages debt carryover to next period
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
import logging

logger = logging.getLogger(__name__)


def get_period_boundary(period: str, reference_date: Optional[datetime] = None) -> Tuple[datetime, datetime]:
    """
    Return (period_start, period_end) for the given period.
    reference_date: datetime to calculate period for (default: now)
    """
    now = reference_date or datetime.utcnow()
    
    if period == "day":
        start = datetime(now.year, now.month, now.day)
        end = start + timedelta(days=1) - timedelta(milliseconds=1)
    elif period == "month":
        start = datetime(now.year, now.month, 1)
        if now.month == 12:
            end = datetime(now.year + 1, 1, 1) - timedelta(milliseconds=1)
        else:
            end = datetime(now.year, now.month + 1, 1) - timedelta(milliseconds=1)
    elif period == "year":
        start = datetime(now.year, 1, 1)
        end = datetime(now.year + 1, 1, 1) - timedelta(milliseconds=1)
    else:
        start = datetime(now.year, now.month, now.day)
        end = start + timedelta(days=1) - timedelta(milliseconds=1)
    
    return start, end


def get_or_create_ledger(
    session: Session,
    org_id: int,
    channel: str,
    provider: str,
    scope_type: str,
    scope_id: Optional[str],
    period: str,
    period_date: datetime,
    allocated: int,
) -> 'DigiCommQuotaLedger':
    """
    Get existing ledger entry or create new one for the period.
    Carries over debt from previous period if applicable.
    """
    from models.transaction_models import DigiCommQuotaLedger
    
    # Build unique key
    ledger_date = period_date.date() if hasattr(period_date, 'date') else period_date
    
    existing = session.query(DigiCommQuotaLedger).filter(
        DigiCommQuotaLedger.OrganizationId == org_id,
        DigiCommQuotaLedger.Channel == channel,
        DigiCommQuotaLedger.Provider == provider,
        DigiCommQuotaLedger.ScopeType == scope_type,
        DigiCommQuotaLedger.ScopeId == (scope_id or ""),
        DigiCommQuotaLedger.Period == period,
        DigiCommQuotaLedger.LedgerDate == ledger_date,
    ).first()
    
    if existing:
        return existing
    
    # Create new ledger: carry debt from previous period if applicable
    debt_carried_in = 0
    if period == "day":
        prev_date = ledger_date - timedelta(days=1)
        prev_ledger = session.query(DigiCommQuotaLedger).filter(
            DigiCommQuotaLedger.OrganizationId == org_id,
            DigiCommQuotaLedger.Channel == channel,
            DigiCommQuotaLedger.Provider == provider,
            DigiCommQuotaLedger.ScopeType == scope_type,
            DigiCommQuotaLedger.ScopeId == (scope_id or ""),
            DigiCommQuotaLedger.Period == period,
            DigiCommQuotaLedger.LedgerDate == prev_date,
        ).first()
        if prev_ledger and prev_ledger.DebtCarriedOut > 0:
            debt_carried_in = prev_ledger.DebtCarriedOut
    
    new_ledger = DigiCommQuotaLedger(
        OrganizationId=org_id,
        Channel=channel,
        Provider=provider,
        ScopeType=scope_type,
        ScopeId=scope_id or "",
        Period=period,
        LedgerDate=ledger_date,
        Allocated=allocated,
        Consumed=0,
        Borrowed=0,
        DebtCarriedIn=debt_carried_in,
        DebtCarriedOut=debt_carried_in,  # Initially same, will update at period end
        BorrowAllowed=True,  # Configurable
        CreatedAt=datetime.utcnow(),
        UpdatedAt=datetime.utcnow(),
    )
    session.add(new_ledger)
    session.commit()
    return new_ledger


def update_ledger_on_send(
    session: Session,
    org_id: int,
    channel: str,
    provider: str,
    scope_type: str,
    scope_id: Optional[str],
    period: str,
    period_date: datetime,
    allocated: int,
    amount: int = 1,
) -> Dict:
    """
    Update ledger when a message is sent.
    Returns: {"allowed": bool, "consumed": int, "borrowed": int, "available": int}
    """
    from models.transaction_models import DigiCommQuotaLedger
    
    ledger = get_or_create_ledger(session, org_id, channel, provider, scope_type, scope_id, period, period_date, allocated)
    
    # Calculate available quota
    available = ledger.Allocated - ledger.Consumed + ledger.DebtCarriedIn
    
    if ledger.Consumed + amount <= ledger.Allocated:
        # Within normal allocation
        ledger.Consumed += amount
        allowed = True
        logger.info(f"Ledger update (within allocated): consumed={ledger.Consumed}, allocated={ledger.Allocated}")
    elif ledger.BorrowAllowed and ledger.Borrowed + amount <= ledger.Allocated:
        # Borrowing allowed (use extra quota, but debt will carry forward)
        ledger.Borrowed += amount
        allowed = True
        logger.info(f"Ledger update (borrowed): borrowed={ledger.Borrowed}, allocated={ledger.Allocated}")
    else:
        # Quota exceeded, borrowing not allowed or exceeded
        allowed = False
        logger.warning(f"Ledger quota exceeded: consumed={ledger.Consumed}, borrowed={ledger.Borrowed}, allocated={ledger.Allocated}")
    
    ledger.UpdatedAt = datetime.utcnow()
    session.commit()
    
    return {
        "allowed": allowed,
        "consumed": ledger.Consumed,
        "borrowed": ledger.Borrowed,
        "available": ledger.Allocated - ledger.Consumed,
        "debt_carried_in": ledger.DebtCarriedIn,
    }


def flush_redis_to_ledger(
    redis_client,
    db_session: Session,
    org_id: int,
    channel: str,
    provider: str,
    scope_type: str,
    scope_id: Optional[str],
    period: str,
    period_date: datetime,
    allocated: int,
) -> Dict:
    """
    Flush Redis usage counters to persistent DB ledger.
    Called at period boundary (e.g., end of day, end of month).
    
    Returns: {"flushed_count": int, "new_debt": int}
    """
    import asyncio
    
    # Get current Redis counters (blocking read; can be made async if needed)
    provider_key = f"limit:org:{org_id}:channel:{channel}:provider:{provider}:period:{period}"
    scope_key = f"limit:org:{org_id}:channel:{channel}:{scope_type}:{scope_id or 'tenant'}:period:{period}"
    
    try:
        # Synchronous Redis fetch (use redis.Redis for blocking, not redis.asyncio.Redis)
        if hasattr(redis_client, 'zcard'):
            # Sync Redis
            provider_count = redis_client.zcard(provider_key) or 0
            scope_count = redis_client.zcard(scope_key) or 0
        else:
            # Fallback: if async, need to run in event loop
            loop = asyncio.new_event_loop()
            provider_count = loop.run_until_complete(redis_client.zcard(provider_key)) or 0
            scope_count = loop.run_until_complete(redis_client.zcard(scope_key)) or 0
            loop.close()
    except Exception as e:
        logger.error(f"Error reading Redis for flush: {e}")
        return {"flushed_count": 0, "new_debt": 0}
    
    # Update ledger with flushed counts
    ledger = get_or_create_ledger(db_session, org_id, channel, provider, scope_type, scope_id, period, period_date, allocated)
    
    old_consumed = ledger.Consumed
    old_borrowed = ledger.Borrowed
    
    # Reconcile: use Redis count as source of truth (since that's real-time)
    total_sent = scope_count  # scope_count reflects actual sends within this scope
    
    if total_sent <= allocated:
        ledger.Consumed = total_sent
        ledger.Borrowed = 0
    else:
        ledger.Consumed = allocated
        ledger.Borrowed = total_sent - allocated
    
    ledger.UpdatedAt = datetime.utcnow()
    db_session.commit()
    
    new_debt = max(0, total_sent - allocated)
    logger.info(f"Flushed to ledger: consumed={ledger.Consumed}, borrowed={ledger.Borrowed}, new_debt={new_debt}")
    
    return {"flushed_count": total_sent, "new_debt": new_debt}


def finalize_period(
    db_session: Session,
    org_id: int,
    channel: str,
    provider: str,
    scope_type: str,
    scope_id: Optional[str],
    period: str,
    period_date: datetime,
) -> Dict:
    """
    Call at end of period to finalize debt carryover.
    Calculates DebtCarriedOut for next period.
    """
    from models.transaction_models import DigiCommQuotaLedger
    
    ledger = db_session.query(DigiCommQuotaLedger).filter(
        DigiCommQuotaLedger.OrganizationId == org_id,
        DigiCommQuotaLedger.Channel == channel,
        DigiCommQuotaLedger.Provider == provider,
        DigiCommQuotaLedger.ScopeType == scope_type,
        DigiCommQuotaLedger.ScopeId == (scope_id or ""),
        DigiCommQuotaLedger.Period == period,
        DigiCommQuotaLedger.LedgerDate == period_date.date(),
    ).first()
    
    if not ledger:
        return {"error": "Ledger not found"}
    
    # Calculate debt: total used minus allocated
    total_used = ledger.Consumed + ledger.Borrowed
    debt = max(0, total_used - ledger.Allocated)
    
    ledger.DebtCarriedOut = debt
    ledger.UpdatedAt = datetime.utcnow()
    db_session.commit()
    
    logger.info(f"Finalized period: allocated={ledger.Allocated}, used={total_used}, debt_out={debt}")
    return {
        "allocated": ledger.Allocated,
        "consumed": ledger.Consumed,
        "borrowed": ledger.Borrowed,
        "debt_carried_out": debt,
    }


def clear_redis_keys(redis_client, org_id: int, channel: str, provider: str, period: str):
    """
    Clear Redis keys for the period (after successful flush to DB).
    Safe to call after finalize_period.
    """
    import asyncio
    
    provider_key = f"limit:org:{org_id}:channel:{channel}:provider:{provider}:period:{period}"
    
    try:
        if hasattr(redis_client, 'delete'):
            redis_client.delete(provider_key)
        else:
            loop = asyncio.new_event_loop()
            loop.run_until_complete(redis_client.delete(provider_key))
            loop.close()
        logger.info(f"Cleared Redis key: {provider_key}")
    except Exception as e:
        logger.warning(f"Error clearing Redis: {e}")
