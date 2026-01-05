from typing import Optional
from database.redis_config import get_redis_connection
from models.transaction_models import STPOrganizationSettings, STPUserProfilePics
from sqlalchemy.orm import DeclarativeMeta
from fastapi import HTTPException
from sqlalchemy import or_,and_, update


def validate_overlapping_dates_put(db, entity_model: DeclarativeMeta, entity_id, rec_id, effective_from, effective_to):
    # Construct a query to count overlapping date ranges for the given entity, excluding the current record
    existing_count = db.query(entity_model).filter(
        and_(
            entity_model.UserId == entity_id,
            entity_model.RecId != rec_id,
            or_(
                and_(entity_model.EffectiveFrom <= effective_from,
                     entity_model.EffectiveTo >= effective_from),
                and_(entity_model.EffectiveFrom <= effective_to,
                     entity_model.EffectiveTo >= effective_to)
            )
        )
    ).count()

    if existing_count > 0:
        raise HTTPException(status_code=409, detail=f"There is an overlapping date range for {entity_model.__name__}, EffectiveFrom, and EffectiveTo.")


def check_overlap_delegated_date_range_post(db, entity_model, employee_id, delegateduser_id, tracking_context,effective_from, effective_to):
    # Check if there are any existing records that overlap with the new date range
    existing_count = db.query(entity_model).filter(
        entity_model.EmployeeId == employee_id,
        entity_model.DelegatedUserId == delegateduser_id,
        entity_model.TrackingContext == tracking_context,
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)
        )
    ).count()

    if existing_count > 0:
        error_message = f"There is an overlapping date range for this Employee."
        raise HTTPException(status_code=409, detail=error_message)
    

def check_overlap_delegated_date_range_put(db, entity_model, employee_id, delegateduser_id,tracking_context,RecId, effective_from, effective_to):
    # Check if there are any existing records that overlap with the new date range
    existing_count = db.query(entity_model).filter(
        entity_model.EmployeeId == employee_id,
        entity_model.DelegatedUserId == delegateduser_id,
        entity_model.TrackingContext == tracking_context,
        entity_model.RecId != RecId,
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)
        )
    ).count()

    if existing_count > 0:
        error_message = f"There is an overlapping date range for this Employee."
        raise HTTPException(status_code=409, detail=error_message)


def check_overlapping_date_range_put(db, entity_model, rec_id,user_id, effective_from, effective_to):
    existing_count = db.query(entity_model).filter(
        entity_model.UserId == user_id,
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


def check_overlapping_date_range_post(db, entity_model, user_id, effective_from, effective_to):
    existing_count = db.query(entity_model).filter(
        entity_model.UserId == user_id,
        # entity_model.IsActive == True,  # Consider only when IsActive is True
        or_(
            and_(entity_model.EffectiveFrom <= effective_from, entity_model.EffectiveTo >= effective_from),
            and_(entity_model.EffectiveFrom <= effective_to, entity_model.EffectiveTo >= effective_to),
            and_(entity_model.EffectiveFrom >= effective_from, entity_model.EffectiveTo <= effective_to)

        )
    ).count()
 
    if existing_count > 0:
        error_message = f"There is an overlapping date range for {entity_model.__name__}, EffectiveFrom, and EffectiveTo."
        raise HTTPException(status_code=409, detail=error_message)
    

def update_profile(db, UserId, profilepic, current_user_id, current_organization_id, current_sub_organization_id):
            # Retrieve the existing user profile instance from the database
            user_profile_instance = db.query(STPUserProfilePics).filter(STPUserProfilePics.UserId == UserId).first()

            # Update user profile instance with new data
            profile_dict = profilepic.dict(exclude_unset=True)
            profile_dict['ModifiedBy'] = current_user_id
            profile_dict['OrganizationId'] = current_organization_id
            profile_dict['SubOrganizationId'] = current_sub_organization_id

            for key, value in profile_dict.items():
                setattr(user_profile_instance, key, value)


def insert_profile(db, UserId, profilepic, current_user_id, current_organization_id, current_sub_organization_id):
            # Insert a new user profile
            profile_data = profilepic.dict(exclude_unset=True)
            profile_data['UserId'] = UserId
            profile_data['CreatedBy'] = current_user_id
            profile_data['ModifiedBy'] = current_user_id
            profile_data['OrganizationId'] = current_organization_id
            profile_data['SubOrganizationId'] = current_sub_organization_id
            db.add(STPUserProfilePics(**profile_data))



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
    if rec_id is not None:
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

    # Debugging: Log the query and the count of existing records
    print(f"Query: {query.statement}, Existing Count: {existing_count}")

    if existing_count > 0:
        error_message = ({"message":"Overlapping date range found with the provided conditions."})
        raise HTTPException(status_code=409, detail=error_message)
    

def update_profile(db, UserId, profilepic, current_user_id, current_organization_id):
            # Retrieve the existing user profile instance from the database
            user_profile_instance = db.query(STPUserProfilePics).filter(STPUserProfilePics.UserId == UserId).first()

            # Update user profile instance with new data
            profile_dict = profilepic.dict(exclude_unset=True)
            profile_dict['ModifiedBy'] = current_user_id
            profile_dict['OrganizationId'] = current_organization_id

            for key, value in profile_dict.items():
                setattr(user_profile_instance, key, value)


def insert_profile(db, UserId, profilepic, current_user_id, current_organization_id):
            # Insert a new user profile
            profile_data = profilepic.dict(exclude_unset=True)
            profile_data['UserId'] = UserId
            profile_data['CreatedBy'] = current_user_id
            profile_data['ModifiedBy'] = current_user_id
            profile_data['OrganizationId'] = current_organization_id
            db.add(STPUserProfilePics(**profile_data))