from fastapi import APIRouter
from api.v1.Authentication.auth import SignUprouter
from api.v1.Global.Global import GlobalMastersrouter
from common.locking import releaserouter
from api.v1.Masters.Users.user import userouter,userprofilepicsrouter,usersettingsrouter  
from  api.v1.Masters.Organization.organization import organizationrouter,Orgsettingsrouter,Orgprofilepicturerouter,orgproviderconnectionsettingsrouter,orgtemplatesrouter
from api.v1.Masters.Channels.channels import channelsrouter,webhook_router 
from api.v1.Masters.Provider.provider import providersrouter,providerconfigrouter,providerconfigtriggerrouter
from api.v1.Masters.Template.template import templatesrouter
from api.v1.Masters.Messages.Messages import messagerouter

v1_router = APIRouter()

# Include router
v1_router.include_router(SignUprouter,prefix="/tenant/auth",tags=['Sign Up Organization'])
v1_router.include_router(GlobalMastersrouter,prefix="/global",tags=['Global masters'])
v1_router.include_router(releaserouter,prefix="/lockrelease",tags=['Release lock'])
v1_router.include_router(organizationrouter,prefix="/masters/organization",tags=['Organization'])
v1_router.include_router(Orgsettingsrouter,prefix="/masters/organization",tags=['Organization Settings'])
v1_router.include_router(Orgprofilepicturerouter,prefix="/masters/organization",tags=['Organization Profile Picture'])
v1_router.include_router(orgproviderconnectionsettingsrouter,prefix="/masters/organization",tags=['Organization Provider Connection Settings'])
v1_router.include_router(orgtemplatesrouter,prefix="/masters/organization",tags=['Organization Template'])
v1_router.include_router(userouter,prefix="/masters/users",tags=['User'])
v1_router.include_router(usersettingsrouter,prefix="/masters/users",tags=['UserSettings'])
v1_router.include_router(userprofilepicsrouter,prefix="/masters/users",tags=['Profile Picture'])
v1_router.include_router(channelsrouter,prefix="/masters/channels",tags=['Channels'])
v1_router.include_router(webhook_router,prefix="/masters/channels",tags=['Messeage'])
v1_router.include_router(providersrouter,prefix="/masters/providers",tags=['Providers'])
v1_router.include_router(providerconfigrouter,prefix="/masters/providers",tags=['Providers Config'])
v1_router.include_router(providerconfigtriggerrouter,prefix="/masters/providers",tags=['Providers Trigger'])
v1_router.include_router(templatesrouter,prefix="/masters/templates",tags=['Templates'])
v1_router.include_router(messagerouter,prefix="/masters/messages",tags=['Messages'])