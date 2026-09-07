from finbrain_mcp.tools import app_ratings as mod


def test_app_ratings_json_series(patch_resolvers):
    patch_resolvers(mod)
    req = mod.AppRatingsReq(ticker="AMZN", limit=1)
    out = mod.app_ratings_by_ticker(req)
    assert out["format"] == "json"
    assert out["ticker"] == "AMZN"
    assert out["series_count"] == 1
    assert out["series_total"] == 2

    row = out["series"][0]
    # snake_case keys exist
    for k in [
        "date",
        "play_store_score",
        "play_store_ratings_count",
        "app_store_score",
        "app_store_ratings_count",
        "play_store_install_count",
    ]:
        assert k in row

    # types look right
    assert isinstance(row["play_store_score"], float) or row["play_store_score"] is None
    assert (
        isinstance(row["play_store_ratings_count"], int)
        or row["play_store_ratings_count"] is None
    )


def test_app_ratings_csv(patch_resolvers):
    patch_resolvers(mod)
    req = mod.AppRatingsReq(ticker="AMZN", format="csv", limit=2)
    out = mod.app_ratings_by_ticker(req)
    assert out["format"] == "csv"
    header = out["data"].splitlines()[0]
    assert "play_store_score" in header
    assert "app_store_ratings_count" in header


# ── per-app view ────────────────────────────────────────────────────────
def test_app_ratings_lists_apps_as_summary_only(patch_resolvers):
    """A company with many apps must not flood the context with observations."""
    patch_resolvers(mod)
    out = mod.app_ratings_by_ticker(mod.AppRatingsReq(ticker="AMZN"))

    assert out["app_count"] == 3
    entry = out["apps"][0]
    assert set(entry) == {
        "platform",
        "app_id",
        "app_name",
        "observation_count",
        "latest_score",
        "latest_ratings_count",
    }
    # the summary carries counts, never the observations themselves
    assert "observations" not in entry


def test_app_ratings_app_id_returns_that_apps_own_series(patch_resolvers):
    patch_resolvers(mod)
    out = mod.app_ratings_by_ticker(
        mod.AppRatingsReq(ticker="AMZN", app_id="297606951")
    )

    assert out["app_id"] == "297606951"
    assert out["app_name"] == "Amazon Shopping"
    assert out["platform"] == "ios"
    assert out["series_total"] == 2
    # this app's own observations, not the blended per-date view
    assert set(out["series"][0]) == {
        "date",
        "score",
        "ratings_count",
        "install_count",
    }
    # and no apps summary when already drilled in
    assert "apps" not in out


def test_app_ratings_unknown_app_id_says_what_is_available(patch_resolvers):
    patch_resolvers(mod)
    out = mod.app_ratings_by_ticker(
        mod.AppRatingsReq(ticker="AMZN", app_id="does-not-exist")
    )

    assert "error" in out
    assert "297606951" in out["available_app_ids"]


def test_app_ratings_keeps_unidentified_app_in_the_summary(patch_resolvers):
    """An observation predating per-app keying is listed, not hidden."""
    patch_resolvers(mod)
    out = mod.app_ratings_by_ticker(mod.AppRatingsReq(ticker="AMZN"))

    legacy = [a for a in out["apps"] if a["app_id"] is None]
    assert len(legacy) == 1
    assert legacy[0]["platform"] == "android"


def test_app_ratings_blended_series_unchanged(patch_resolvers):
    """Default stays the blended view, so existing callers are unaffected."""
    patch_resolvers(mod)
    out = mod.app_ratings_by_ticker(mod.AppRatingsReq(ticker="AMZN", limit=1))

    assert out["series_count"] == 1
    assert "play_store_score" in out["series"][0]


def test_app_ratings_carries_the_company_cik(patch_resolvers):
    """The entity anchor travels with the answer, like the other datasets.

    A caller joining app ratings to insider or lobbying data joins on the
    company, not the symbol: symbols get renamed and recycled, CIKs do not.
    """
    patch_resolvers(mod)
    out = mod.app_ratings_by_ticker(mod.AppRatingsReq(ticker="AMZN", limit=1))
    assert out["cik"] == "0001018724"
    assert isinstance(out["cik"], str)          # leading zeros are data

    # also on the single-app answer and on the unknown-app error
    one = mod.app_ratings_by_ticker(mod.AppRatingsReq(ticker="AMZN", app_id="1108187390"))
    assert one["cik"] == "0001018724"
    missing = mod.app_ratings_by_ticker(mod.AppRatingsReq(ticker="AMZN", app_id="nope"))
    assert missing["cik"] == "0001018724"


def test_app_ratings_cik_is_null_for_an_issuer_without_one(patch_resolvers, monkeypatch):
    patch_resolvers(mod)
    from finbrain_mcp.normalizers.app_ratings import normalize_app_ratings_ticker
    out = normalize_app_ratings_ticker({"symbol": "SAP.DE", "name": "SAP SE", "data": [], "apps": []})
    assert out["cik"] is None
