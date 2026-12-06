from fastapi import APIRouter

from domain import protocol_routes, session_routes, trial_routes, zone_routes

router = APIRouter()
for module in (zone_routes, session_routes, trial_routes, protocol_routes):
    router.include_router(module.router)
