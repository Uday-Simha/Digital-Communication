import time
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from fastapi import FastAPI, Request
from common.exception.errors import exception_errors


app = FastAPI()
 

class AccessMiddleware(BaseHTTPMiddleware):
    try:
        async def dispatch(self,request: Request, call_next:RequestResponseEndpoint):
            

            # Record the start time to measure processing duration
            start_time = time.time()

            # Pass the request to the next middleware or route handler
            response = await call_next(request)
            

            # Calculate the processing time
            process_time = time.time() - start_time
           

            # Add the processing time to the response headers
           
            return response
        
    except Exception as ex:
        exception_errors(ex)
