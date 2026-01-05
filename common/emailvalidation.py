from typing import List
import re
from fastapi import HTTPException
from common.exception.errors import RequestError

def validate_emails(emails: List[str]):
    """This function takes a list of emails along with corresponding field names and checks their format."""

    # List to store invalid field names
    invalid_fields = []
    # Iterate through each field name and email in the input list
    for field_name, email in emails:
        if email is not None and not is_valid_email(email):
        # if not is_valid_email(email):
            # If the email is not valid, add the corresponding field name to the list of invalid fields
            invalid_fields.append(field_name)
    if invalid_fields:
        error_message = ("Invalid data entered for email. Please correct and try again: {}").format(', '.join(invalid_fields))
        raise HTTPException(status_code=RequestError.code, detail=error_message)


def is_valid_email(email):
    '''This function checks if the given email is valid based on various criteria.'''
    
    # Check if the length of the email is within a valid range
    if len(email) < 6 or len(email) > 320:
        return False

    
    parts = email.split('@')
    
    # Check if there are exactly two parts after splitting
    if len(parts) != 2:
        return False
    
    # Check if there are exactly two parts after splitting
    local_part, domain_part = parts
    if not local_part or not domain_part:
        return False

    # Check if local part contains only alphanumeric characters, dots, '@', and '-'
    if not all(char.isalnum() or char in ['.', '@', '-'] for char in local_part):
        return False

    # Check if domain part contains only alphanumeric characters, dots, '@', and '-'
    if not all(char.isalnum() or char in ['.', '@', '-'] for char in domain_part):
        return False

    # Check for consecutive dots, dots at the beginning or end, or multiple consecutive dots
    if '.' in local_part[:1] or '.' in local_part[-1:] or '..' in local_part or '.' in domain_part[:1] or '.' in domain_part[-1:] or '..' in domain_part:
        return False

    # Check for a valid domain structure and ensure it is not an IP address
    if '.' not in domain_part or re.match(r'^\d+\.\d+\.\d+\.\d+$', domain_part):
        return False

    # Check if the email starts or ends with a hyphen
    if email.startswith('-') or email.endswith('-'):
        return False

    # Check for invalid combinations of hyphen and '@'
    if '-@' in email or '@-' in email:
        return False
    
    # If all the above checks pass, the email is considered valid
    return True
