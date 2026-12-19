from fastapi import APIRouter, HTTPException, Query

from backend.app.services.analytics_service import (
    get_market_overview,
    get_property_distribution,
    get_top_districts,
    get_monthly_trends,
    get_data_quality,
    get_property_transactions,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Market Intelligence"],
)


def handle_analytics_error(error: Exception):
    raise HTTPException(
        status_code=500,
        detail=f"Analytics error: {str(error)}",
    )


@router.get("/overview")
def market_overview():
    try:
        return get_market_overview()
    except Exception as error:
        handle_analytics_error(error)


@router.get("/property-distribution")
def property_distribution():
    try:
        return get_property_distribution()
    except Exception as error:
        handle_analytics_error(error)


@router.get("/top-districts")
def top_districts(
    limit: int = Query(default=10, ge=1, le=50),
):
    try:
        return get_top_districts(limit)
    except Exception as error:
        handle_analytics_error(error)


@router.get("/monthly-trends")
def monthly_trends():
    try:
        return get_monthly_trends()
    except Exception as error:
        handle_analytics_error(error)


@router.get("/data-quality")
def data_quality():
    try:
        return get_data_quality()
    except Exception as error:
        handle_analytics_error(error)


@router.get("/transactions")
def property_transactions(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    try:
        return get_property_transactions(
            limit=limit,
            offset=offset,
        )
    except Exception as error:
        handle_analytics_error(error)
