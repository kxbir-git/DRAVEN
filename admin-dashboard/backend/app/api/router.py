from fastapi import APIRouter

from app.api.routes import (
    activity,
    auth,
    categories,
    customers,
    dashboard,
    finance,
    messages,
    orders,
    products,
    reports,
    schedule,
    settings,
    tasks,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(orders.router)
api_router.include_router(customers.router)
api_router.include_router(products.router)
api_router.include_router(categories.router)
api_router.include_router(activity.router)
api_router.include_router(tasks.router)
api_router.include_router(schedule.router)
api_router.include_router(messages.router)
api_router.include_router(finance.router)
api_router.include_router(reports.router)
api_router.include_router(settings.router)
api_router.include_router(users.router)
