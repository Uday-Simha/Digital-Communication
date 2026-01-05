from typing import List, Dict, Optional, Type, Any, Union
from common.convert_to_unix_timestamp import convert_to_unix_timestamp_milliseconds, org_default_timezone_value
from common.choosenfields import apply_chosen_fields
from common.sorting import sort_data
from common.pagination import get_split_paginated_data
from multipleobjectfilter.multipleobjectfilter import apply_filters_to_query, generate_filter_config
from sqlalchemy.orm import Session
import time
from sqlalchemy import inspect, DateTime
from sqlalchemy.dialects import postgresql

def get_filtered_data(
    db: Session,
    model: Type,
    filter_query: str,
    page: Optional[int] = 1,
    org_id: int = None,  # org_id is mandatory
    limit: Optional[int] = None,
    sort_by: Optional[List[str]] = None,
    sort_order: str = 'asc',
    choosen_fields: Optional[str] = None,
    sub_org_id: Optional[int] = None,  # sub_org_id remains optional
    user_id : Optional[str]=None
) -> List[dict]:
    """
    Fetch filtered, sorted, choosen_fields, and paginated data from the database.

    Parameters:
        - db: The current database session.
        - model: The SQLAlchemy model to query.
        - filter_query: A string representing the filters to apply.
        - page: The page number for pagination.
        - limit: Optional limit of records per page for pagination.
        - sort_by: Optional field to sort the data by.
        - sort_order: Sorting order, either 'asc' (default) or 'desc'.
        - choosen_fields: Optional string to select specific fields to return.
        - org_id: Mandatory filter based on the OrganizationId.
        - sub_org_id: Optional filter based on the SubOrganizationId.
    
    Returns:
    - A paginated list of dictionaries representing the filtered, sorted data.
    """

    # Generate model configurations
    model_configs = {model: generate_filter_config(model)}

    # Create base query
    base_query = db.query(model)
    
    if org_id:
        # Apply mandatory OrganizationId filter
        base_query = base_query.filter(model.OrganizationId == org_id)

    # Apply optional SubOrganizationId filter if provided
    if sub_org_id:
        base_query = base_query.filter(model.SubOrganizationId == sub_org_id)

    # Apply other filters
    print("from 64", filter_query)
    filtered_query = apply_filters_to_query(base_query, filter_query, model_configs)
    print("from 74",filtered_query.statement.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))
    # Fetch all the data (without pagination for now)
    data = filtered_query.all()

    # Apply sorting using the `sort_data` function
    sorted_data = sort_data(data, sort_by=sort_by, sort_order=sort_order)

    # Apply chosen fields using the `apply_chosen_fields` function
    filtered_fields_data = apply_chosen_fields(sorted_data, model, choosen_fields)
    
    # Apply pagination using the `get_split_paginated_data` function
    paginated_data = get_split_paginated_data(filtered_fields_data, page=page, limit=limit)

    # Fetch the default timezone value based on userId
    # default_TimeZone_Value = org_default_timezone_value(db = db,  org_id =org_id)
    # Fetch the default timezone value based on org_id
    # default_TimeZone_Value = org_default_timezone_value(db, org_id)

    # Dynamically inspect the model's columns
    mapper = inspect(model)
    timestamp_columns = [
        column.name for column in mapper.columns if isinstance(column.type, DateTime)
    ]

    # # Convert timestamps to Unix timestamps for dynamic timestamp fields
    # for data in paginated_data:
    #     for field in timestamp_columns:
    #         if field in data:
    #             data[field] = convert_to_unix_timestamp_milliseconds(data[field], default_TimeZone_Value)

    return paginated_data




def get_redis_filtered_data_onboarding(
    db: Session,
    model: Type,
    filter_query: str,
    page: Optional[int] = 1,
    org_id: int = None,  # org_id is mandatory
    limit: Optional[int] = None,
    sort_by: Optional[Union[str, List[str]]] = None, #Optional[List[str]] = None,
    sort_order: str = 'asc',
    choosen_fields: Optional[str] = None,
    sub_org_id: Optional[int] = None,   # sub_org_id is optional
    user_id : Optional[str]=None
) -> List[Dict[str, Any]]:
    """
    Fetch filtered, sorted, chosen fields, and paginated data from the database,
    with time tracking for performance monitoring.
 
    Parameters:
    - db: The current database session.
    - model: The SQLAlchemy model to query.
    - filter_query: A string representing the filters to apply.
    - page: The page number for pagination.
    - limit: Optional limit of records per page for pagination.
    - sort_by: Optional field to sort the data by.
    - sort_order: Sorting order, either 'asc' (default) or 'desc'.
    - choosen_fields: Optional string to select specific fields to return.
    - org_id: Mandatory filter based on the OrganizationId.
    - sub_org_id: Optional filter based on the SubOrganizationId.
 
    Returns:
    - A paginated list of dictionaries representing the filtered, sorted data.
    """

    # default_TimeZone_Value = org_default_timezone_value(db, org_id)
    start_time = time.time()
    # Generate model configurations
    model_configs = {model: generate_filter_config(model)}
    # # Cache key generated based on model and query parameters
    # cache_key = f"{model.__name__}_data_{sort_by}_{sort_order}_{choosen_fields}"
    # cached_data = redis_conn.get(cache_key)
 
    # if cached_data:
    #     print(f"Cache hit: Data fetched from cache in {time.time() - start_time:.2f} seconds")
    #     return json.loads(cached_data)
 
    # print(f"Cache miss: Fetching data from database...")
 
    query_start_time = time.time()
    base_query = db.query(model)
 
    # Apply mandatory OrganizationId filter
    if org_id:
        print("123")
        base_query = base_query.filter(model.OrganizationId == org_id)  
    # Apply optional SubOrganizationId filter if provided
    if sub_org_id:
        base_query = base_query.filter(model.SubOrganizationId == sub_org_id)
 
    try:
        # Apply other filters to the base query
        filtered_query = apply_filters_to_query(base_query, filter_query,model_configs)
    except Exception as e:
        print(f"Error applying filters: {e}")
        raise
 
    try:
        # Fetch all filtered data from the database
        data = filtered_query.all()
    except Exception as e:
        print(f"Error fetching data from database: {e}")
        raise
 
    query_end_time = time.time()
    print(f"Data fetched from database in {query_end_time - query_start_time:.2f} seconds")
 
    # Sort the data if necessary
    sort_start_time = time.time()
    try:
        sorted_data = sort_data(data, sort_by=sort_by, sort_order=sort_order)
    except Exception as e:
        print(f"Error sorting data: {e}")
        raise
 
    sort_end_time = time.time()
    print(f"Data sorted in {sort_end_time - sort_start_time:.2f} seconds")
 
    # Apply chosen fields if specified
    chosen_fields_start_time = time.time()
    try:
        filtered_fields_data = apply_chosen_fields(sorted_data, model, choosen_fields)
    except Exception as e:
        print(f"Error applying chosen fields: {e}")
        raise
 
    chosen_fields_end_time = time.time()
    print(f"Chosen fields applied in {chosen_fields_end_time - chosen_fields_start_time:.2f} seconds")
 
    # Apply pagination
    pagination_start_time = time.time()
    try:
        paginated_data = get_split_paginated_data(filtered_fields_data, page=page, limit=limit)
    except Exception as e:
        print(f"Error paginating data: {e}")
        raise
 
    pagination_end_time = time.time()
    print(f"Data paginated in {pagination_end_time - pagination_start_time:.2f} seconds")
 
    # Store the result in Redis cache
    # redis_conn.setex(cache_key, 300, json.dumps(paginated_data, cls=DateTimeEncoder))
 
    total_time = time.time() - start_time
    print(f"Total time taken: {total_time:.2f} seconds")
    # Dynamically inspect the model's columns
    mapper = inspect(model)
    timestamp_columns = [
        column.name for column in mapper.columns if isinstance(column.type, DateTime)
    ]
 
    return paginated_data


def get_redis_filtered_data(
    db: Session,
    model: Type,
    filter_query: str,
    page: Optional[int] = 1,
    org_id: int = None,  # org_id is mandatory
    limit: Optional[int] = None,
    sort_by: Optional[Union[str, List[str]]] = None, #Optional[List[str]] = None,
    sort_order: str = 'asc',
    choosen_fields: Optional[str] = None,
    sub_org_id: Optional[int] = None,   # sub_org_id is optional
    user_id : Optional[str]=None
) -> List[Dict[str, Any]]:
    """
    Fetch filtered, sorted, chosen fields, and paginated data from the database,
    with time tracking for performance monitoring.
 
    Parameters:
    - db: The current database session.
    - model: The SQLAlchemy model to query.
    - filter_query: A string representing the filters to apply.
    - page: The page number for pagination.
    - limit: Optional limit of records per page for pagination.
    - sort_by: Optional field to sort the data by.
    - sort_order: Sorting order, either 'asc' (default) or 'desc'.
    - choosen_fields: Optional string to select specific fields to return.
    - org_id: Mandatory filter based on the OrganizationId.
    - sub_org_id: Optional filter based on the SubOrganizationId.
 
    Returns:
    - A paginated list of dictionaries representing the filtered, sorted data.
    """
    # Fetch the default timezone value based on userId
    # default_TimeZone_Value = org_default_timezone_value(db = db,  org_id =org_id)
    # Fetch the default timezone value based on org_id
    # default_TimeZone_Value = org_default_timezone_value(db, org_id)
    start_time = time.time()
    # Generate model configurations
    model_configs = {model: generate_filter_config(model)}
    # # Cache key generated based on model and query parameters
    # cache_key = f"{model.__name__}_data_{sort_by}_{sort_order}_{choosen_fields}"
    # cached_data = redis_conn.get(cache_key)
 
    # if cached_data:
    #     print(f"Cache hit: Data fetched from cache in {time.time() - start_time:.2f} seconds")
    #     return json.loads(cached_data)
 
    # print(f"Cache miss: Fetching data from database...")
 
    query_start_time = time.time()
    base_query = db.query(model)
 
    # Apply mandatory OrganizationId filter
    if org_id:
        print("123")
        base_query = base_query.filter(model.OrganizationId == org_id)  
    # Apply optional SubOrganizationId filter if provided
    if sub_org_id:
        base_query = base_query.filter(model.SubOrganizationId == sub_org_id)
 
    try:
        # Apply other filters to the base query
        filtered_query = apply_filters_to_query(base_query, filter_query,model_configs)
    except Exception as e:
        print(f"Error applying filters: {e}")
        raise
 
    try:
        # Fetch all filtered data from the database
        data = filtered_query.all()
    except Exception as e:
        print(f"Error fetching data from database: {e}")
        raise
 
    query_end_time = time.time()
    print(f"Data fetched from database in {query_end_time - query_start_time:.2f} seconds")
 
    # Sort the data if necessary
    sort_start_time = time.time()
    try:
        sorted_data = sort_data(data, sort_by=sort_by, sort_order=sort_order)
    except Exception as e:
        print(f"Error sorting data: {e}")
        raise
 
    sort_end_time = time.time()
    print(f"Data sorted in {sort_end_time - sort_start_time:.2f} seconds")
 
    # Apply chosen fields if specified
    chosen_fields_start_time = time.time()
    try:
        filtered_fields_data = apply_chosen_fields(sorted_data, model, choosen_fields)
    except Exception as e:
        print(f"Error applying chosen fields: {e}")
        raise
 
    chosen_fields_end_time = time.time()
    print(f"Chosen fields applied in {chosen_fields_end_time - chosen_fields_start_time:.2f} seconds")
 
    # Apply pagination
    pagination_start_time = time.time()
    try:
        paginated_data = get_split_paginated_data(filtered_fields_data, page=page, limit=limit)
    except Exception as e:
        print(f"Error paginating data: {e}")
        raise
 
    pagination_end_time = time.time()
    print(f"Data paginated in {pagination_end_time - pagination_start_time:.2f} seconds")
 
    # Store the result in Redis cache
    # redis_conn.setex(cache_key, 300, json.dumps(paginated_data, cls=DateTimeEncoder))
 
    total_time = time.time() - start_time
    print(f"Total time taken: {total_time:.2f} seconds")
    # Dynamically inspect the model's columns
    mapper = inspect(model)
    timestamp_columns = [
        column.name for column in mapper.columns if isinstance(column.type, DateTime)
    ]
 
    # # Convert timestamps to Unix timestamps for dynamic timestamp fields
    # for data in paginated_data:
    #     for field in timestamp_columns:
    #         if field in data:
    #             data[field] = convert_to_unix_timestamp_milliseconds(data[field], default_TimeZone_Value)
    return paginated_data

