from datetime import timezone
from sqlalchemy.orm import DeclarativeMeta
from fastapi import HTTPException
from sqlalchemy import or_,and_
from models.transaction_models import FINEmployeeBankAccounts


def validate_entity_exists(db, entity_model: DeclarativeMeta, entity_id, organization_id, sub_organization_id):
    entity = db.query(entity_model).filter(
        entity_model.Id == entity_id,
        entity_model.OrganizationId == organization_id,
        entity_model.SubOrganizationId == sub_organization_id
    ).first()

    if not entity:
        raise HTTPException(status_code=404, detail=f"{entity_model.__name__} not found in the table")


def validate_employee_and_dates(db, employeetype, current_organization_id, current_sub_organization_id, entity_model):
    # Validate that the employee exists
    validate_entity_exists(db, entity_model, employeetype.EmployeeId, current_organization_id, current_sub_organization_id)

    # Retrieve the employee from the database
    employee = db.query(entity_model).filter(
        entity_model.Id == employeetype.EmployeeId,
        entity_model.OrganizationId == current_organization_id,
        entity_model.SubOrganizationId == current_sub_organization_id
    ).first()

    if not employee:
        error = f"EmployeeId not found in {entity_model.__name__} table"
        raise HTTPException(status_code=404, detail=error)

    # Convert timezone-naive datetime objects to timezone-aware (UTC)
    employeetype.EffectiveFrom = employeetype.EffectiveFrom.replace(tzinfo=timezone.utc)
    employeetype.EffectiveTo = employeetype.EffectiveTo.replace(tzinfo=timezone.utc)
    employee.EmploymentStartDate = employee.EmploymentStartDate.replace(tzinfo=timezone.utc)
    employee.EmploymentEndDate = employee.EmploymentEndDate.replace(tzinfo=timezone.utc)


        # Validate that EffectiveFrom and EffectiveTo are within EmploymentStartDate and EmploymentEndDate
    if not (employee.EmploymentStartDate <= employeetype.EffectiveFrom <= employee.EmploymentEndDate and
            employee.EmploymentStartDate <= employeetype.EffectiveTo <= employee.EmploymentEndDate):
        error = "'Start Date' and 'End Date' dates must be between 'EmploymentStartDate' and 'EmploymentEndDate'"
        raise HTTPException(status_code=422, detail=error)

def check_overlapping_date_range(db, entity_model, employee_id, effective_from, effective_to):
    # Check if there are any existing records that overlap with the new date range
    existing_count = db.query(entity_model).filter(
        entity_model.EmployeeId == employee_id,
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)
        )
    ).count()

    if existing_count > 0:
        error_message = f"There is an overlapping date range for {entity_model.__name__}, EffectiveFrom, and EffectiveTo."
        raise HTTPException(status_code=409, detail=error_message)

def check_overlap_position_date_range(db, entity_model, employee_id, position_id, effective_from, effective_to):
    # Check if there are any existing records that overlap with the new date range
    existing_count = db.query(entity_model).filter(
        entity_model.EmployeeId == employee_id,
        entity_model.PositionId == position_id,
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)
        )
    ).count()

    if existing_count > 0:
        error_message = f"There is an overlapping date range for {entity_model.__name__}, EffectiveFrom, and EffectiveTo."
        raise HTTPException(status_code=409, detail=error_message)
    
def check_overlapping_date_range_put(db, entity_model, rec_id,employee_id, effective_from, effective_to):
    existing_count = db.query(entity_model).filter(
        entity_model.EmployeeId == employee_id,
        entity_model.RecId != rec_id,
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)
        )
    ).count()

    if existing_count > 0:
        error_message = f"There is an overlapping date range for {entity_model.__name__}, EffectiveFrom, and EffectiveTo."
        raise HTTPException(status_code=409, detail=error_message)
    

# Function to check for date overlap for Employee bank Accounts
def check_empbankaccount_date_overlap(db, employee_id: str, effective_from, effective_to, rec_id: int = None):
    # Query to check for overlap with other records
    query = db.query(FINEmployeeBankAccounts).filter(
        FINEmployeeBankAccounts.EmployeeId == employee_id,
        FINEmployeeBankAccounts.RecId != rec_id,  # Exclude current record if updating
        (FINEmployeeBankAccounts.EffectiveFrom <= effective_to),
        (FINEmployeeBankAccounts.EffectiveTo >= effective_from)
    )

    return db.query(query.exists()).scalar()

def check_date_range_overlap(db, entity_model, filter_conditions, effective_from, effective_to, rec_id=None):
    """
    Checks for overlapping date ranges while excluding the current record by RecId.
   
    :param db: SQLAlchemy session object
    :param entity_model: The model where the check is performed
    :param filter_conditions: A dictionary containing the dynamic filter conditions
    :param effective_from: The new start date of the range
    :param effective_to: The new end date of the range
    :param rec_id: The primary key of the current record to exclude from the check (RecId)
    :raises HTTPException: If overlap exists, raises a 409 Conflict exception
    """
   
    # Start building the query with the dynamic filter conditions
    query = db.query(entity_model)
   
    # Dynamically apply filters based on the provided filter conditions
    for field, value in filter_conditions.items():
        if value is not None:
            query = query.filter(getattr(entity_model, field) == value)
   
    # Exclude the current record (if rec_id is provided)
    if rec_id:
        query = query.filter(entity_model.RecId != rec_id)
   
    # Add the date overlap condition
    query = query.filter(
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)
        )
    )
   
    # Check if there are any existing overlapping records
    existing_count = query.count()
 
    if existing_count > 0:
        error_message = "Overlapping date range found with the provided conditions."
        raise HTTPException(status_code=409, detail=error_message)