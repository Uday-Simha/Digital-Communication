import asyncio
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from contextlib import contextmanager
from common.exception.errors import exception_errors
from models.saas_models import RetrySettings
from database.db_psql import SessionLocal1
 
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
 

# Context manager to handle session lifecycle
@contextmanager
def catlog_db():
    db1 = SessionLocal1()
    try:
        yield db1
    finally:
        db1.close()
 
class RetryMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
 
    async def dispatch(self, request: Request, call_next):
        response = None
 
        try:
            # Function to fetch retry settings from the database based on the error code
            async def get_retry_settings(response_status_code):
                try:
                    with catlog_db() as db1:
                        # Query the RetrySettings table to find the settings for the provided response status code
                        result = db1.query(RetrySettings).filter(RetrySettings.ErrorCode == response_status_code).first()
                        if result:
                            return {"max_retries": result.MaxRetries, "delay": result.Delay, "error_codes": [result.ErrorCode]}
                        else:
                            return None
                except Exception as e:
                    exception_errors(e)
                    return None
 
            response = await call_next(request)
 
            # Fetch retry settings from the database based on the error code
            retry_settings = await get_retry_settings(response.status_code)
 
            if retry_settings:
                retries = retry_settings["max_retries"]
                retry_delay = retry_settings["delay"]
 
                attempts = 0
 
                while attempts < retries:
                    try:
                        # Retry only if the status code of the response matches any error code in RetrySettings
                        if response.status_code in retry_settings.get("error_codes", []):
                            attempts += 1
                            logger.info(f"Retry attempt {attempts}/{retries}")
                            await asyncio.sleep(retry_delay)
                            response = await call_next(request)  # Retry the request
                        else:
                            break
                    except Exception as ex:
                        attempts += 1
                        exception_errors(ex)
                        logger.info(f"Retry attempt {attempts}/{retries} due to exception")
                        await asyncio.sleep(retry_delay)
 
                if attempts >= retries:
                    error_message = "Retry Limit Exceeded"
                    response = JSONResponse(
                        status_code=429,
                        content={"detail": error_message}
                    )
                    response.headers["X-Custom-Header"] = "Retry"
                    logger.info(f"Final response after {attempts} retries")
                return response
            else:
                return response
        except Exception as ex:
            exception_errors(ex)
            return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

