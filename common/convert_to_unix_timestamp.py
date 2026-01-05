from datetime import timedelta, timezone
from models.transaction_models import STPOrganizationSettings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


 
def add_utctime_usertimezone(dt, milliseconds):
    new_dt = dt + timedelta(milliseconds=int(milliseconds))
    return new_dt

def org_default_timezone_value(db, org_id):
    org_default_timezone = db.query(STPOrganizationSettings.TimeZoneValue).filter_by(OrgId=org_id,IsActive=True).scalar()
    return org_default_timezone

async def org_default_timezone_value_async(db: AsyncSession, org_id: int):
    """Method to get the timezone asyncronously"""
    query = select(STPOrganizationSettings.TimeZoneValue).filter_by(OrgId=org_id)
    org_default_timezone = await db.execute(query)
    return org_default_timezone.scalar()


def convert_to_unix_timestamp_milliseconds(dt, milliseconds=0):
    
    if dt is None:
        # print("Datetime is None")
        return None
    
    # Convert milliseconds to int if it's a string
    if isinstance(milliseconds, str):
        milliseconds = int(milliseconds)  # Convert to int

    # Ensure milliseconds is a valid integer
    if not isinstance(milliseconds, (int, float)):
        # print("Invalid milliseconds type:", type(milliseconds))
        milliseconds=0

    # Handle timezone awareness
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)  # Assume UTC if naive

    try:
        # Create new datetime by adding milliseconds
        new_dt = dt 
        # Convert to Unix timestamp in milliseconds
        timestamp = int(new_dt.timestamp() * 1000)
        # print("Converted timestamp:", timestamp)
        return timestamp
    except Exception as e:
        # print("Error during timestamp conversion:", e)
        raise


def calculate_days_between_dates(from_date, to_date):
    if not from_date or not to_date:
        return None

  # Calculate the difference in days
    diff = to_date - from_date
    diff_days = diff.days

    return diff_days

async def org_default_timezone_value_async(db: AsyncSession, org_id: int):
    """Method to get the timezone asyncronously"""
    query = select(STPOrganizationSettings.TimeZoneValue).filter_by(OrgId=org_id)
    org_default_timezone = await db.execute(query)
    return org_default_timezone.scalar()
 
def convert_to_user_time(dt, milliseconds):
    print("Received datetime:", dt, "Type:", type(dt))
    print("Received milliseconds:", milliseconds, "Type:", type(milliseconds))
 
    if dt is None:
        print("Datetime is None")
        return None
   
    # Convert milliseconds to int if it's a string
    if isinstance(milliseconds, str):
        milliseconds = int(milliseconds)  # Convert to int
 
    # Ensure milliseconds is a valid integer
    if not isinstance(milliseconds, (int, float)):
        print("Invalid milliseconds type:", type(milliseconds))
        raise ValueError("Milliseconds must be an integer or float")
 
    # Handle timezone awareness
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)  # Assume UTC if naive
 
    try:
        # Create new datetime by adding milliseconds
        new_dt = dt + timedelta(milliseconds=milliseconds)
        print("Original datetime:", dt)
        print("New datetime after adding milliseconds:", new_dt)
 
        # Convert to Unix timestamp in milliseconds
        timestamp = int(new_dt.timestamp() * 1000)
        print("Converted timestamp:", timestamp)
        return timestamp
    except Exception as e:
        print("Error during timestamp conversion:", e)
        raise