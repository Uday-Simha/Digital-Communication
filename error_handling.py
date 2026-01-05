import os
import re
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import requests
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError,DataError
from fastapi import HTTPException, Request
from typing import Union
from dotenv import load_dotenv

load_dotenv()
 
def filter_fields(field_names, field_values):
    """Helper function to filter out specific fields."""
    excluded_fields = {"OrganizationId", "SubOrganizationId"}
    filtered_fields = [
        (field, value) for field, value in zip(field_names, field_values)
        if field not in excluded_fields
    ]
    return filtered_fields


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    custom_errors = []

    for error in exc.errors():
        # Check for the correct error type for enum validation
        if error["type"] in ["enum", "value_error.enum"]:
            # Extract the expected values from the error context
            expected_values = error["ctx"].get("expected", "")
            field = str(error["loc"][-1])  # Get the last part of the location
            
            # Construct the custom error message
            custom_errors.append(f"Invalid enum value for '{field}' field. Valid values are: {expected_values}.")

        elif error["type"] in ["string_type"]:
            field = str(error["loc"][-1])  # Get the last part of the location
            
            # Construct the custom error message
            custom_errors.append(f"Invalid data type for '{field}' field.")
        else:
            # For other types of validation errors, you can keep the default message or customize it
            custom_errors.append(error["msg"])

    # Join all custom error messages into a single string
    message = " | ".join(custom_errors)
    return JSONResponse(status_code=422, content={"detail": {"message": message}})
 
 
def handle_exception(ex: Union[Exception, HTTPException],target_language: str = 'en'):
 
    if isinstance(ex, HTTPException):
        translated_message = translate_message(str(ex.detail), target_language)
        return translated_message, ex.status_code
    
    if isinstance(ex, ValueError):
        translated_message = translate_message(str(ex.detail), target_language)
        return translated_message, HTTP_BAD_ERROR_REQUEST

   
    # if isinstance(ex, HTTPException):
    #     raise ex  
   
    # if isinstance(ex, DataError):
    #     error_msg = str(ex.orig).lower()
    #     print("from 22 error handling Full Error Message:", error_msg)  # Debugging step
 
    #     match_truncation = re.search(r"value too long for type character varying\((\d+)\)", error_msg)
       
    #     column_match = re.search(r"column \"(.*?)\"", error_msg)
 
    #     max_length = match_truncation.group(1) if match_truncation else "unknown"
    #     column_name = column_match.group(1) if column_match else "unknown column"
 
    #     raise HTTPException(
    #         status_code=400,
    #         detail=f"Value too long for {column_name}. Maximum allowed length is {max_length} characters."
    #     )
   
    if isinstance(ex, SQLAlchemyError):
        error_msg = str(ex.orig)
   
        if isinstance(ex, IntegrityError):
            # error_msg = str(ex.orig).lower()  
 
            # Extract field names and values from PostgreSQL UNIQUE constraint violation
            match = re.search(r'Key \((.*?)\)=\((.*?)\) already exists', error_msg)
            if match:
                field_names = match.group(1).split(", ")
                field_values = match.group(2).split(", ")  
 
                # Clean field names and values
                field_names = [field.replace('"', '').strip() for field in field_names]
                field_values = [value.replace('"', '').strip() for value in field_values]
 
                # Filter out 'organizationid' and 'suborganizationid'
                filtered_fields = filter_fields(field_names, field_values)
 
                if not filtered_fields:
                    error_message = ", ".join(f"{field}: {value}" for field, value in filtered_fields)
                    translated_message = translate_message(f"Duplicate entry found for {error_message}", target_language)
                    return translated_message, HTTP_STATUS_UNIQUE_CONSTRAINT_VIOLATION
                    # raise HTTPException(status_code=409, detail=translated_message)
 
                # Construct the final error message
                error_message = ", ".join(f"{field}: {value}" for field, value in filtered_fields)
                translated_message = translate_message(f"Duplicate entry found for {error_message}", target_language)
                return translated_message, HTTP_STATUS_UNIQUE_CONSTRAINT_VIOLATION
 
                # raise HTTPException(status_code=409, detail=translated_message)
           
            match_postgres = re.search(r'null value in column ["\']?(.*?)["\']? violates not-null constraint', error_msg)
            match_mssql = re.search(r"field '(.*?)' of relation .*? cannot be null", error_msg)
 
            if match_postgres or match_mssql:
                field_name = match_postgres.group(1) if match_postgres else match_mssql.group(1)
               
                # Extract only the field name and ignore additional text
                field_name = field_name.split()[0].replace('"', '').replace("'", "").strip()  
                translated_message = translate_message(f"Field {field_name} cannot be null.", target_language)
                return translated_message, HTTP_BAD_ERROR_REQUEST
                # raise HTTPException(status_code=400, detail=translated_message)
 
           
            # Extract field name from MSSQL UNIQUE constraint violation
            match = re.search(r'column \'(.*?)\' in object', error_msg)
            if match:
                field_name = match.group(1).replace("'", "").strip()
                translated_message = translate_message(f"Duplicate entry found for {field_name}", target_language)
                return translated_message, HTTP_STATUS_UNIQUE_CONSTRAINT_VIOLATION  
                # raise HTTPException(status_code=409, detail=translated_message)
           
            # Handle FOREIGN KEY constraint violations
            elif (
                "foreign key" in error_msg
                or "conflicted with the foreign key constraint" in error_msg
            ):
                # Extract the foreign key constraint name
                match_fk = re.search(r'foreign key constraint "(.*?)"', error_msg) or re.search(r'conflicted with the FOREIGN KEY constraint \'(.*?)\'', error_msg)
               
                # Extract the key and value that caused the violation
                match_value = re.search(r'Key \((.*?)\)=\((.*?)\)', error_msg) or re.search(r'column \'(.*?)\' in object', error_msg)
 
                if match_fk:
                    constraint_name = match_fk.group(1)
                else:
                    constraint_name = "unknown constraint"
 
                if match_value:
                    # Extract field names and values
                    field_names = match_value.group(1).strip().split(", ")
                    field_values = match_value.group(2).strip().split(", ")
 
                    # Filter out unwanted fields
                    filtered_fields = filter_fields(field_names, field_values)
 
                    if filtered_fields:
                        # Construct the error message with only the relevant field
                        relevant_field_name, relevant_field_value = filtered_fields[0]  # Get the first relevant field
                        translated_message = translate_message(f"Foreign key violation for {relevant_field_name}: {relevant_field_value}.", target_language)
                        return translated_message, HTTP_BAD_ERROR_REQUEST  
                        # raise HTTPException(status_code=400, detail=translated_message)
                    else:
                        translated_message = translate_message(f"Foreign key violation on constraint: {constraint_name}. Please check the related records.", target_language)
                        return translated_message, HTTP_BAD_ERROR_REQUEST  
                        # raise HTTPException(status_code=400, detail=translated_message)
                else:
                    translated_message = translate_message(f"Foreign key violation on constraint: {constraint_name}. Please check the related records.", target_language)
                    return translated_message, HTTP_BAD_ERROR_REQUEST  
                    # raise HTTPException(status_code=400, detail=translated_message)
               
        elif isinstance(ex, OperationalError):
            # Handle database connection errors
            error_msg = str(ex.orig) if ex.orig else "Database connection error occurred."
           
            # Log the error message for debugging (optional)
            # logger.error(f"OperationalError: {error_msg}")
 
            # Check for common keywords in the error message for PostgreSQL
            if "could not connect to server" in error_msg.lower() or "connection refused" in error_msg.lower():
                translated_message = translate_message("Database connection lost. Please try again later.", target_language)
                raise HTTPException(status_code=503, detail=translated_message)
           
            # Check for common keywords in the error message for MSSQL
            if "login failed" in error_msg.lower() or "database does not exist" in error_msg.lower():
                translated_message = translate_message("Database connection lost or database does not exist. Please try again later.", target_language)
                raise HTTPException(status_code=503, detail=translated_message)
           
            # Specific handling for PostgreSQL database not found
            if "database" in error_msg.lower() and "does not exist" in error_msg.lower():
                translated_message = translate_message("The specified database does not exist.", target_language)
                raise HTTPException(status_code=404, detail=translated_message)
           
            # Fallback for other operational errors
            translated_message = translate_message("Database connection error occurred.", target_language)
            raise HTTPException(status_code=500, detail=translated_message)
 
         
        else:
            raise HTTPException(status_code=500, detail=translate_message(error_message, target_language))
 
    error_message = str(ex)
    if len(error_message) == 0:
        raise HTTPException(status_code=401, detail=translate_message("Permission Denied. Please Provide Bearer Token", target_language))
    else:
        raise HTTPException(status_code=500, detail=translate_message(error_message, target_language))
 
def extract_detail_message(exception_message: str) -> str:
    detail_keyword = "DETAIL: "
    start_index = exception_message.find(detail_keyword)
    if start_index != -1:
        detail_message = exception_message[start_index + len(detail_keyword):]
        return detail_message.strip()
    return "An error occurred with the database"

def translate_message(q,target,source='en',Map_translation=True,Map_targets=["fr", "ar", "zh"]):
    url = os.getenv("NGROK_URL")
    url = f"{url}/trans/translation"
    headers = {
        "accept": "application/json",
        "API-key": "xkzeri-yqtLSxh6DqV3abO7gqehZtwaZgKt-hbgs1Iok7n51Pc0pK6jzXY2HDIPS1Wd2WCw4BeBauzpIGvC1fhAgW_14E-8847bL2qSgU5EZIU9pi3Kw",
        "Content-Type": "application/json"
    }
    payload = {
        "q": q,
        "source": source,
        "target": target,
        "Map_translation": Map_translation,
        "Map_targets": Map_targets
    }
 
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=5)
        if response.status_code == 200:
            translated_text = response.json()
            return translated_text.get("translation", q)
        else:
            return q
    except requests.exceptions.RequestException as e:
        # Any network error, timeout, connection refused, etc.
        print(f"Translation service unavailable: {e}")
        return q
 
   
HTTP_STATUS_UNIQUE_CONSTRAINT_VIOLATION = 409
HTTP_STATUS_FOREIGN_KEY_VIOLATION = 404
HTTP_STATUS_INTERNAL_SERVER_ERROR = 500
HTTP_BAD_ERROR_REQUEST = 400
 
def handle_database_error(exc: Exception, target_language: str = 'en') -> tuple:
    if isinstance(exc, IntegrityError):
        orig_exception = getattr(exc, 'orig', None)
        print(f"Original exception: {orig_exception}")
 
        # Ensure the exception message is in string format
        detail_message = extract_detail_message(str(orig_exception)) if orig_exception else "Integrity constraint violated"
        translated_message = translate_message(detail_message, target_language)
 
        if orig_exception:
            # Attempt to extract the constraint name from the original exception
            constraint_name = getattr(orig_exception, 'constraint', None)
            if constraint_name is None:
                # If constraint is None, try to extract it from the error message
                error_message = str(orig_exception)
                print("Error message:", error_message)  # Debugging line
                if 'unique' in error_message.lower():
                    constraint_name = 'unique'
                elif 'foreign key' in error_message.lower():
                    constraint_name = 'foreign key'
                elif 'email' in error_message.lower():
                    constraint_name = 'email'
                elif 'phonenumber' in error_message.lower():
                    constraint_name = 'phonenumber'
 
 
            print("Constraint name:", constraint_name)  # Debugging line
 
            if constraint_name:
                if 'unique' in constraint_name.lower():
                    print("Unique constraint violation detected.")
                    return translated_message, HTTP_STATUS_UNIQUE_CONSTRAINT_VIOLATION
               
                elif 'foreign key' in constraint_name.lower():
                    print("Foreign key constraint violation detected.")
                    return translated_message, HTTP_STATUS_FOREIGN_KEY_VIOLATION
               
                elif 'email' in constraint_name.lower():
                    print("Email violation detected.")
                    return translated_message, HTTP_BAD_ERROR_REQUEST
               
                elif 'phonenumber' in constraint_name.lower():
                    print("PhoneNumber violation detected.")
                    return translated_message, HTTP_BAD_ERROR_REQUEST
 
        print("Returning default message and status code.")
        return translated_message, HTTP_STATUS_INTERNAL_SERVER_ERROR
 
    elif isinstance(exc, HTTPException):
        print("HTTPException caught:", exc.detail)
 
        # Ensure exc.detail is a string before translating
        translated_message = translate_message(str(exc.detail), target_language)
        return translated_message, exc.status_code
 
    else:
        # detail = "An error occurred with the database"
        detail=str(exc)
        translated_message = translate_message(detail, target_language)
        return translated_message, HTTP_STATUS_INTERNAL_SERVER_ERROR
