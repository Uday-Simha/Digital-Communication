from fastapi import HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, Dict, List, Literal, Optional, Type, Union
from common.exception.errors import NotFoundError
from sqlalchemy.ext.declarative import as_declarative
from sqlalchemy import asc, desc, select, update
from typing import Union, Type, Dict
from sqlalchemy.ext.declarative import as_declarative
from collections import namedtuple
    

async def async_fetch_records(
    db: AsyncSession, 
    model: Type[as_declarative], 
    **kwargs
) -> Optional[List[dict]]:
    """
    Fetch records from the given model based on the provided filter conditions,
    and return them as a list of dictionaries without the table name.

    :param db: The asynchronous database session
    :param model: The SQLAlchemy model class
    :param kwargs: Key word arguments for filtering the query
    :returns: A list of dictionaries or None if no records are found
    """
    # Build the select query using async SQLAlchemy
    stmt = select(model).filter_by(**kwargs)
    result = await db.execute(stmt)

    # Fetch all records
    records = result.scalars().all()  # Use scalars() to get model instances directly
    
    return records

async def update_approval_status(model: Type, context_recid: int, approvestatus: str, user: str, session: AsyncSession):
    """This will mark the approval status to pending after the submission is completed
    :param model: The model to make changes. eg, ExpenseHeader for ExpenseRequisition
    :param context_recid: The recid for the field to update in `model`
    :param field: The field of the approval status
    """
    query = update(model).filter_by(RecId=context_recid).values({'ApprovalStatus': approvestatus, 'ModifiedBy': user})
    await session.execute(query)
    await session.commit()

async def fetch_specific_records(
    db: AsyncSession,
    model: Type[as_declarative], 
    field: str,
    **kwargs
) -> Optional[List[dict]]:
    """
    Fetch records from the given model based on the provided filter conditions,
    and return them as a list of dictionaries without the table name.

    :param db: The asynchronous database session
    :param model: The SQLAlchemy model class
    :param field: The field to fetch
    :param kwargs: Key word arguments for filtering the query
    :returns: A list of dictionaries or None if no records are found
    """
    # Build the select query using async SQLAlchemy
    if hasattr(model, field):
        stmt = select(getattr(model, field)).filter_by(**kwargs)
        result = await db.execute(stmt)

        # Fetch record
        records = result.scalar()
        
        return records
    return None


def fetch_records(
    db: Session, 
    model: Type[as_declarative], 
    order_by: Optional[str] = None,  # Field to order by (optional)
    order: Optional[str] = None,     # 'asc' or 'desc' (optional)
    **kwargs
) -> Optional[List[dict]]:
    """
    Fetch records from the given model based on the provided filter conditions.
    Optional ordering can be applied by specifying the field to order by and the direction.

    :param db: The synchronous database session
    :param model: The SQLAlchemy model class
    :param order_by: Column name to order the result by (optional)
    :param order: 'asc' for ascending, 'desc' for descending (optional, default is ascending)
    :param kwargs: Keyword arguments for filtering the query
    :returns: A list of dictionaries or None if no records are found
    """

    # Start the query with filter conditions
    query = db.query(model).filter_by(**kwargs)
    
    # Apply ordering if specified
    if order_by:
        order_column = getattr(model, order_by)
        if order == 'desc':
            query = query.order_by(desc(order_column))
        elif order == 'asc':
            query = query.order_by(asc(order_column))
        else:
            query = query.order_by(order_column)  # Default to ascending if no order specified

    # Execute the query and fetch all results
    records = query.all()

    # Return the result as a list of dictionaries if records are found
    return records if records else None

def deactivate_record(db: Session, model: Type, recid: int, org_id: int = None, user_id: str = None, suborg_id: int = None) -> Dict:
    """
    This will update a record in the given model table based on the RecId to Inactive.

    :param model: The SQLAlchemy model class to be updated
    :param recid: The unique identifier of the record
    :param user_id: The user updating the record
    :param org_id: Organization of the updater
    :param suborg_id: Sub-Organization of the updater (optional)
    :param db: The session for DB interaction
    :return: The updated record as a dictionary
    """

    # create the update filters
    filter_details = {
        "RecId": recid, 
        "IsActive": True,
    }
    # Only add OrganizationId to the filter if it's provided
    if org_id is not None:
        filter_details["OrganizationId"] = org_id

    # Only add SubOrganizationId to the filter if it's provided
    if suborg_id is not None:
        filter_details["SubOrganizationId"] = suborg_id

    # Based on the filters, get the instance to update
    record_instance = db.query(model).filter_by(**filter_details).first()

    if not record_instance:
        error_detail = ("Record {recid} not found or already inactive").format(recid=recid)
        raise HTTPException(
            status_code=NotFoundError.code,
            detail=error_detail
        )

    # Update the record with provided data
    record_instance.IsActive = False
    record_instance.ModifiedBy = user_id

    # Commit the changes to the database
    db.commit()
    db.refresh(record_instance)
    return record_instance

def multiple_deactivate_record(
    db: Session, 
    model: Type, 
    field: str,  # Name of the unique identifier field (like ProviderId)
    value: str,  # Value of the unique identifier (like the actual ProviderId value)
    org_id: Optional[int] = None,  # Optional organization ID filter
    suborg_id: Optional[int] = None,  # Optional sub-organization ID filter
    user_id: Optional[str] = None  # ID of the user performing the action
) -> List[Dict]:
    """
    This will update records in the given model table based on a unique field to set IsActive = False.

    :param model: The SQLAlchemy model class to be updated
    :param field: The name of the unique identifier field (e.g., 'ProviderId')
    :param value: The value of the unique identifier to filter the record (e.g., the actual ProviderId value)
    :param org_id: The Organization ID to filter by (optional)
    :param suborg_id: The Sub-Organization ID to filter by (optional)
    :param user_id: The user ID performing the update (optional)
    :param db: The session for DB interaction
    :return: A list of updated records as dictionaries
    """

    # Create the filter details based on the input arguments
    filter_details = { 
        field: value,  # Unique identifier field (e.g., ProviderId)
        "IsActive": True  # Only get active records
    }

    # Add organization ID to the filter if provided
    if org_id is not None:
        filter_details["OrganizationId"] = org_id

    # Add sub-organization ID to the filter if provided
    if suborg_id is not None:
        filter_details["SubOrganizationId"] = suborg_id

    print(filter_details)  # For debugging, see what filters are applied

    # Query the records using the filters
    record_instances = db.query(model).filter_by(**filter_details).first()
    if not record_instances:
        # If no records are found, raise an error
        error_detail = ("Records with {field} {value} not found or already inactive").format(
            field=field,
            value=value
        )
        raise HTTPException(
            status_code=NotFoundError.code,
            detail=error_detail
        )

    # Update the record with provided data
    record_instances.IsActive = False
    record_instances.ModifiedBy = user_id

    # Commit the changes to the database
    db.commit()
    db.refresh(record_instances)
    # Return the updated records as dictionaries
    return record_instances


def create_record(
        db: Union[Session, AsyncSession], 
        model_class: Type[as_declarative], 
        data: dict = None, 
        current_user_id: str = None, 
        current_organization_id: str = None,
        current_sub_organization_id: str = None,
        **kwargs
    ) -> Union[as_declarative, None]:
    """
    Generic function to create a record for any model.
    
    :param db: Database session (can be either Session or AsyncSession)
    :param model_class: SQLAlchemy model class
    :param data: Dictionary containing the data to insert
    :param current_user_id: User who is creating the record
    :param current_organization_id: Organization ID
    :param current_sub_organization_id: Sub-organization ID
    :param kwargs: Additional fields to be set
    :return: Created instance of the model class
    """
        # Check if data is None, if so, initialize it as an empty dictionary
    if data is None:
        data = {}

    instance = model_class(**data)
    
    # Set common fields
    instance.CreatedBy = current_user_id
    instance.ModifiedBy = current_user_id
    instance.OrganizationId = current_organization_id
    instance.SubOrganizationId = current_sub_organization_id
    
    # Set additional fields if provided
    if kwargs:
        for field, value in kwargs.items():
            if hasattr(instance, field):
                setattr(instance, field, value)
    
    # Add the instance to the session
    if isinstance(db, AsyncSession):
        # print("Async session detected - 150 Sai")  # For async session
        db.add(instance)
    elif isinstance(db, Session):
        # print("Sync session detected - 150 Charan")  # For sync session
        db.add(instance)
    
    return instance



def update_record(
    model_instance: Any,
    data: dict,
    user_id: str = None,
    **kwargs
) -> Union[as_declarative, None]:
    """
    This function updates the given model instance with new data.
    It also supports foreign key and unique index validations before updating the record.
    """
    # Update the record instance with the new data
    for key, value in data.items():
        if hasattr(model_instance, key):
            setattr(model_instance, key, value)
 
    # Conditionally update 'ModifiedBy' if the model has this attribute
    if user_id and hasattr(model_instance, "ModifiedBy"):
        setattr(model_instance, "ModifiedBy", user_id)
    return model_instance



class FilterParams(BaseModel):
    """Class to define the GET filters"""
    filter_query: str = Field(default='',description="Filter criteria for objects")
    page: int = Field(1, description="Page number for pagination")
    limit: Optional[int] = Field(None, description="Number of items per page")
    sort_by: str = Field(None, description="Field to sort by")
    sort_order: str = Field("asc", description="Sort order, either 'asc' (ascending) or 'desc' (descending)")
    choosen_fields: Optional[str] = Field(None, description="Comma-separated list of fields to include in the response")
    lock_id: Optional[str|int] = Field(None, description="Flag to show if the record will be locked or not")
    screen_name: Optional[str] = Field(default='',description="Provide  Screen name  for locking record")

