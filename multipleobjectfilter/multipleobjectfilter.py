from sqlalchemy import inspect
from datetime import date, datetime, timezone
from sqlalchemy.sql.sqltypes import DateTime, Date, Integer, Float, Text, String, Enum, Boolean
from typing import List, Optional, Tuple
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from common.exception.errors import exception_errors
from sqlalchemy.orm import aliased
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import asc, desc, func, or_, and_
from fastapi_jwt_auth_md import AuthJWT
from dateutil.parser import parse


class Ops:
    eq = lambda field, value: field == value
    in_ = lambda field, value: field.in_(value)
    between= lambda field, start, end: field.between(start, end)
    # between = lambda field, value: field.between(*value)
    gt = lambda field, value: field > value
    lt = lambda field, value: field < value
    like = lambda field, value: field.like(value)
    startswith = lambda field, value: field.startswith(value)
    contains = lambda field, value: field.contains(value)
    not_eq = lambda field, value: or_(field != value, field.is_(None))  # ✅ Updated here
    # not_eq = lambda field, value: field != value
    gte = lambda field, value: field >= value
    lte = lambda field, value: field <= value
    not_contains = lambda field, value: ~field.contains(value)
    ends_with = lambda field, value: field.endswith(value)
    is_empty = lambda field, _: field == '' or field.is_(None)
    is_not_empty = lambda field, _: field != '' and field.isnot(None)
    false = lambda field, _: field == False
    true = lambda field, _: field == True

    eq.name = 'eq'
    in_.name = 'in_'
    between.name = 'between'
    gt.name = 'gt'
    lt.name = 'lt'
    like.name = 'like'
    startswith.name = 'startswith'
    contains.name = 'contains'
    not_eq.name = 'not_eq'
    gte.name = 'gte'
    lte.name = 'lte'
    not_contains.name = 'not_contains'
    ends_with.name = 'ends_with'
    is_empty.name = 'is_empty'
    is_not_empty.name = 'is_not_empty'
    false.name = 'false'
    true.name = 'true'


default_operations = {
    Integer: [Ops.eq, Ops.in_, Ops.gt, Ops.lt, Ops.between, Ops.not_eq, Ops.gte, Ops.lte],
    String: [Ops.eq, Ops.in_, Ops.like, Ops.startswith, Ops.contains, Ops.between, Ops.not_contains, Ops.ends_with, Ops.is_empty, Ops.is_not_empty],
    Text: [Ops.eq, Ops.in_, Ops.like, Ops.startswith, Ops.contains, Ops.between, Ops.not_contains, Ops.ends_with, Ops.is_empty, Ops.is_not_empty],
    Float: [Ops.eq, Ops.in_, Ops.gt, Ops.lt, Ops.between, Ops.not_eq, Ops.gte, Ops.lte],
    Date: [Ops.eq, Ops.in_, Ops.gt, Ops.lt, Ops.between, Ops.not_eq, Ops.gte, Ops.lte],
    DateTime: [Ops.eq, Ops.in_, Ops.gt, Ops.lt, Ops.between, Ops.not_eq, Ops.gte, Ops.lte],
    Enum: [Ops.eq, Ops.in_, Ops.not_eq],
    Boolean: [Ops.eq, Ops.not_eq, Ops.true, Ops.false]
}
def convert_value_to_column_type(value, field_obj):
    """
    Convert the string value to the correct type based on the SQLAlchemy field type.
    """
    try:
        column_type = type(field_obj.property.columns[0].type)
    
        if column_type == Boolean:
            return value.lower() == 'true'
        elif column_type == Integer:
            return int(value)
        elif column_type == Float:
            return float(value)
        elif column_type == Date or column_type == DateTime:
            print("80uday",column_type,value)
            # Handle Unix timestamps (in milliseconds)
            if len(value) >= 10 and value.isdigit():
                timestamp_in_seconds = int(value) / 1000  # Convert milliseconds to seconds
                return datetime.utcfromtimestamp(timestamp_in_seconds) # Use dateutil.parser to convert to date/datetime
            else:
                return parse(value).date() if column_type == Date else parse(value)
        elif column_type == String:
            return value
        else:
            return value  # Return the value as-is for unsupported types
    except Exception as e:
        raise ValueError(f"Failed to convert value '{value}' to type {column_type}: {e}")


# def convert_value_to_column_type(value, field_obj):
#     """
#     Convert the string value to the correct type based on the SQLAlchemy field type.
#     """
#     column_type = type(field_obj.property.columns[0].type)
    
#     if column_type == Boolean:
#         return value.lower() == 'true'
#     elif column_type == Integer:
#         return int(value)
#     elif column_type == Float:
#         return float(value)
#     elif column_type == Date or column_type == DateTime:
#         # Handle Unix timestamps (in milliseconds)
#         if len(value) >= 10 and value.isdigit():
#             timestamp_in_seconds = int(value) / 1000  # Convert milliseconds to seconds
#             return datetime.utcfromtimestamp(timestamp_in_seconds) # Use dateutil.parser to convert to date/datetime
#     elif column_type == String:
#         return value
#     else:
#         return value  # Return the value as-is for unsupported types

def get_paginated_data_multiple(query, page: int, limit: Optional[int] = None, sort_by: str = None, sort_order: str = 'asc') -> List[dict]:
    if limit is None:
        if sort_by:
            query = query.order_by(asc(sort_by) if sort_order == 'asc' else desc(sort_by))
        paginated_data = query
    else:
        offset = (page - 1) * limit
        if sort_by:
            query = query.order_by(asc(sort_by) if sort_order == 'asc' else desc(sort_by))
        paginated_data = query.offset(offset).limit(limit)
    
    return paginated_data


def generate_filter_config(model):
    mapper = inspect(model)
    filter_config = {}
    for column in mapper.columns:
        column_type = type(column.type)
        if column_type in default_operations:
            filter_config[column.name] = default_operations[column_type]
    return filter_config

def split_filter_query(filter_query, model_configs):
    model_queries = {model: {'and': [], 'or': []} for model in model_configs}
    
    if filter_query:
        and_queries = filter_query.split('&')
        for and_query in and_queries:
            or_queries = and_query.split('|')
            or_conditions = []
            for query in or_queries:
                try:
                    # Split the query into table.field__operation and value
                    if '=' in query:
                        table_field, operation_value = query.split('=')
                    else:
                        table_field = query
                        operation_value = None
                    
                    table, field_operation = table_field.split('.')
                    field_operation_split = field_operation.split('__')
                    if len(field_operation_split) == 1:
                        field = field_operation_split[0]
                        operation = 'eq'  # Default to equality if no operation is specified
                    else:
                        field, operation = field_operation_split

                    # Find the model and field type
                    for model, config in model_configs.items():
                        mapper = inspect(model)
                        model_table_name = mapper.tables[0].name
                        if table == model_table_name and field in config:
                            column_type = mapper.columns[field].type

                            # Handle value conversion based on the operation and field type
                            value = None
                            if operation_value is not None:
                                value = operation_value.strip()
                                if operation == "in_":
                                    value = [v.strip() for v in operation_value.split(',')]
                                elif operation == 'between':
                                    # value = tuple(v.strip() for v in operation_value.split('&'))
                                    values = [v.strip() for v in operation_value.split(',') if v.strip()]
                                    if len(values) != 2:
                                        raise ValueError(f"`between` operation requires exactly two values.")
                                    value = tuple(values)
                            or_conditions.append((model, field, operation, value))

                except Exception as ex:
                    print(f"Error parsing query: {query}, Error: {ex}")
                    exception_errors(ex)


            if or_conditions:
                model_queries[or_conditions[0][0]]['or'].append(or_conditions)

    return model_queries

def apply_filters_to_query(query, filter_query, model_configs):
    if not filter_query:
        return query

    # Split the filter query into models and conditions
    model_queries = split_filter_query(filter_query, model_configs)

    for model, conditions in model_queries.items():
        and_conditions = []
        for or_group in conditions['or']:
            or_conditions_list = []
            for condition in or_group:
                field_obj = getattr(model, condition[1], None)

                if field_obj is not None:
                    operation = getattr(Ops, condition[2], None)
                    if operation is not None:
                        # Handle 'in_' operation with a list of values
                        if condition[2] == 'in_':
                            values = condition[3]
                            if isinstance(values, list):  # Ensure values are a list
                                # Convert each value in the list to the correct type
                                typed_values = [convert_value_to_column_type(val, field_obj) for val in values]
                                or_conditions_list.append(operation(field_obj, typed_values))
                            # # Convert values to correct types
                            # typed_values = [convert_value_to_column_type(val, field_obj) for val in values]
                            # or_conditions_list.append(operation(field_obj, typed_values))
                            
                        # Handle 'between' operation
                        elif condition[2] == 'between':
                            # Check if condition[3] is a tuple or list (already iterable)
                            if isinstance(condition[3], (tuple, list)) and len(condition[3]) == 2:
                                typed_values = [convert_value_to_column_type(val, field_obj) for val in condition[3]]
                                or_conditions_list.append(operation(field_obj, *typed_values))

                        else:
                            # Convert the value to the correct type
                            typed_value = convert_value_to_column_type(condition[3], field_obj)
                            or_conditions_list.append(operation(field_obj, typed_value))

            if or_conditions_list:
                and_conditions.append(or_(*or_conditions_list))
        
        if and_conditions:
            query = query.filter(and_(*and_conditions))
    return query



# def split_filter_query(filter_query, model_configs):
#     model_queries = {model: {'and': [], 'or': []} for model in model_configs}
#     if filter_query:
#         and_queries = filter_query.split('&')
#         for and_query in and_queries:
#             or_queries = and_query.split('|')
#             or_conditions = []
#             for query in or_queries:
#                 try:
#                     table_field, operation_value = query.split('=')
#                     table, field_operation = table_field.split('.')
#                     field_operation_split = field_operation.split('__')
#                     if len(field_operation_split) == 1:
#                         field = field_operation_split[0]
#                         operation = 'eq'  # Assuming equality operation by default
#                     else:
#                         field, operation = field_operation_split

#                     # Find the model and field type
#                     for model, config in model_configs.items():
#                         mapper = inspect(model)
#                         model_table_name = mapper.tables[0].name
#                         if table == model_table_name and field in config:
#                             column_type = mapper.columns[field].type

#                             # Handle value conversion based on the operation and field type
#                             if operation == "in_":
#                                 value = [int(v.strip()) for v in operation_value.split(',')]
#                             elif operation == 'between':
#                                 value1, value2 = operation_value.split(',')

#                                 # Check if the field type is a string or integer
#                                 if isinstance(column_type.python_type, int):
#                                     value = (int(value1.strip()), int(value2.strip()))
#                                 else:
#                                     value = (value1.strip(), value2.strip())
#                             else:
#                                 # Convert to integer for RecId or use the value as string
#                                 value = int(operation_value.strip()) if field == 'RecId' else operation_value.strip()

#                             or_conditions.append((model, field, operation, value))
#                 except Exception as e:
#                     print(f"Error parsing query: {query}, Error: {e}")
#             if or_conditions:
#                 model_queries[or_conditions[0][0]]['or'].append(or_conditions)

#     return model_queries

# def apply_filters_to_query(query, filter_query, model_configs):
#     if not filter_query:
#         return query

#     # Split the filter query into models and conditions
#     model_queries = split_filter_query(filter_query, model_configs)

#     for model, conditions in model_queries.items():
#         and_conditions = []
#         for or_group in conditions['or']:
#             or_conditions_list = []
#             for condition in or_group:
#                 field_obj = getattr(model, condition[1], None)

#                 if field_obj is not None:
#                     operation = getattr(Ops, condition[2], None)
#                     if operation is not None:
#                         # Handle 'in_' operation with a list of values
#                         if condition[2] == 'in_':
#                             values = condition[3]
#                             # Convert values to correct types
#                             typed_values = [convert_value_to_column_type(val, field_obj) for val in values]
#                             or_conditions_list.append(operation(field_obj, typed_values))
                            
#                         # Handle 'between' operation
#                         elif condition[2] == 'between':
#                             # Check if condition[3] is a tuple or list (already iterable)
#                             if isinstance(condition[3], (tuple, list)) and len(condition[3]) == 2:
#                                 typed_values = [convert_value_to_column_type(val, field_obj) for val in condition[3]]
#                                 or_conditions_list.append(operation(field_obj, *typed_values))

#                         else:
#                             # Convert the value to the correct type
#                             typed_value = convert_value_to_column_type(condition[3], field_obj)
#                             or_conditions_list.append(operation(field_obj, typed_value))

#             if or_conditions_list:
#                 and_conditions.append(or_(*or_conditions_list))
        
#         if and_conditions:
#             query = query.filter(and_(*and_conditions))

#     return query



    

def query_results_to_json(results, column_descriptions):
    json_results = []
    for row in results:
        result_dict = {}
        for column, value in zip(column_descriptions, row):
            column_name = column['name']
            result_dict[column_name] = value
        json_results.append(result_dict)
    return json_results
