import logging
import time
from typing import Optional
from models.transaction_models import STPUserSettings, STPOrganizationSettings, STPUserProfilePics
from sqlalchemy.orm import DeclarativeMeta
from fastapi import HTTPException
from sqlalchemy import or_,and_, update
from sqlalchemy.orm import Session
from middleware.Rolebased_Middleware import async_get_db, get_db
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Path, Query, Request



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_organization_settings(db_session, current_organization_id):
    # Construct a query to retrieve specific settings for an organization
    settings_query = (
        db_session.query(
            # Specify the columns we want to retrieve from STPOrganizationSettings
            STPOrganizationSettings.DefaultTimeZone,
            STPOrganizationSettings.DefaultLanguageId,
            STPOrganizationSettings.DefaultDateFormat,
            STPOrganizationSettings.ThemeDirection,
        )
        .filter(
            # Add filter conditions to match the current organization and sub-organization
            STPOrganizationSettings.OrganizationId == current_organization_id
        )
        .first()
    )

    return settings_query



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


def update_user_theme_color(db,user, theme_color: str, theme_direction:bool, organization_id: int, sub_organization_id: Optional[int],request: Request):
    start_time = time.perf_counter()
    print("from 186",start_time)
    try:
        filters = {'OrganizationId': organization_id, 'SubOrganizationId': sub_organization_id, 'IsActive': True}
        updates = {"ThemeColor": theme_color,'ThemeDirection' : theme_direction, 'ModifiedBy': user}
        query = update(STPUserSettings).filter_by(**filters).values(**updates)
        db.execute(query)
        db.commit()
    except Exception as ex:
        background_task_failures_for_user_theme_color.labels(task_name="background_task_failures_for_user_theme_color", organization_id=str(organization_id),ip=request.client.host).inc()
        print("from 191 user theme color",ex)
    finally:
        execution_time = time.perf_counter() - start_time
        UPDATE_USER_THEME_COLOR_EXECUTION_TIME.labels(organization_id=str(organization_id), ip=request.client.host).observe(execution_time)
        logger.info("Task execution time: %.2f seconds", execution_time)

def update_oneuser_theme_color(db,user, theme_color: str, theme_direction:bool, organization_id: int, sub_organization_id: Optional[int],request: Request):
    start_time = time.perf_counter()
    print("from 201",start_time)
    try:
        filters = {'UserId':user,'OrganizationId': organization_id, 'SubOrganizationId': sub_organization_id, 'IsActive': True}
        updates = {"ThemeColor": theme_color,'ThemeDirection' : theme_direction, 'ModifiedBy': user}
        query = update(STPUserSettings).filter_by(**filters).values(**updates)
        db.execute(query)
        db.commit()
    except Exception as ex:
        background_task_failures_for_oneuser_theme_color.labels(task_name="background_task_failures_for_oneuser_theme_color", organization_id=str(organization_id),ip=request.client.host).inc()
        print("from 209 one user theme color",ex)
    finally:
        execution_time = time.perf_counter() - start_time
        UPDATE_ONE_USER_THEME_COLOR_EXECUTION_TIME.labels(organization_id=str(organization_id), ip=request.client.host).observe(execution_time)
        logger.info("Task execution time: %.2f seconds", execution_time)

