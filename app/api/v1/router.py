"""
API v1 Router Aggregator.
"""

from fastapi import APIRouter
from app.api.v1 import chat, health, policy, tools

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(chat.router)
api_v1_router.include_router(policy.router)
api_v1_router.include_router(tools.router)
