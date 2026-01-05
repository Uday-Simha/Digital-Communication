from typing import List, TypeVar
from sqlalchemy.orm import Query

T = TypeVar("T")  # Declare a type variable for the model

 
def get_split_paginated_data1(query: Query, page: int, limit: int, sort_by: str = None, sort_order: str = "asc") -> List[T]:
    # Apply pagination
    offset = (page - 1) * limit
    result = query.offset(offset).limit(limit).all()
 
    # Apply sorting
    if sort_by:
        if sort_order == "asc":
            result = sorted(result, key=lambda x: getattr(x, sort_by))
        elif sort_order == "desc":
            result = sorted(result, key=lambda x: getattr(x, sort_by), reverse=True)
   
    return result


##Written by Venkatesh 
def get_split_paginated_data(data: List[dict], page: int, limit: int | None = None) -> List[dict]:
    # Check if limit is None, Need to fetch all the data 
    if limit is None:
        paginated_data = data
    else:
        # Calculate offset based on the page number and limit
        offset = (page - 1) * limit
        # Retrieve the paginated data based on offset and limit
        paginated_data = data[offset : offset + limit]

    return paginated_data