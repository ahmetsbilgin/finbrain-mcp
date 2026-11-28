# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.2] - 2026-11-28

### Added

- **`value_flag` on insider rows**: `insider_transactions_by_ticker` and `screener_insider_trading` now emit the API's `valueFlag`. It is `null` on normal rows and `"price_implausible"` when the filer typed the total proceeds into the price field (about 300 rows in the whole archive); those rows' `price` and `usd_value` / `total_value` must not be summed. Until now the normalizers dropped the field, so an agent adding up insider dollars had no way to tell. Tool and normalizer docstrings now also state that the value is shares × price, and that only `Purchase` and `Sale` are open-market trades
- **Amount metadata on the congress screeners**: `screener_house_trades` and `screener_senate_trades` rows now carry `amount_as_filed` and `amount_flag`, the same fields `house_trades_by_ticker` and `senate_trades_by_ticker` have carried since 0.2.x. The API sends them on screener rows; the normalizer dropped them
- **Senate pause noted** in the `senate_trades_by_ticker` and `screener_senate_trades` descriptions: no Senate filings after 2026-10-22 while collection is paused

### Notes

- Purely additive; no `finbrain-python` floor bump, since the SDK passes both fields through unchanged

## [0.3.1] - 2026-09-07

### Added

- **`cik` on app ratings**: `app_ratings_by_ticker` now emits the company's SEC Central Index Key, matching the insider, lobbying, contracts and patents tools. A 10-digit zero-padded string, `null` for an issuer with no SEC registration such as a non-US listing, present on the summary answer, the single-`app_id` answer and the unknown-`app_id` error alike. It is what lets an agent join app ratings to the other datasets by company: a ticker gets renamed (BK became BNY) and recycled, a CIK does not

## [0.3.0] - 2026-09-04

### Added

- **Per-app app ratings**: `app_ratings_by_ticker` now emits `apps` and `app_count` alongside the blended `series`, passed through from the v2 API's new `apps[]`. `apps` is a **summary** — `platform`, `app_id`, `app_name`, `observation_count`, `latest_score`, `latest_ratings_count` — deliberately carrying no observations: a company with 140 apps would otherwise flood an agent's context with data nobody asked for. The workflow is discover then fetch
- **`app_id` parameter**: passing it returns that one app's own observations as `series` (`date`, `score`, `ratings_count`, `install_count`) with `app_id`, `app_name` and `platform` on the payload, instead of the blended view. An unknown `app_id` returns an `error` plus `available_app_ids`, since an empty series would read as "this app has no data"
- **Documentation**: README bullet covering `apps`, the summary-not-observations shape, the `app_id` workflow and the null-`app_id` case; tool and normalizer docstrings describe both response shapes

### Notes

- Purely additive: a call without `app_id` returns the same `series` as before, and an API deployment predating `apps[]` yields an empty `apps` with `app_count` 0
- No `finbrain-python` floor bump: the SDK passes the app-ratings response through unchanged, so `apps[]` arrives on the currently pinned version
- With `format="csv"`, the CSV is still the sliced `series`, so it follows whichever series was selected — the blended columns by default, and the per-app columns under `app_id`
- Observations predating per-app keying appear with `app_id` `null` and are listed rather than hidden — the platform is known, the app is not

## [0.2.7] - 2026-08-14

### Added

- **`cik` field on four datasets**: `insider_transactions_by_ticker`, `government_contracts_by_ticker`, `corporate_lobbying_by_ticker`, and `patent_filings_by_ticker` now emit `cik` on every `series` row (and in the CSV format's columns) — the SEC Central Index Key of the company as of that record, passed through from the v2 API as a 10-digit zero-padded **string** (`"0000320193"`; never cast to int — leading zeros are data). Rows without an entity resolution carry `null`. Tool and normalizer docstrings document the field so an agent can join FinBrain rows to SEC-keyed datasets without guessing
- **Documentation**: README bullet documenting `cik` on the four tools (string typing, null case, join use)

## [0.2.6] - 2026-07-28

### Added

- **Congressional account owner**: `house_trades_by_ticker` and `senate_trades_by_ticker` now emit `owner` on every `series` row — the beneficial owner of the traded account: `SELF`, `SP` (spouse), `DC` (dependent child), `JT` (joint), or an account code, mapped from the API's `owner`. Senate filings that leave the owner column blank report `UNKNOWN`; House filings that leave it blank report `SELF`, per the House PTR-form instructions. `screener_house_trades` and `screener_senate_trades` rows carry `owner` as well
- **Congressional amount normalization metadata**: the ticker-level `series` rows also emit `amount_as_filed` (from the API's `amountRaw`) and `amount_flag` (from `amountFlag`). The API now normalizes `amount` to the ten statutory STOCK Act brackets whenever the filed string is an unambiguous formatting variant of one, so `amount_raw` — which has always carried the API's `amount` string verbatim — serves the normalized bracket on those rows and `amount_as_filed` preserves the string as originally filed. When the filed amount could not be safely normalized, `amount_raw` keeps the filed string (or `Unknown` when the filing had no usable amount) and `amount_flag` is `review` or `ambiguous`; on all other rows both new fields are `null`
- Tool docstrings and the README describe the owner codes and the amount normalization, so an agent can answer "which trades went through a spouse account" without guessing at field meanings
- Test fixtures cover the populated, null, `UNKNOWN` and flagged cases; the CSV format tests assert the new columns reach the header; the integration guard that checked the raw SDK payload for `disclosureDate` now checks `owner`, `amountRaw` and `amountFlag` too

### Changed

- Bumped `finbrain-python` dependency from `>=0.2.6` to `>=0.2.8` — the SDK passes API responses through unchanged, so the fields arrive on older versions too, but raising the floor keeps the pairing unambiguous and guarantees users get the SDK release that documents and tests them
- **CSV output gains trailing `owner`, `amount_as_filed` and `amount_flag` columns** on `house_trades_by_ticker` and `senate_trades_by_ticker`, and a trailing `owner` column on `screener_house_trades` and `screener_senate_trades`, when `format="csv"`. Anything that parses those CSVs positionally, or asserts a fixed column count, needs updating. Missing values render as empty fields in CSV (they are `null` only in the JSON form)

### Notes

- The API's new `amountRaw` field could not map to `amount_raw` — that name has carried the served `amount` string since the tool was introduced — hence `amount_as_filed`. No existing `series` keys were renamed or removed; the JSON shape is additive
- `owner` and `disclosure_date` are nullable, but nulls are rare in practice: the upstream pipeline backfilled both fields onto historical rows in place. Treat any row a reconcile could not fill as optional

## [0.2.5] - 2026-07-24

### Added

- **Congressional disclosure date**: `house_trades_by_ticker` and `senate_trades_by_ticker` now emit `disclosure_date` on every `series` row — the date the trade was publicly disclosed in the member's periodic transaction report, mapped from the API's `disclosureDate`. `date` remains the transaction date; the gap between the two is the reporting lag
- `screener_house_trades` and `screener_senate_trades` rows now carry `disclosure_date` as well
- Tool docstrings and the README describe both dates, so an agent can answer reporting-lag questions without guessing at the field meaning
- Test fixtures cover both the populated and the null case; the CSV format tests assert the new column is present in the header

### Changed

- Bumped `finbrain-python` dependency from `>=0.2.5` to `>=0.2.6` — the SDK passes API responses through unchanged, so `disclosureDate` technically arrives on 0.2.5 too, but raising the floor keeps the pairing unambiguous and guarantees users get the SDK release that documents and tests the field
- **Tooling**: pinned the ruff rule set to `E4`/`E7`/`E9`/`F` in `[tool.ruff.lint]`. `ruff check .` ran with no ruff configuration, so ruff 0.16.0's widened defaults would have failed CI with 205 findings in unchanged code
- **Tooling**: added a minimal `[tool.mypy]` block (the repo had none, and CI runs a bare `mypy .`) that stops mypy following numpy's stubs. numpy ships PEP 695 `type` statements that mypy cannot parse unless it is running under Python 3.12+, which would have aborted the 3.10 and 3.11 matrix jobs
- **CSV output gains a trailing `disclosure_date` column** on `house_trades_by_ticker`, `senate_trades_by_ticker`, `screener_house_trades` and `screener_senate_trades` when `format="csv"`. Anything that parses those CSVs positionally, or asserts a fixed column count, needs updating. A missing disclosure date renders as an empty field in CSV (it is `null` only in the JSON form)

### Notes

- `disclosure_date` is `null` for rows collected before the upstream pipeline captured the field, so consumers should treat it as optional
- No existing `series` keys were renamed or removed — the JSON shape is additive
- `date_from` / `date_to` bound the transaction date, not the disclosure date

## [0.2.4] - 2026-06-18

### Added

- `patent_filings_by_ticker` tool — USPTO granted patents mapped to a single ticker by corporate assignee (patent ID, grant date, title, type, claims, citations, CPC classification, inventors, filing-to-grant time)
- `screener_patent_filings` tool — cross-ticker patent filings screening with summary stats (total patents, total tickers, top CPC sections)
- Integration tests for patent filings (ticker, screener, and tool-level round-trip)

### Fixed

- Screener `summary` block is now populated for `screener_government_contracts` (regression since 0.2.3) and `screener_reddit_mentions` (since 0.2.2) — both previously returned all-`null` summary fields because the SDK unwraps screener responses down to the rows and discards the summary. The adapter now fetches the full envelope so the backend-computed summary is preserved.

### Changed

- Bumped `finbrain-python` dependency from `>=0.2.3` to `>=0.2.5` (required for patent filings endpoints)
- `FBClient` now caches the underlying `finbrain-python` client per API key, so repeated tool calls reuse a single HTTP session/connection pool instead of opening a new one each call
- Strengthened screener integration tests to assert summary *values* (not just key presence), which is what previously masked the empty-summary bug
- Internal cleanup: removed the unused `_make_client` helper from the server entrypoint, documented `latest_slice`'s chronological-ordering assumption, and corrected README inaccuracies (a non-existent `settings.py` in the project tree and the API-key configuration note)

## [0.2.3] - 2026-03-30

### Added

- `government_contracts_by_ticker` tool — U.S. government contract awards (award amount, awarding agency, NAICS classification, dates) for a single ticker
- `screener_government_contracts` tool — cross-ticker government contract screening with summary stats (total contracts, total value)
- Integration tests for government contracts (ticker, screener, and tool-level round-trip)

### Changed

- Bumped `finbrain-python` dependency from `>=0.2.3` to `>=0.2.4` (required for government contracts endpoints)

## [0.2.2] - 2026-03-17

### Added

- `reddit_mentions_by_ticker` tool — Reddit mention counts across subreddits for a single ticker (date, subreddit, mentions)
- `screener_reddit_mentions` tool — cross-ticker Reddit mention screening with per-subreddit breakdown and summary stats

### Changed

- Bumped `finbrain-python` dependency from `>=0.2.1` to `>=0.2.3` (required for Reddit mentions endpoints)

## [0.2.1] - 2026-03-12

### Added

- `corporate_lobbying_by_ticker` tool — corporate lobbying filings (registrant, income, expenses, issue codes, government entities) for a single ticker

### Changed

- Bumped `finbrain-python` dependency from `>=0.2.0` to `>=0.2.1` (required for corporate lobbying endpoint)

## [0.2.0] - 2026-03-10

### Added

- `news_by_ticker` tool — recent news articles with per-article sentiment for a single ticker
- `available_regions` tool — list markets grouped by region
- `recent_news` tool — latest news articles across all tracked stocks
- `recent_analyst_ratings` tool — latest analyst ratings across all tracked stocks
- 9 screener tools for cross-ticker screening:
  - `screener_sentiment`, `screener_analyst_ratings`, `screener_news`
  - `screener_insider_trading`, `screener_house_trades`, `screener_senate_trades`
  - `screener_put_call_ratio`, `screener_linkedin`, `screener_app_ratings`

### Changed

- **BREAKING:** Migrated from FinBrain API v1 to v2
  - The `market` parameter has been removed from all per-symbol tool inputs (`news_sentiment_by_ticker`, `app_ratings_by_ticker`, `analyst_ratings_by_ticker`, `house_trades_by_ticker`, `senate_trades_by_ticker`, `insider_transactions_by_ticker`, `linkedin_metrics_by_ticker`, `options_put_call`)
  - `predictions_by_market` now uses the v2 screener endpoint and accepts optional `market`, `region`, and `prediction_type` parameters instead of a required `market`
  - `insider_transactions_by_ticker` now supports `date_from` and `date_to` parameters
- Upgraded `fastmcp` dependency from v2 to v3
- Upgraded `finbrain-python` dependency from v0.1.x to v0.2.0
- Rewrote all normalizers for v2 response shapes (field renames, restructured data keys, nested objects)
- Updated fake SDK fixtures and all tests for v2 compatibility

## [0.1.6] - 2026-01-07

### Added

- Senate trades API endpoint (`senate_trades_by_ticker`) for US Senator stock transactions
- Python 3.14 to CI test matrix
- Documentation link to official FinBrain MCP page

### Changed

- Updated "US Congress Trades" feature to include both House and Senate disclosures
- README improvements with new Features section and examples

## [0.1.5] - 2025-10-02

### Added

- Docker support with multi-stage Dockerfile for containerized deployment
- Docker usage guide (DOCKER.md)
- CHANGELOG.md to track version history

### Changed

- Documentation improvements and linting

## [0.1.4] - 2025-09-19

### Changed

- Updated VS Code example JSON files
- Improved README with better instructions and examples

## [0.1.3] - 2025-09-19

### Changed

- Updated README with comprehensive instructions and examples
- Replaced pipx with pip in example JSON configurations

## [0.1.2] - 2025-09-19

### Changed

- Updated pyproject.toml configuration
- README documentation improvements

## [0.1.1] - 2025-09-19

### Added

- Dynamic version detection using setuptools-scm with git tags

### Fixed

- Removed unused imports

## [0.1.0] - 2025-09-18

### Added

- Initial release of FinBrain MCP server
- MCP tools for FinBrain datasets:
  - Health check
  - Available markets and tickers
  - Predictions (by market and ticker)
  - News sentiment analysis
  - App ratings
  - Analyst ratings
  - House trades
  - Insider transactions
  - LinkedIn metrics
  - Options put/call ratios
- Support for JSON and CSV output formats
- Data normalization for consistent API responses
- Integration with finbrain-python SDK
- FastMCP-based server implementation
- Comprehensive test suite
- CI/CD with GitHub Actions
- Python 3.10+ support (tested on 3.10, 3.11, 3.12, 3.13)
- Type checking with mypy
- Linting with ruff
- Example configurations for Claude Desktop and VS Code

[0.3.2]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.7...v0.3.0
[0.2.6]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.5...v0.2.6
[0.2.5]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.4...v0.2.5
[0.2.4]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.3...v0.2.4
[0.2.3]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.6...v0.2.0
[0.1.6]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/ahmetsbilgin/finbrain-mcp/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/ahmetsbilgin/finbrain-mcp/releases/tag/v0.1.0
