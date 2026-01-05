import re
import redis
from typing import Union, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi_jwt_auth_md import AuthJWT
import urllib.parse

from api.v1.Authentication.authhelper import authorize_endpoint 
releaserouter = APIRouter()
 
class Config:
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_user: Optional[str] = None
    redis_pass: Optional[str] = None
    redis_base: Optional[int] = None
    redis_timeout: int = 5
 
 
def lock_and_add_key(table_name: str, organization_id: int,  sessionid: str,user_id: str = None,suborganization_id: int = None ,lock_id:  Optional[str | int] = None):
    """
    Function to lock the records
   
    :param table_name: The modelname of the screen to lock
    :param record_id: The unique record field for the table to lock the record. eg RecId
    :param user_id: The user who locked the record
    :param sessionid: Will be from the user from the browser
    :param lock_id: Flag to show if the record will be locked or not
    """
    if lock_id:
        if Config.redis_user and Config.redis_pass:
            redis_url = f"redis://:{Config.redis_pass}@{Config.redis_host}:{Config.redis_port}/{Config.redis_base or 0}"
        else:
            redis_url = f"redis://{Config.redis_host}:{Config.redis_port}/{Config.redis_base or 0}"
 
        redis_client = redis.StrictRedis.from_url(redis_url, decode_responses=True)
 
        key = f"{table_name}:{lock_id}:{organization_id}:{suborganization_id}"
        lock_value = f"{user_id}:{sessionid}"
        expiration_time = 60  # 5 minutes (300 seconds)
 
        if redis_client.exists(key):
            stored_lock_value = redis_client.get(key)
            
            if stored_lock_value != lock_value:
                error_message = ("Record is locked by {user_id} with {sessionid}").format(user_id=user_id,sessionid=sessionid)
                raise HTTPException(status_code=400, detail=error_message)
        else:
            result = redis_client.set(key, lock_value, ex=expiration_time)
            if not result:
                raise HTTPException(status_code=500, detail="Failed to set key in Redis")
 
 
def release_lock(table_name: str, organization_id: int,  sessionid: str,suborganization_id: int = None, lock_id:  Optional[str | int] = None):
    if Config.redis_user and Config.redis_pass:
        redis_url = f"redis://:{Config.redis_pass}@{Config.redis_host}:{Config.redis_port}/{Config.redis_base or 0}"
    else:
        redis_url = f"redis://{Config.redis_host}:{Config.redis_port}/{Config.redis_base or 0}"
 
    redis_client = redis.StrictRedis.from_url(redis_url, decode_responses=True)
 
    key = f"{table_name}:{lock_id}:{organization_id}:{suborganization_id}"
 
    if redis_client.exists(key):
        redis_client.delete(key)
        print("Lock Released Successfully")
        return {"message": "Lock released successfully."}
   
 
@releaserouter.post("/release_lock")
async def release_lock_api(
    request:Request,
    lock_id: Union[str, int],
    screen_name: str = None,
    Authorize: AuthJWT = Depends()
):
    # Authorize and Extract UserId, OrganizationId and SubOrganization from JWT token
    current_user_id, current_organization_id = authorize_endpoint(Authorize)
   
    # Extract sessionid from headers
    sessionid = request.headers.get('DigiSessionID')
    print("sessionid", sessionid)
       
    return release_lock(table_name=screen_name, organization_id=current_organization_id, lock_id=lock_id, sessionid=sessionid)
 
 
def extract_rec_id_from_filter(objects_filter: str) -> Optional[int]:
    # Decode the URL-encoded filter string
    decoded_filter = urllib.parse.unquote(objects_filter)
   
    # Define a regex pattern to match any table name followed by .RecId__eq
    pattern = re.compile(r"(.*)\.RecId__eq=(\d+)")
   
    # Split the filter by commas (assuming multiple conditions are separated by commas)
    filters = decoded_filter.split(",")
   
    # Loop through each filter condition and check for the pattern
    for f in filters:
        match = pattern.search(f.strip())
        if match:
            # Extract the RecId value and convert it to an integer
            rec_id = int(match.group(2))
            print(rec_id)
            return rec_id
   
    # Return None if no RecId was found
    return None
 
 
def check_record_lock(table_name: str, organization_id: int,  sessionid: str,user_id: str = None,suborganization_id: int = None ,lock_id:  Optional[str | int] = None):
    """
    Function to lock the records
   
    :param table_name: The modelname of the screen to lock
    :param record_id: The unique record field for the table to lock the record. eg RecId
    :param user_id: The user who locked the record
    :param sessionid: Will be from the user from the browser
    :param lock_id: Flag to show if the record will be locked or not
    """
    if lock_id:
        if Config.redis_user and Config.redis_pass:
            redis_url = f"redis://:{Config.redis_pass}@{Config.redis_host}:{Config.redis_port}/{Config.redis_base or 0}"
        else:
            redis_url = f"redis://{Config.redis_host}:{Config.redis_port}/{Config.redis_base or 0}"
 
        redis_client = redis.StrictRedis.from_url(redis_url, decode_responses=True)
 
        key = f"{table_name}:{lock_id}:{organization_id}:{suborganization_id}"
        lock_value = f"{user_id}:{sessionid}"
        expiration_time = 60  # 5 minutes (300 seconds)
 
        if redis_client.exists(key):
            stored_lock_value = redis_client.get(key)
            
            if stored_lock_value != lock_value:
                error_message = ("Record is locked by {user_id} with {sessionid}").format(user_id=user_id,sessionid=sessionid)
                raise HTTPException(status_code=400, detail=error_message)
            return None
        return None