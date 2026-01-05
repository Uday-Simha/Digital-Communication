from fastapi import HTTPException
import phonenumbers

# Function to validate a list of field-phone number pairs globally
def validate_phones(field_phone_pairs):
    # List to store fields with invalid phone numbers
    invalid_phone_fields = []

    # Iterate through each field-phone number pair
    for field, phone_number in field_phone_pairs:
        # Check if the phone number is non-empty and valid
        if phone_number and not validate_phone_number(phone_number):
            # Add the field to the list of invalid phone fields
            invalid_phone_fields.append(field)

    # Return the list of fields with invalid phone numbers
    return invalid_phone_fields


# Function to validate a phone number globally
def validate_phone_number(phone_number: str) -> bool:
    try:
        # Parse the phone number with no region specified (global validation)
        parsed_number = phonenumbers.parse(phone_number, None)

        # Check if the parsed number is a valid phone number
        if not phonenumbers.is_valid_number(parsed_number):
            raise HTTPException(
                status_code=400,
                detail= f"Invalid data entered for Phone No. Please correct and try again: {phone_number}"
            )
        return True

    except phonenumbers.NumberParseException as e:
        # Raise an HTTPException with structured error details
        raise HTTPException(
            status_code=400,
            detail=f"Error parsing phone number '{phone_number}': {e}"
        )