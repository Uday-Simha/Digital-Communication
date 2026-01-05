from typing import Dict, List, Optional, Type, TypeVar
from sqlalchemy.ext.declarative import DeclarativeMeta

T = TypeVar("T") 

def apply_chosen_fields(data: List[T], model_class: Type[DeclarativeMeta], choosen_fields: Optional[str] = None):
    # Get all fields in the model (assuming it's a SQLAlchemy model)
    all_fields = model_class.__table__.columns.keys()

    # Convert comma-separated string to list of chosen fields
    choosen_fields_list = choosen_fields.split(",") if choosen_fields else all_fields

    # Filter chosen fields if provided
    selected_fields = [field for field in choosen_fields_list if field in all_fields]

    # Create a new list of dictionaries with only the chosen fields
    data_filtered = [
        {field: getattr(record, field) for field in selected_fields}
        for record in data
    ] if selected_fields else data

    return data_filtered


def apply_chosen_fields_multiple_models(
    data: List[T], 
    model_fields: Dict[Type[DeclarativeMeta], Optional[str]]
):
    """
    Apply chosen fields to data from multiple models.
    
    :param data: List of data records.
    :param model_fields: Dictionary where keys are SQLAlchemy models and values are chosen fields (comma-separated string).
    :return: Filtered data with chosen fields applied to each model.
    """
    # Filter data based on chosen fields for each model
    data_filtered = []
    
    for record in data:
        record_dict = {}
        
        for model_class, choosen_fields in model_fields.items():
            # Get all fields in the model (assuming it's a SQLAlchemy model)
            all_fields = model_class.__table__.columns.keys()

            # Convert comma-separated string to list of chosen fields
            choosen_fields_list = choosen_fields.split(",") if choosen_fields else all_fields

            # Filter chosen fields if provided
            selected_fields = [field for field in choosen_fields_list if field in all_fields]

            # Add the chosen fields for this model to the record's dictionary
            record_dict.update({
                field: getattr(record, field, None) for field in selected_fields
            })
        
        # Append the filtered record to the new list
        data_filtered.append(record_dict)
    
    return data_filtered