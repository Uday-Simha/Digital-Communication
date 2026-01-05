import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi_jwt_auth_md import AuthJWT
from fastapi import Request
from prometheus_client import Counter, Histogram
from common.metrics import http_requests_total,http_request_duration_seconds


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        handler = request.url.path
        request_method = request.method 
        print("from MetricsMiddleware:", handler)

        # Skip processing for /metrics endpoint
        if handler in ["/metrics", "/api/v1/tenant/auth/login/","/favicon.ico"]:
            return await call_next(request)

        OrganizationId = "unknown"  # Default value
        client_ip = request.client.host  # Extract IP address from the request
        try:
            print("Initializing AuthJWT")
            Authorize = AuthJWT(request)  # Initialize `AuthJWT`
            Authorize.jwt_required()  # Validate token

            raw_jwt = Authorize.get_raw_jwt()  # Extract JWT payload
            OrganizationId = raw_jwt.get("OrganizationId", "unknown")  # Extract OrganizationId
            
            print("Extracted OrganizationId 28:", OrganizationId)
        except Exception as e:
            print(f"Exception in MetricsMiddleware: {e}")

        start_time = time.time()

        response = await call_next(request)
        status_code = response.status_code  
        request_duration = time.time() - start_time
        
        # Explicitly convert OrganizationId to string (Prometheus requires string labels)
        http_requests_total.labels(handler=handler,method=request_method, organization_id=str(OrganizationId),status=str(status_code),ip=client_ip).inc()
        http_request_duration_seconds.labels(handler=handler,method=request_method, organization_id=str(OrganizationId), ip=client_ip).observe(request_duration)

        print(f"Request Duration for {handler}: {request_duration:.3f} seconds | IP: {client_ip}")

        # response = await call_next(request)
        return response