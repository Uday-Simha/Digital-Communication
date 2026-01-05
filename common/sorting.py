from fastapi import HTTPException

def sort_data(data, sort_by=None, sort_order="asc"):
    if sort_by:
        
        if isinstance(sort_by, str):
            sort_by = sort_by.split(",")

        # Check if the provided sort order is valid
        if sort_order not in ['asc', 'desc']:
            raise HTTPException(status_code = 400, detail = "Invalid Sort Order")
        
        # Sort the data by all specified fields
        data.sort(
            key=lambda x: tuple(getattr(x, field) for field in sort_by),
            reverse=(sort_order == "desc")
        )
    
    return data


def get_paginated_data(query, page: int, limit: int, sort_by: str = None, sort_order: str = "asc"):
    # Apply pagination
    offset = (page - 1) * limit
    result = query.offset(offset).limit(limit)
 
    # Apply sorting
    if sort_by:
        if sort_order == "asc":
            result = result.order_by(getattr(query.column_descriptions[0]['entity'], sort_by))
        elif sort_order == "desc":
            result = result.order_by(getattr(query.column_descriptions[0]['entity'], sort_by).desc())
    
    return result