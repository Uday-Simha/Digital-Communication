#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Global business exception class

When business code executes abnormally, you can use raise xxxError to trigger internal errors. It implements exceptions with background tasks as much as possible, but it does not apply to **custom response status codes**
If you are required to use **custom response status code**, you can return directly by return await response_base.fail(res=CustomResponseCode.xxx)
"""  # noqa: E501
from typing import Any

from fastapi import FastAPI, HTTPException
from starlette.background import BackgroundTask

from common.response.response_code import CustomErrorCode, StandardResponseCode


class BaseExceptionMixin(Exception):
    code: int

    def __init__(self, *, msg: str = None, data: Any = None, background: BackgroundTask | None = None):
        self.msg = msg
        self.data = data
        # The original background task: https://www.starlette.io/background/
        self.background = background


class HTTPError(HTTPException):
    def __init__(self, *, code: int, msg: Any = None, headers: dict[str, Any] | None = None):
        super().__init__(status_code=code, detail=msg, headers=headers)


class CustomError(BaseExceptionMixin):
    def __init__(self, *, error: CustomErrorCode, data: Any = None, background: BackgroundTask | None = None):
        self.code = error.code
        super().__init__(msg=error.msg, data=data, background=background)


class RequestError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_400

    def __init__(self, *, msg: str = 'Bad Request', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)


class ForbiddenError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_403

    def __init__(self, *, msg: str = 'Forbidden', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)


class NotFoundError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_404

    def __init__(self, *, msg: str = 'Not Found', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)


class ServerError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_500

    def __init__(
        self, *, msg: str = 'Internal Server Error', data: Any = None, background: BackgroundTask | None = None
    ):
        super().__init__(msg=msg, data=data, background=background)


class GatewayError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_502

    def __init__(self, *, msg: str = 'Bad Gateway', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)


class AuthorizationError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_401

    def __init__(self, *, msg: str = 'Permission Denied', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)

class CreationRecord(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_201

    def __init__(self, *, msg: str = 'New Request Successful', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)

class SuccessMessage(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_200

    def __init__(self, *, msg: str = 'Success', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)

class UnProcessableError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_422

    def __init__(self, *, msg: str = 'The Request Parameter is Illegal', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)

class ConflictError(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_409

    def __init__(self, *, msg: str = 'Conflict', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)


class TokenError(HTTPError):
    code = StandardResponseCode.HTTP_401

    def __init__(self, *, msg: str = 'Not Authenticated', headers: dict[str, Any] | None = None):
        super().__init__(code=self.code, msg=msg, headers=headers or {'WWW-Authenticate': 'Bearer'})

class TooManyRequestError(HTTPError):
    code = StandardResponseCode.HTTP_429

    def __init__(self, *, msg: str = 'Too many requests, server limit', headers: dict[str, Any] | None = None):
        super().__init__(code=self.code, msg=msg, headers=headers or {'WWW-Authenticate': 'Bearer'})

class InvalidOperator(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_422
 
    def __init__(self, *, msg: str = 'Invalid Operator', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
 
class InvalidField(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_422
 
    def __init__(self, *, msg: str = 'Invalid Field', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
 
class InvalidValue(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_422
 
    def __init__(self, *, msg: str = 'Invalid Value', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
 
class InvalidFilter(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_422
 
    def __init__(self, *, msg: str = 'Invalid filter', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)


def exception_errors(ex):
    if isinstance(ex, HTTPException):
        raise ex 

    error_message = str(ex)  # Get the error message from the exception
    if len(error_message) == 0:
        
        raise HTTPException(status_code=401, detail="Permission Denied. Please Provide Bearer Token")
    else:
        raise HTTPException(status_code=500, detail=error_message)
    


class PolicyWarningException(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_430
 
    def __init__(self, *, msg: str = 'Policy Warning', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
 
class PolicyJustificationException(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_428
 
    def __init__(self, *, msg: str = 'Policy Justification Required', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
 
class PolicyErrorException(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_406  # Custom error code
 
    def __init__(self, *, msg: str = 'Policy Error', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
 
       
class PolicyAutoApprove(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_200  # 200 OK
 
    def __init__(self, *, msg: str = 'Policy Auto Approved', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
       
       
class PolicyAutoReject(BaseExceptionMixin):
    code = StandardResponseCode.HTTP_400  # 400 Bad Request
 
    def __init__(self, *, msg: str = 'Policy Auto Rejected', data: Any = None, background: BackgroundTask | None = None):
        super().__init__(msg=msg, data=data, background=background)
       