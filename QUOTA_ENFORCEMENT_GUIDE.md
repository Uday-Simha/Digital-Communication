# Hierarchical Quota Enforcement System - Complete Implementation Guide

## Overview

This document describes the complete architecture for hierarchical, multi-period quota enforcement in DigiCommunication's email dispatch system. The system enforces sending limits at multiple time scales (second, minute, hour, day, month) with support for sender identities, hierarchical limit profiles, temporary overrides, and persistent quota audit trails.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Message Dispatch Flow                        │
└─────────────────────────────────────────────────────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  Get Sender Identity        │
                    │  (lookup DB by channel,     │
                    │   provider, org, requested) │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  Get Effective Limits       │
                    │  (override > rule > none)   │
                    └──────────────┬──────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │ Check All Configured Periods in Redis (Atomic)      │
        │ • Per Second  (1000ms window)                        │
        │ • Per Minute  (60000ms window)                       │
        │ • Per Hour    (3600000ms window)                     │
        │ • Per Day     (86400000ms window)                    │
        │ • Per Month   (30*86400000ms window)                │
        │                                                       │
        │ Decision: Allow only if ALL periods pass             │
        └──────────────┬──────────────────┬───────────────────┘
                       │                  │
                    ALLOWED           DENIED
                       │                  │
            ┌──────────▼──────┐   ┌──────▼──────────┐
            │ Send to Brevo   │   │ Send to DLQ     │
            │ Record Ledger   │   │ (rate_limited)  │
            │ (optional)      │   └─────────────────┘
            └──────────┬──────┘
                       │
            ┌──────────▼─────────────────────┐
            │ Async: Celery Flush Scheduler   │
            │ (non-blocking, background)      │
            │ • 00:00 daily flush             │
            │ • 23:59 daily finalize + debt   │
            │ • 00:01 monthly flush           │
            └─────────────────────────────────┘
```

## Database Schema

### 1. DigiCommSenderIdentity

Maps email addresses to organizations, channels, and providers.

```sql
CREATE TABLE DigiCommSenderIdentity (
    SenderId BIGSERIAL PRIMARY KEY,
    OrganizationId INTEGER NOT NULL,
    Channel VARCHAR(50) NOT NULL,  -- 'email'
    Provider VARCHAR(50) NOT NULL,  -- 'brevo', 'sendgrid', etc.
    SenderKey VARCHAR(100) NOT NULL,  -- Unique identifier for this sender
    Email VARCHAR(255) NOT NULL,  -- The actual email address
    DisplayName VARCHAR(255),
    IsActive BOOLEAN DEFAULT TRUE,
    CreatedAt TIMESTAMP DEFAULT NOW(),
    UpdatedAt TIMESTAMP DEFAULT NOW(),
    UNIQUE(OrganizationId, Channel, Provider, SenderKey)
);
```

### 2. DigiCommLimitProfile

Groups related limit rules (e.g., "Brevo Provider Limits", "Campaign ABC Limits").

```sql
CREATE TABLE DigiCommLimitProfile (
    ProfileId BIGSERIAL PRIMARY KEY,
    OrganizationId INTEGER NOT NULL,
    Channel VARCHAR(50) NOT NULL,
    Provider VARCHAR(50),  -- NULL if provider-agnostic
    Category VARCHAR(20) NOT NULL,  -- 'Provider' or 'Internal'
    Name VARCHAR(255) NOT NULL,
    Description TEXT,
    IsActive BOOLEAN DEFAULT TRUE,
    CreatedAt TIMESTAMP DEFAULT NOW(),
    UpdatedAt TIMESTAMP DEFAULT NOW()
);
```

### 3. DigiCommLimitProfileRule

Individual limit rules grouped under a profile.

```sql
CREATE TABLE DigiCommLimitProfileRule (
    RuleId BIGSERIAL PRIMARY KEY,
    ProfileId BIGSERIAL NOT NULL REFERENCES DigiCommLimitProfile(ProfileId),
    Scope VARCHAR(20),  -- 'Tenant', 'Provider', 'Sender', 'Campaign'
    ScopeId VARCHAR(100),  -- ID for this scope (e.g., campaign_id, sender_key)
    PerSecond INTEGER,
    PerMinute INTEGER,
    PerHour INTEGER,
    PerDay INTEGER,
    PerMonth INTEGER,
    BorrowAllowed BOOLEAN DEFAULT FALSE,
    Priority INTEGER DEFAULT 0,
    IsActive BOOLEAN DEFAULT TRUE,
    CreatedAt TIMESTAMP DEFAULT NOW(),
    UpdatedAt TIMESTAMP DEFAULT NOW()
);
```

### 4. DigiCommLimitOverride

Temporary limit overrides for specific campaigns or senders.

```sql
CREATE TABLE DigiCommLimitOverride (
    OverrideId BIGSERIAL PRIMARY KEY,
    OrganizationId INTEGER NOT NULL,
    Channel VARCHAR(50) NOT NULL,
    Provider VARCHAR(50),
    Scope VARCHAR(20),  -- 'Campaign', 'Sender', 'Tenant'
    ScopeId VARCHAR(100),
    PerSecond INTEGER,
    PerMinute INTEGER,
    PerHour INTEGER,
    PerDay INTEGER,
    PerMonth INTEGER,
    BorrowAllowed BOOLEAN DEFAULT FALSE,
    EffectiveFrom TIMESTAMP NOT NULL,
    EffectiveTo TIMESTAMP,
    Priority INTEGER DEFAULT 999,  -- Higher priority than rules
    CreatedAt TIMESTAMP DEFAULT NOW(),
    UpdatedAt TIMESTAMP DEFAULT NOW()
);
```

### 5. DigiCommQuotaLedger

**NEW** - Persistent audit trail of allocated, consumed, and borrowed quota.

```sql
CREATE TABLE DigiCommQuotaLedger (
    LedgerId BIGSERIAL PRIMARY KEY,
    OrganizationId INTEGER NOT NULL,
    Channel VARCHAR(50) NOT NULL,
    Provider VARCHAR(50) NOT NULL,
    ScopeType VARCHAR(20) NOT NULL,  -- 'Tenant', 'Provider', 'Sender', 'Campaign'
    ScopeId VARCHAR(100),
    Period VARCHAR(20) NOT NULL,  -- 'second', 'minute', 'hour', 'day', 'month'
    LedgerDate DATE NOT NULL,
    Allocated INTEGER NOT NULL,
    Consumed INTEGER DEFAULT 0,
    Borrowed INTEGER DEFAULT 0,
    DebtCarriedIn INTEGER DEFAULT 0,
    DebtCarriedOut INTEGER DEFAULT 0,
    BorrowAllowed BOOLEAN DEFAULT TRUE,
    CreatedAt TIMESTAMP DEFAULT NOW(),
    UpdatedAt TIMESTAMP DEFAULT NOW(),
    UNIQUE(OrganizationId, Channel, Provider, ScopeType, ScopeId, Period, LedgerDate)
);

-- Indexes for fast lookups
CREATE INDEX ix_ledger_org_channel_provider ON DigiCommQuotaLedger(OrganizationId, Channel, Provider);
CREATE INDEX ix_ledger_scope ON DigiCommQuotaLedger(ScopeType, ScopeId);
CREATE INDEX ix_ledger_period_date ON DigiCommQuotaLedger(Period, LedgerDate);
```

## Core Modules

### 1. limit_utils.py

**Purpose**: Database-level limit lookup and hierarchical resolution.

**Key Functions**:

```python
def get_sender_identity(session, org_id, channel, provider, requested_sender_key):
    """
    Look up sender email address from database.
    
    Args:
        session: SQLAlchemy session
        org_id: Organization ID
        channel: 'email'
        provider: 'brevo', 'sendgrid', etc.
        requested_sender_key: Preferred sender identifier (may be None)
    
    Returns:
        {
            'sender_key': str,           # Unique sender identifier
            'email': str,                # Email address to send from
            'display_name': str,         # Display name (optional)
            'meta': dict,                # Additional metadata
        }
    
    Logic:
        1. If requested_sender_key provided:
           - Query DigiCommSenderIdentity with exact match
           - Return if found
        2. Query default sender for (org, channel, provider)
        3. If not found, return provider default
    """
```

```python
def get_effective_limits(session, org_id, channel, provider, sender_key):
    """
    Resolve hierarchical limits: Override > Rule > None.
    
    Args:
        session: SQLAlchemy session
        org_id: Organization ID
        channel: 'email'
        provider: 'brevo', etc.
        sender_key: Sender identifier
    
    Returns:
        {
            'per_second': int or None,
            'per_minute': int or None,
            'per_hour': int or None,
            'per_day': int or None,
            'per_month': int or None,
            'source': 'override' | 'rule' | 'none',        # Where limits came from
            'scope': str,                                    # 'Tenant', 'Provider', etc.
            'scope_id': str,                                 # ID for this scope
            'borrow_allowed': bool,
        }
    
    Priority (checked in order):
        1. DigiCommLimitOverride (NOW() BETWEEN EffectiveFrom AND EffectiveTo)
        2. DigiCommLimitProfileRule (scope match, ordered by Priority DESC)
        3. Return None limits (unlimited)
    """
```

### 2. redis_limiter.py

**Purpose**: Real-time atomic token reservation using Redis sorted sets and Lua scripting.

**Key Functions**:

```python
async def reserve_token(org, channel, provider, scope_type, scope_id, period_name, limit, amount=1):
    """
    Atomically check if token is available and reserve it if allowed.
    
    Args:
        org: Organization ID
        channel: 'email'
        provider: 'brevo'
        scope_type: 'Tenant', 'Provider', 'Sender', 'Campaign'
        scope_id: Identifier for this scope
        period_name: 'second', 'minute', 'hour', 'day', 'month'
        limit: Max tokens allowed in this period
        amount: Tokens to reserve (default 1)
    
    Returns:
        (allowed: bool, info: dict)
        
        If allowed:
            (True, {
                'count': int,  # Current count in period
                'limit': int,  # Limit for period
                'period': str,
            })
        
        If denied:
            (False, {
                'reason': 'limit_exceeded',
                'count': int,  # Current count (would exceed with +amount)
                'limit': int,
                'period': str,
            })
    
    Implementation:
        Lua Script (atomic in Redis):
            1. ZREMRANGEBYSCORE key 0 (now - period_window)  # Remove old entries
            2. ZCARD key                                       # Count remaining
            3. IF count + amount <= limit:
                   ZADD key NOW() uuid    # Record this send
                   RETURN 1 (allowed)
               ELSE:
                   RETURN 0 (denied)
    
    Key Pattern:
        limit:org:{org}:channel:{channel}:provider:{provider}:scope:{scope_type}:{scope_id}:period:{period}
    
    Window Sizes:
        second:  1000 ms
        minute:  60000 ms
        hour:    3600000 ms
        day:     86400000 ms
        month:   30*86400000 ms
    """
```

### 3. quota_manager.py

**Purpose**: Persistent quota ledger lifecycle management, flush logic, and debt tracking.

**Key Functions**:

```python
def get_period_boundary(period, reference_date):
    """
    Get start and end datetime for a given period.
    
    Returns:
        (start_dt: datetime, end_dt: datetime)
    
    Examples:
        get_period_boundary('day', 2024-01-15) 
            → (2024-01-15 00:00:00, 2024-01-15 23:59:59)
        
        get_period_boundary('month', 2024-01-15)
            → (2024-01-01 00:00:00, 2024-01-31 23:59:59)
    """
```

```python
def get_or_create_ledger(session, org_id, channel, provider, scope_type, scope_id, 
                         period, period_date, allocated):
    """
    Get existing ledger entry or create new one with debt carryover.
    
    Args:
        session: SQLAlchemy session
        org_id: Organization ID
        channel: 'email'
        provider: 'brevo'
        scope_type: 'Tenant', 'Provider', 'Sender', 'Campaign'
        scope_id: Identifier (can be None for Tenant scope)
        period: 'day' or 'month'
        period_date: Date for this ledger (e.g., 2024-01-15 for day)
        allocated: Base allocation for this period
    
    Returns:
        DigiCommQuotaLedger instance
    
    Logic:
        1. Try to fetch existing ledger for (org, channel, provider, scope, period, date)
        2. If exists: return it
        3. If not:
           - Fetch PREVIOUS period's ledger
           - Create new ledger with:
             - Allocated = allocated parameter
             - Consumed = 0
             - Borrowed = 0
             - DebtCarriedIn = previous.DebtCarriedOut  # Debt becomes next period's input
           - Return new instance (not yet committed)
    
    Debt Carryover Example:
        Day 1: Allocated=50, Consumed=60, DebtCarriedOut=10
        Day 2: DebtCarriedIn=10, so available=50-10=40 instead of 50
    """
```

```python
def update_ledger_on_send(session, org_id, channel, provider, scope_type, scope_id,
                          period, period_date, allocated, amount=1):
    """
    Record a send in the persistent ledger (used after Redis approval).
    
    Args:
        session: SQLAlchemy session
        org_id: Organization ID
        ... (same scope params as get_or_create_ledger)
        allocated: Base allocation for period
        amount: Number of messages sent (default 1)
    
    Returns:
        {
            'allowed': bool,           # Was send allowed?
            'consumed': int,           # Total consumed in period
            'borrowed': int,           # Total borrowed in period
            'available': int,          # Remaining available tokens
            'debt_carried_in': int,
            'borrow_allowed': bool,
        }
    
    Logic:
        1. Get or create ledger
        2. Calculate available = Allocated - Consumed + DebtCarriedIn
        3. IF Consumed + amount <= Allocated:
               Consumed += amount
               allowed = True
           ELSE IF BorrowAllowed AND Borrowed + amount <= Allocated:
               Borrowed += amount
               allowed = True (but will be debt-carried-out to next period)
           ELSE:
               allowed = False
        4. Update DB, return result
    """
```

```python
def flush_redis_to_ledger(redis_client, db_session, org_id, channel, provider,
                          scope_type, scope_id, period, period_date):
    """
    Copy Redis counter to DB ledger at period end (called by Celery task).
    
    Args:
        redis_client: redis.Redis sync client
        db_session: SQLAlchemy session
        ... (same scope params)
        period: 'day', 'month'
        period_date: Date to flush for
    
    Returns:
        {
            'flushed_count': int,      # Number of sends to record
            'new_debt': int,           # Debt calculated from flush
            'status': 'success' | 'error',
        }
    
    Logic:
        1. Read Redis key: limit:org:{org}:...:period:{period}
        2. Get ZCARD (count of entries in period window)
        3. Get or create ledger for period_date
        4. Update ledger.Consumed = count from Redis
        5. Calculate debt: IF count > Allocated, debt = count - Allocated
        6. Commit to DB
        7. Clear Redis key (don't leave stale data)
    """
```

```python
def finalize_period(db_session, org_id, channel, provider, scope_type, scope_id,
                    period, period_date):
    """
    Mark period as finalized and calculate debt carryover to next period.
    
    Args:
        db_session: SQLAlchemy session
        ... (same scope params)
        period: 'day', 'month'
        period_date: Date of period to finalize
    
    Returns:
        {
            'allocated': int,
            'consumed': int,
            'borrowed': int,
            'debt_carried_out': int,  # Debt to carry to next period
        }
    
    Logic:
        1. Get ledger for period_date
        2. Calculate debt:
           debt_carried_out = MAX(0, Consumed + Borrowed - Allocated)
        3. Save debt_carried_out to ledger
        4. (Optional) Create next period's ledger with DebtCarriedIn = debt_carried_out
    """
```

### 4. flush_scheduler.py

**Purpose**: Periodic Celery background tasks for non-blocking quota flush.

**Scheduled Tasks**:

```python
@shared_task
def flush_daily_quotas():
    """
    Run at 00:00 UTC daily. Flushes yesterday's Redis counters to DB.
    
    Process:
        1. Query all DigiCommLimitProfileRule with is_active=True
        2. For each rule:
           - Get associated profile (org, channel, provider)
           - Call flush_redis_to_ledger for "day" period
           - Log result
        3. Return summary of flushed records
    
    Non-blocking: Runs in background Celery worker, doesn't affect message sending.
    """
```

```python
@shared_task
def finalize_daily_periods():
    """
    Run at 23:59 UTC daily. Calculates debt carryover for next day.
    
    Process:
        1. Query all DigiCommQuotaLedger with LedgerDate=today, Period="day"
        2. For each ledger:
           - Call finalize_period() to calculate debt_carried_out
           - This debt will be used when creating tomorrow's ledger
        3. Return summary of finalized ledgers
    """
```

```python
@shared_task
def flush_monthly_quotas():
    """
    Run on 1st of month at 00:01 UTC. Flushes previous month's counters.
    
    Process:
        1. Determine last month's date range
        2. Query all DigiCommLimitProfileRule with per_month != None, is_active=True
        3. For each rule:
           - Flush previous month's "month" period
           - Finalize monthly period (debt calculation)
        4. Log results
    """
```

## Integration Points

### Email Worker Flow

[email_worker.py](messageengine/consumer/email/email_worker.py) integration:

```python
# 1. Extract message
org_id, channel, provider = payload.get("org_id"), "email", "brevo"
requested_sender = payload.get("from") or payload.get("sender_key")

# 2. Resolve sender identity
sender = get_sender_identity(session, org_id, channel, provider, requested_sender)
sender_key = sender['sender_key']

# 3. Look up effective limits
limits = get_effective_limits(session, org_id, channel, provider, sender_key)

# 4. Check all configured periods atomically
if limits['per_second'] or limits['per_minute'] or ... limits['per_month']:
    for period in ['second', 'minute', 'hour', 'day', 'month']:
        limit = limits.get(f'per_{period}')
        if limit:
            allowed, info = await reserve_token(
                org=org_id,
                channel=channel,
                provider=provider,
                scope_type=limits.get('scope'),
                scope_id=limits.get('scope_id'),
                period_name=period,
                limit=limit,
                amount=1
            )
            if not allowed:
                # Send to DLQ, don't send actual message
                producer.send(TOPIC_DLQ, key, {"error": "rate_limited", ...})
                return
        # If all periods allow, continue

# 5. Send to Brevo
result = await brevo_client.send_email(...)

# 6. Update persistent ledger (optional, non-blocking)
try:
    ledger_result = update_ledger_on_send(
        session=ledger_session,
        org_id=org_id,
        channel=channel,
        provider=provider,
        scope_type=limits.get('scope'),
        scope_id=limits.get('scope_id'),
        period='day',  # Or dynamically determine
        period_date=datetime.utcnow().date(),
        allocated=limits.get('per_day') or 10000,
        amount=1
    )
    ledger_session.commit()
except Exception as e:
    logger.error(f"Ledger update failed (non-blocking): {e}")
    # Don't block send, continue

# 7. Send to output topic
producer.send(TOPIC_OUT, key, {...})
```

## Celery Beat Configuration

**File**: [core/celery_utils.py](core/celery_utils.py)

```python
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'flush-daily-quotas': {
        'task': 'messageengine.consumer.flush_scheduler.flush_daily_quotas',
        'schedule': crontab(hour=0, minute=0),  # Midnight UTC
    },
    'finalize-daily-periods': {
        'task': 'messageengine.consumer.flush_scheduler.finalize_daily_periods',
        'schedule': crontab(hour=23, minute=59),  # 23:59 UTC
    },
    'flush-monthly-quotas': {
        'task': 'messageengine.consumer.flush_scheduler.flush_monthly_quotas',
        'schedule': crontab(day_of_month=1, hour=0, minute=1),  # 1st of month, 00:01 UTC
    },
}
```

## Database Migration

**File**: [alembic/versions/004_add_quota_ledger.py](alembic/versions/004_add_quota_ledger.py)

To apply migration:

```bash
cd digicom-api
alembic upgrade head
```

This creates:
- `DigiCommQuotaLedger` table with 16 columns
- UNIQUE constraint on (OrganizationId, Channel, Provider, ScopeType, ScopeId, Period, LedgerDate)
- Indexes on org/channel/provider, scope, and period/date for fast queries

## Deployment Checklist

- [ ] Run Alembic migration: `alembic upgrade head`
- [ ] Verify `DigiCommQuotaLedger` table created in PostgreSQL
- [ ] Restart Celery Beat scheduler to load new flush tasks
- [ ] Verify Celery worker processes flush_scheduler tasks
- [ ] Monitor logs for "flush_daily_quotas", "finalize_daily_periods", "flush_monthly_quotas"
- [ ] Test email sending with limits configured (should respect per_day, etc.)
- [ ] Verify Redis counters are created and updated
- [ ] Verify ledger entries are created after first send
- [ ] Monitor debt carryover: send 60 messages on 50/day limit, check next day's ledger.DebtCarriedIn=10

## Example Scenarios

### Scenario 1: Simple Daily Limit

**Setup**:
- Organization A, Email channel, Brevo provider
- Daily limit: 1000 messages/day
- No sender-specific limits

**Flow**:
1. First message arrives: get_effective_limits → {per_day: 1000}
2. Check Redis: "second" → no limit (skip), "minute" → no limit, ..., "day" → check if < 1000 ✓
3. Reserve token in Redis: ZADD 2024-01-15T10:30:45.123 unique_id
4. Send to Brevo ✓
5. Update ledger: DigiCommQuotaLedger {Consumed: 1}
6. Next 999 messages same
7. Message 1001 arrives: Check "day" period → Redis count=1000, request 1001 → DENIED
   - Send to DLQ with error "rate_limited"
   - No ledger update (not approved)
8. At midnight: flush_daily_quotas runs
   - Read Redis ZCARD = 1000
   - Update ledger {Consumed: 1000, Allocated: 1000, Debt: 0}
   - Clear Redis key

### Scenario 2: Hierarchical with Override

**Setup**:
- Org A, Email channel, Brevo
- Default daily limit: 100/day (from rule)
- Campaign "ABC" override: 500/day until 2024-02-01

**Message 1 arrives**:
1. get_effective_limits(org_id="A", ..., sender_key="default")
   - Check DigiCommLimitOverride: None matching NOW() between effective dates for this sender
   - Check DigiCommLimitProfileRule: scope="Campaign", scope_id="ABC"
   - BUT sender_key="default" doesn't match scope_id="ABC"
2. So check provider-level rule instead: per_day=100
3. Reserve token for "day": check if < 100 ✓
4. Send to Brevo ✓

**Message 2 arrives from Campaign ABC**:
1. get_effective_limits(..., sender_key="campaign_abc")
   - Check DigiCommLimitOverride: matching Campaign scope, 500/day
   - Return: {per_day: 500, source: "override"}
2. Check Redis "day": if < 500 ✓
3. Send ✓
4. Ledger records to Allocated=500 (not 100)

### Scenario 3: Debt Carryover

**Setup**:
- Daily limit: 50/day
- Borrow allowed: TRUE (can exceed with debt)

**Day 1**:
- Send 60 messages (50 allocated + 10 borrowed)
- Ledger: {Allocated: 50, Consumed: 50, Borrowed: 10, Debt: 10}
- At 23:59: finalize_daily_periods() sets DebtCarriedOut=10

**Day 2**:
- Create ledger: {Allocated: 50, DebtCarriedIn: 10}
- Available = 50 - 10 = 40
- Can only send 40 new messages today (debt payment)
- If send 40: Ledger {Allocated: 50, Consumed: 40, DebtCarriedOut: 0} ✓
- If send 45: Ledger {Allocated: 50, Consumed: 40, Borrowed: 5, DebtCarriedOut: 5} (new debt)

## Monitoring & Alerting

### Key Metrics to Monitor

1. **Redis Key TTLs**: Ensure period windows are clearing old data
   ```redis
   TTL limit:org:123:channel:email:provider:brevo:period:day
   ```

2. **Ledger Flush Status**: Check Celery task logs
   ```bash
   tail -f /var/log/celery/worker.log | grep "flush_daily_quotas"
   ```

3. **Debt Accumulation**: Query ledgers with debt_carried_out > 0
   ```sql
   SELECT * FROM DigiCommQuotaLedger 
   WHERE debt_carried_out > 0 
   ORDER BY updated_at DESC 
   LIMIT 10;
   ```

4. **DLQ Messages**: Count rate-limited denials
   ```bash
   # Monitor DLQ topic for errors with code "rate_limited"
   kafka-console-consumer --topic dlq.msg.dispatch.email --bootstrap-servers localhost:9092
   ```

## Troubleshooting

### Issue: Messages being denied but no DLQ records
- **Check**: Redis connection status
  ```redis
  redis-cli ping
  ```
- **Check**: Lua script execution
  ```redis
  redis-cli --eval redis_limiter.lua 0 "limit:org:1:channel:email:provider:brevo:period:day" "1000" "1"
  ```

### Issue: Ledger entries not being created
- **Check**: quota_manager module import in email_worker
- **Check**: Ledger recording not wrapped in try/except, or exception is silent
- **Check**: DB session not committing (verify session.commit() is called)

### Issue: Debt not carrying over to next period
- **Check**: finalize_daily_periods task ran (check Celery Beat logs)
- **Check**: Previous day's ledger has non-zero debt_carried_out
- **Check**: Next day's ledger query includes DebtCarriedIn

### Issue: Monthly flush not running
- **Check**: Celery Beat scheduler is running: `celery -A core.celery_utils worker -B`
- **Check**: Crontab configuration: 1st of month, hour=0, minute=1
- **Check**: Per_month limits are set in rules

## Future Enhancements

1. **Per-Scope Limits**: Allow tenant-level, provider-level, sender-level limits to coexist
2. **Cumulative Debt Tracking**: Track total debt across multiple periods
3. **Graceful Degradation**: If Redis is down, fallback to DB-only rate limiting (slower but functional)
4. **Web UI**: Dashboard to view current limits, consumed quota, pending debt
5. **Real-time Alerts**: Trigger alerts when consumption approaches limit
6. **A/B Testing**: Different limit profiles for different customer tiers
7. **Rate Limit Headers**: Return X-RateLimit-Remaining, X-RateLimit-Reset in API responses

## Support & Questions

For issues or questions about this implementation, refer to the following files:

- **DB Models**: [models/transaction_models.py](models/transaction_models.py) - Lines for each table
- **Limit Resolution**: [messageengine/consumer/limit_utils.py](messageengine/consumer/limit_utils.py)
- **Token Reservation**: [messageengine/consumer/redis_limiter.py](messageengine/consumer/redis_limiter.py)
- **Ledger Management**: [messageengine/consumer/quota_manager.py](messageengine/consumer/quota_manager.py)
- **Celery Tasks**: [messageengine/consumer/flush_scheduler.py](messageengine/consumer/flush_scheduler.py)
- **Email Integration**: [messageengine/consumer/email/email_worker.py](messageengine/consumer/email/email_worker.py)
- **Migration**: [alembic/versions/004_add_quota_ledger.py](alembic/versions/004_add_quota_ledger.py)
