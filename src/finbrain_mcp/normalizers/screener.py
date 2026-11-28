from __future__ import annotations
from typing import Any, List, Dict
from .shared import to_float, to_int


def _rows(data: Any) -> list:
    """Ensure data is a list."""
    if isinstance(data, list):
        return data
    return []


def normalize_screener_sentiment(items: Any) -> List[Dict]:
    """
    V2 screener sentiment rows.
    [{symbol, name, date, score}] -> [{ticker, name, date, score}]
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "score": to_float(it.get("score")),
            }
        )
    return out


def normalize_screener_analyst_ratings(items: Any) -> List[Dict]:
    """
    V2 screener analyst ratings rows.
    [{symbol, name, date, institution, action, rating, targetPrice}]
    -> [{ticker, name, date, institution, rating_type, signal, target_price}]
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "institution": it.get("institution"),
                "rating_type": it.get("action"),
                "signal": it.get("rating"),
                "target_price": it.get("targetPrice"),
            }
        )
    return out


def normalize_screener_insider_trading(items: Any) -> List[Dict]:
    """
    V2 screener insider trading rows.
    [{symbol, name, date, insider, relationship, transactionType, shares, totalValue,
      valueFlag}]
    -> [{ticker, name, date, insider_name, relationship, transaction_type, shares,
        total_value, value_flag}]

    ``value_flag`` is ``None`` on normal rows and ``"price_implausible"`` when the
    filer typed the total proceeds into the price field; leave such rows out of
    any dollar sum or average.
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "insider_name": it.get("insider"),
                "relationship": it.get("relationship"),
                "transaction_type": it.get("transactionType"),
                "shares": to_int(it.get("shares")),
                "total_value": to_float(it.get("totalValue")),
                "value_flag": it.get("valueFlag"),
            }
        )
    return out


def normalize_screener_congress(items: Any) -> List[Dict]:
    """
    V2 screener congress (house/senate) rows.
    [{symbol, name, date, politician, transactionType, amount, disclosureDate,
      owner, amountRaw, amountFlag}]
    -> [{ticker, name, date, politician, trade_type, amount, disclosure_date,
        owner, amount_as_filed, amount_flag}]

    ``amount_as_filed`` and ``amount_flag`` mean the same as on the per-ticker
    House and Senate tools: the filed string where ``amount`` was normalized
    to its STOCK Act bracket, and "review" or "ambiguous" where it could not
    be; both ``None`` on clean rows.

    ``disclosure_date`` is when the trade was publicly disclosed; ``date`` is
    when it was executed. ``owner`` is the beneficial owner of the traded
    account: "SELF", "SP" (spouse), "DC" (dependent child), "JT" (joint), an
    account code, or "UNKNOWN" for blank Senate filings. Both are nullable,
    though rare — historical rows were backfilled upstream.
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "politician": it.get("politician"),
                "trade_type": it.get("transactionType"),
                "amount": it.get("amount"),
                "disclosure_date": it.get("disclosureDate"),
                "owner": it.get("owner"),
                "amount_as_filed": it.get("amountRaw"),
                "amount_flag": it.get("amountFlag"),
            }
        )
    return out


def normalize_screener_news(items: Any) -> List[Dict]:
    """
    V2 screener news rows.
    [{symbol, name, date, headline, source, url}]
    -> [{ticker, name, date, headline, source, url}]
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "headline": it.get("headline"),
                "source": it.get("source"),
                "url": it.get("url"),
            }
        )
    return out


def normalize_screener_put_call(items: Any) -> List[Dict]:
    """
    V2 screener put/call ratio rows.
    [{symbol, name, date, ratio, callVolume, putVolume}]
    -> [{ticker, name, date, put_call_ratio, call_count, put_count}]
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "put_call_ratio": to_float(it.get("ratio")),
                "call_count": to_int(it.get("callVolume")),
                "put_count": to_int(it.get("putVolume")),
            }
        )
    return out


def normalize_screener_linkedin(items: Any) -> List[Dict]:
    """
    V2 screener LinkedIn data rows.
    [{symbol, name, date, employeeCount, followerCount, jobCount}]
    -> [{ticker, name, date, employee_count, followers_count, job_count}]
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "employee_count": to_int(it.get("employeeCount")),
                "followers_count": to_int(it.get("followerCount")),
                "job_count": to_int(it.get("jobCount")),
            }
        )
    return out


def normalize_screener_app_ratings(items: Any) -> List[Dict]:
    """
    V2 screener app ratings rows.
    [{symbol, name, date, iosRating, androidRating}]
    -> [{ticker, name, date, app_store_score, play_store_score}]
    """
    out: list[dict] = []
    for it in _rows(items):
        if not isinstance(it, dict):
            continue
        out.append(
            {
                "ticker": it.get("symbol"),
                "name": it.get("name"),
                "date": it.get("date"),
                "app_store_score": to_float(it.get("iosRating")),
                "play_store_score": to_float(it.get("androidRating")),
            }
        )
    return out
