"""
Celery scheduled tasks for periodic quota ledger flushing and finalization.
Runs at configured intervals (midnight, 23:59, monthly 1st) to sync Redis counters to persistent DB storage.
Non-blocking: runs in background celery worker process.
"""

import logging
from datetime import datetime, timedelta
from celery import shared_task
import redis
from database.session import get_sync_session
from models.transaction_models import DigiCommLimitProfileRule, DigiCommLimitProfile, DigiCommQuotaLedger
from messageengine.consumer.quota_manager import (
    flush_redis_to_ledger, finalize_period, clear_redis_keys, get_period_boundary
)

logger = logging.getLogger(__name__)

def get_redis_sync():
    """Get synchronous Redis client for Celery tasks."""
    try:
        r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        r.ping()
        return r
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        raise


@shared_task
def flush_daily_quotas():
    """
    Run at 00:00 UTC daily. Flushes previous day's Redis counters to DigiCommQuotaLedger.
    
    Process:
    1. Query all unique (OrganizationId, Channel, Provider, ScopeType, ScopeId) combinations from active rules
    2. For each combination:
       - Flush yesterday's Redis counter to DB ledger
       - Clear Redis key after successful flush
    3. Log flush results for monitoring
    
    Note: Does not block message sending (runs in background Celery worker)
    """
    logger.info("Starting daily quota flush task...")
    
    try:
        session = get_sync_session()
        redis_client = get_redis_sync()
        
        # Query all active rules to determine which quotas to flush
        active_rules = session.query(
            DigiCommLimitProfileRule.profile_id,
            DigiCommLimitProfileRule.scope,
            DigiCommLimitProfileRule.scope_id,
        ).filter(
            DigiCommLimitProfileRule.is_active == True
        ).distinct().all()
        
        if not active_rules:
            logger.info("No active limit rules found. Skipping flush.")
            session.close()
            return {"status": "no_rules"}
        
        # Determine yesterday's date for ledger lookup
        yesterday = (datetime.utcnow() - timedelta(days=1)).date()
        total_flushed = 0
        
        # Flush each active rule's quota
        for rule in active_rules:
            scope_type = rule.scope or "Provider"  # Default to Provider scope
            scope_id = rule.scope_id
            
            try:
                # Fetch profile to get org/channel/provider
                profile = session.query(DigiCommLimitProfile).filter(
                    DigiCommLimitProfile.profile_id == rule.profile_id
                ).first()
                
                if not profile:
                    logger.warning(f"Profile {rule.profile_id} not found, skipping flush")
                    continue
                
                org_id = profile.organization_id or 0
                channel = profile.channel or "email"
                provider = profile.provider or "default"
                
                # Flush yesterday's "day" period counters
                result = flush_redis_to_ledger(
                    redis_client=redis_client,
                    db_session=session,
                    org_id=org_id,
                    channel=channel,
                    provider=provider,
                    scope_type=scope_type,
                    scope_id=scope_id,
                    period="day",
                    period_date=yesterday,
                )
                
                total_flushed += result.get("flushed_count", 0)
                logger.info(f"Flushed quota for org={org_id} channel={channel} provider={provider} scope={scope_type}:{scope_id}: {result}")
                
            except Exception as e:
                logger.error(f"Error flushing rule {rule.profile_id}: {e}", exc_info=True)
                continue
        
        session.close()
        logger.info(f"Daily quota flush completed. Total records flushed: {total_flushed}")
        return {"status": "success", "flushed_count": total_flushed}
        
    except Exception as e:
        logger.error(f"Critical error in daily quota flush: {e}", exc_info=True)
        return {"status": "error", "error": str(e)}


@shared_task
def finalize_daily_periods():
    """
    Run at 23:59 UTC daily. Calculates debt carryover for the current day and prepares next day's ledger.
    
    Process:
    1. Query all DigiCommQuotaLedger entries from today
    2. For each ledger entry:
       - If Consumed > Allocated: calculate debt-carried-out
       - Store debt for next period's ledger creation
    3. Prepopulate next day's ledger with debt-carried-in values
    
    Note: This ensures seamless debt tracking across day boundaries
    """
    logger.info("Starting daily period finalization...")
    
    try:
        session = get_sync_session()
        
        today = datetime.utcnow().date()
        
        # Get all ledger entries from today
        today_ledgers = session.query(DigiCommQuotaLedger).filter(
            DigiCommQuotaLedger.LedgerDate == today,
            DigiCommQuotaLedger.Period == "day"
        ).all()
        
        if not today_ledgers:
            logger.info("No daily ledgers found for today. Skipping finalization.")
            session.close()
            return {"status": "no_ledgers"}
        
        finalized_count = 0
        
        for ledger in today_ledgers:
            try:
                result = finalize_period(
                    db_session=session,
                    org_id=ledger.OrganizationId,
                    channel=ledger.Channel,
                    provider=ledger.Provider,
                    scope_type=ledger.ScopeType,
                    scope_id=ledger.ScopeId,
                    period="day",
                    period_date=today,
                )
                
                logger.info(f"Finalized period for org={ledger.OrganizationId} scope={ledger.ScopeType}:{ledger.ScopeId}: {result}")
                finalized_count += 1
                
            except Exception as e:
                logger.error(f"Error finalizing ledger {ledger.LedgerId}: {e}", exc_info=True)
                continue
        
        session.close()
        logger.info(f"Daily period finalization completed. Total finalized: {finalized_count}")
        return {"status": "success", "finalized_count": finalized_count}
        
    except Exception as e:
        logger.error(f"Critical error in daily period finalization: {e}", exc_info=True)
        return {"status": "error", "error": str(e)}


@shared_task
def flush_monthly_quotas():
    """
    Run on 1st of month at 00:01 UTC. Flushes previous month's Redis counters and finalizes monthly periods.
    
    Process:
    1. Determine last month's date range
    2. Query all active rules with "month" period configured
    3. For each rule:
       - Flush previous month's Redis counter to DB
       - Finalize month-end debt calculations
       - Clear Redis key after flush
    4. Log monthly flush results
    """
    logger.info("Starting monthly quota flush task...")
    
    try:
        session = get_sync_session()
        redis_client = get_redis_sync()
        
        # Determine last month's date range
        today = datetime.utcnow().date()
        first_of_this_month = today.replace(day=1)
        last_day_of_last_month = first_of_this_month - timedelta(days=1)
        first_of_last_month = last_day_of_last_month.replace(day=1)
        
        # Query all active rules
        active_rules = session.query(
            DigiCommLimitProfileRule.profile_id,
            DigiCommLimitProfileRule.scope,
            DigiCommLimitProfileRule.scope_id,
            DigiCommLimitProfileRule.per_month,  # Only process if month limit is set
        ).filter(
            DigiCommLimitProfileRule.is_active == True,
            DigiCommLimitProfileRule.per_month != None
        ).all()
        
        if not active_rules:
            logger.info("No active monthly limit rules found. Skipping monthly flush.")
            session.close()
            return {"status": "no_rules"}
        
        total_flushed = 0
        
        for rule in active_rules:
            scope_type = rule.scope or "Provider"
            scope_id = rule.scope_id
            
            try:
                profile = session.query(DigiCommLimitProfile).filter(
                    DigiCommLimitProfile.profile_id == rule.profile_id
                ).first()
                
                if not profile:
                    logger.warning(f"Profile {rule.profile_id} not found, skipping monthly flush")
                    continue
                
                org_id = profile.organization_id or 0
                channel = profile.channel or "email"
                provider = profile.provider or "default"
                
                # Flush previous month's counters
                result = flush_redis_to_ledger(
                    redis_client=redis_client,
                    db_session=session,
                    org_id=org_id,
                    channel=channel,
                    provider=provider,
                    scope_type=scope_type,
                    scope_id=scope_id,
                    period="month",
                    period_date=last_day_of_last_month,
                )
                
                # Finalize month for debt carryover
                finalize_result = finalize_period(
                    db_session=session,
                    org_id=org_id,
                    channel=channel,
                    provider=provider,
                    scope_type=scope_type,
                    scope_id=scope_id,
                    period="month",
                    period_date=last_day_of_last_month,
                )
                
                total_flushed += result.get("flushed_count", 0)
                logger.info(f"Flushed monthly quota for org={org_id}: flush={result}, finalize={finalize_result}")
                
            except Exception as e:
                logger.error(f"Error flushing monthly rule {rule.profile_id}: {e}", exc_info=True)
                continue
        
        session.close()
        logger.info(f"Monthly quota flush completed. Total records flushed: {total_flushed}")
        return {"status": "success", "flushed_count": total_flushed}
        
    except Exception as e:
        logger.error(f"Critical error in monthly quota flush: {e}", exc_info=True)
        return {"status": "error", "error": str(e)}
