from datetime import date,datetime
from typing import Optional

def validate_dates(start_date: date, end_date: date) -> bool:
    return start_date <= end_date

def validate_datetime(start_date: datetime, end_date: datetime) -> bool:
    return start_date <= end_date

def make_naive(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is not None and dt.tzinfo is not None:
        return dt.replace(tzinfo=None)
    return dt