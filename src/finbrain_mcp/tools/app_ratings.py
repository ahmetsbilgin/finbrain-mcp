from __future__ import annotations
from typing import Any, Optional, Literal
from pydantic import BaseModel, Field
from ..registry import mcp
from ..auth import resolve_api_key
from ..client_adapter import FBClient
from ..utils import latest_slice, rows_to_csv


class AppRatingsReq(BaseModel):
    ticker: str = Field(..., description="e.g., 'AMZN'")
    date_from: Optional[str] = Field(None, description="YYYY-MM-DD")
    date_to: Optional[str] = Field(None, description="YYYY-MM-DD")
    limit: int = Field(52, ge=1, le=2000)
    app_id: Optional[str] = Field(
        None,
        description=(
            "Return this one app's series instead of the blended view. Ids "
            "come from the `apps` summary in an unfiltered call. Use it when "
            "the question is about a specific app rather than the company."
        ),
    )
    format: Literal["json", "csv"] = "json"


def app_ratings_by_ticker(req: AppRatingsReq):
    """
    Normalized app ratings with paging over `series`.

    A company can publish many apps - Apple has 140 on iOS - so the default
    `series` is a blended view reporting only its biggest app on each
    platform. `apps` lists what else exists; pass `app_id` to get one app's
    own series instead. Answering a per-app question from the blended series
    would describe one app as though it covered the whole company.

    JSON:
      {
        format: "json",
        ticker, name,
        series: [{date, play_store_score, play_store_ratings_count, app_store_score,
                  app_store_ratings_count, play_store_install_count}, ...],
        series_count, series_total,
        apps: [{platform, app_id, app_name, observation_count, latest_score,
                latest_ratings_count}, ...],   # summary only, not observations
        app_count
      }
    With `app_id`:
      series is that app's observations: [{date, score, ratings_count,
      install_count}, ...]
    CSV: CSV text of the sliced series.
    """
    client = FBClient(resolve_api_key())
    obj = client.app_ratings_ticker(req.ticker, req.date_from, req.date_to) or {
        "ticker": req.ticker,
        "name": None,
        "cik": None,
        "series": [],
        "apps": [],
    }
    apps = obj.get("apps") or []

    match: dict[str, Any] | None = None
    if req.app_id is not None:
        match = next((a for a in apps if a.get("app_id") == req.app_id), None)
        if match is None:
            available = [a.get("app_id") for a in apps if a.get("app_id")]
            return {
                "format": "json",
                "ticker": obj.get("ticker"),
                "name": obj.get("name"),
                "cik": obj.get("cik"),
                "error": f"app_id {req.app_id!r} not found for {req.ticker}",
                "available_app_ids": available,
            }
        series = match.get("observations") or []
    else:
        series = obj.get("series", [])

    series_slice = latest_slice(series, req.limit)

    if req.format == "csv":
        return {"format": "csv", "data": rows_to_csv(series_slice)}

    payload = {
        "format": "json",
        "ticker": obj.get("ticker"),
        "name": obj.get("name"),
        # 10-digit zero-padded string, null when the issuer has no SEC
        # registration; joins this answer to the other FinBrain datasets.
        "cik": obj.get("cik"),
        "series": series_slice,
        "series_count": len(series_slice),
        "series_total": len(series),
    }

    if req.app_id is not None and match is not None:
        payload["app_id"] = req.app_id
        payload["app_name"] = match.get("app_name")
        payload["platform"] = match.get("platform")
        return payload

    # Summary only - a company with 140 apps would otherwise flood the context
    # with observations the caller has not asked for.
    payload["apps"] = [
        {
            "platform": a.get("platform"),
            "app_id": a.get("app_id"),
            "app_name": a.get("app_name"),
            "observation_count": len(a.get("observations") or []),
            "latest_score": (a.get("observations") or [{}])[-1].get("score"),
            "latest_ratings_count": (a.get("observations") or [{}])[-1].get(
                "ratings_count"
            ),
        }
        for a in apps
    ]
    payload["app_count"] = len(apps)
    return payload


# Register with MCP while keeping function callable for tests
mcp.tool()(app_ratings_by_ticker)
