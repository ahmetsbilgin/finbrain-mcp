from __future__ import annotations
from typing import Any, Dict, List
from .shared import to_float, to_int


def normalize_app_ratings_ticker(obj: Any) -> Dict:
    """
    V2 RAW (after SDK envelope unwrap):
    {
      "symbol": "AMZN",
      "name": "Amazon.com Inc",
      "data": [
        {
          "date": "2024-02-02",
          "ios": {"score": 4.07, "ratingsCount": 88533},
          "android": {"score": 3.75, "ratingsCount": 567996, "installCount": null}
        },
        ...
      ]
    }

    -> {
      "ticker": "AMZN",
      "name": "Amazon.com Inc",
      "cik": "0001018724",
      "series": [
        {
          "date": "2024-02-02",
          "play_store_score": 3.75,
          "play_store_ratings_count": 567996,
          "app_store_score": 4.07,
          "app_store_ratings_count": 88533,
          "play_store_install_count": None
        },
        ...
      ]
    }
    """
    obj = obj or {}
    arr = obj.get("data") or []
    series: List[Dict] = []
    for it in arr:
        if not isinstance(it, dict):
            continue
        ios = it.get("ios") or {}
        android = it.get("android") or {}
        series.append(
            {
                "date": it.get("date"),
                "play_store_score": to_float(android.get("score")),
                "play_store_ratings_count": to_int(android.get("ratingsCount")),
                "app_store_score": to_float(ios.get("score")),
                "app_store_ratings_count": to_int(ios.get("ratingsCount")),
                "play_store_install_count": to_int(android.get("installCount")),
            }
        )
    series.sort(key=lambda r: r["date"] or "")

    # Granular view: one entry per app per platform, most-rated first.
    #
    # `series` above is the blended per-date view, which necessarily reports
    # only the company's biggest app on each platform. A company can publish
    # many - Apple has 140 on iOS - so an answer drawn from `series` alone can
    # silently describe one app as though it covered the whole company.
    apps: List[Dict] = []
    for app in obj.get("apps") or []:
        if not isinstance(app, dict):
            continue
        observations = [
            {
                "date": o.get("date"),
                "score": to_float(o.get("score")),
                "ratings_count": to_int(o.get("ratingsCount")),
                "install_count": to_int(o.get("installCount")),
            }
            for o in (app.get("observations") or [])
            if isinstance(o, dict)
        ]
        observations.sort(key=lambda r: r["date"] or "")
        apps.append(
            {
                "platform": app.get("platform"),
                # None for observations predating per-app keying: the platform
                # is known, the app is not.
                "app_id": app.get("appId"),
                "app_name": app.get("appName"),
                "observations": observations,
            }
        )

    return {
        "ticker": obj.get("symbol"),
        "name": obj.get("name"),
        # SEC Central Index Key of the company, a 10-digit zero-padded STRING
        # (leading zeros are data), null for issuers without an SEC
        # registration such as non-US listings. Same field the insider,
        # lobbying, contracts and patents normalizers carry, so a caller can
        # join across datasets on the entity rather than on the symbol.
        "cik": obj.get("cik"),
        "series": series,
        "apps": apps,
    }
