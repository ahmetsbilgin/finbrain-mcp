from finbrain_mcp.tools import insider_transactions as mod


def test_insider_transactions_normalized_json(patch_resolvers):
    patch_resolvers(mod)
    req = mod.InsiderReq(ticker="AMZN", limit=2)
    out = mod.insider_transactions_by_ticker(req)
    assert out["format"] == "json"
    assert out["ticker"] == "AMZN"
    assert out["series_total"] == 2

    row0 = out["series"][0]
    # Keys present
    for k in [
        "date",
        "insider_name",
        "relationship",
        "transaction_type",
        "price",
        "shares",
        "usd_value",
        "total_shares",
        "sec_form4_date",
        "sec_form4_link",
        "cik",
        "value_flag",
    ]:
        assert k in row0

    # cik passes through as a zero-padded STRING on stamped rows and stays
    # null (never "" or 0) on rows without an entity resolution.
    by_name = {r["insider_name"]: r for r in out["series"]}
    assert by_name["Selipsky Adam"]["cik"] == "0001018724"
    assert by_name["Jassy Andrew R"]["cik"] is None

    # value_flag passes through: null on normal rows, the flag on rows whose
    # price field holds a filer-entered total.
    assert by_name["Selipsky Adam"]["value_flag"] is None
    assert by_name["Jassy Andrew R"]["value_flag"] == "price_implausible"

    # Date is ISO (v2 returns ISO dates directly)
    assert row0["date"] in ("2024-02-10", "2024-03-08")  # ascending order
    # Types
    assert isinstance(row0["shares"], int) or row0["shares"] is None
    assert isinstance(row0["price"], float) or row0["price"] is None


def test_insider_transactions_csv(patch_resolvers):
    patch_resolvers(mod)
    req = mod.InsiderReq(ticker="AMZN", format="csv", limit=1)
    out = mod.insider_transactions_by_ticker(req)
    assert out["format"] == "csv"
    header = out["data"].splitlines()[0]
    for col in [
        "date",
        "insider_name",
        "transaction_type",
        "usd_value",
        "sec_form4_link",
    ]:
        assert col in header
