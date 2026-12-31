# Changelog

All notable changes to **perplexity-web-mcp-cli** are documented in this file.

---

## [0.18.0] - 2026-12-31

### Changed

- Updated the search picker to match [Perplexity's public catalog](https://www.perplexity.ai/rest/models/config?config_schema=v1) on December 31, 2026. GPT-6.2 Sol, Gemini 4 Neon, and Gemini Helium require Pro or higher. GPT-6.3 Astra requires Max. All four support optional thinking.
- The default Model Council now uses GPT-6.2 Sol, Claude Sonnet 5.5, and Gemini 4 Neon. The `gemini_pro` shortcut selects Gemini 4 Neon with thinking enabled.
- Update saved defaults and scripts that use `gpt61_sol`, `gpt6_astra`, `gemini4_hydrogen`, or `gemini4_carbon`. The corresponding new keys are `gpt62_sol`, `gpt63_astra`, `gemini4_neon`, and `gemini_helium`. The model-specific MCP tools use the same keys with a `pplx_` prefix.
- `pwm models` can now fetch the public catalog without a login. MCP accepts live search identifiers, and thinking mode works with Gemini's raw identifiers.

---

## [0.17.1] - 2026-11-19

### Fixed

- **Anthropic streaming retry, semaphore, and disconnect handling** — `stream_response()` in the local API server (`POST /v1/messages`) now retries only before any text delta has been sent to the client, closes each attempt's stream and client before releasing the single-request semaphore from a single owner, and cancels the background producer when the client disconnects so the slot is freed immediately without extra retries. ([#62](https://github.com/jacob-bd/perplexity-web-mcp/issues/62))
- **`auto` model selection on Perplexity** — `Models.AUTO` now sends Perplexity's current default search identifier (`turbo`) instead of the retired `auto` identifier, which Perplexity began rejecting with `"There was an issue with the model selection."`.

### Changed

- **Live release gate** — `python scripts/release_check.py` (also `just release-check`) runs Ruff, the offline suite, and live `sonar` and `auto` queries that must return a known marker. Releases must pass it on the exact commit being tagged. See `RELEASING.md`.

### Credits

- Thanks to [@Tsukieomie](https://github.com/Tsukieomie) for reporting all three streaming bugs with a self-contained reproduction script and timing measurements in [#62](https://github.com/jacob-bd/perplexity-web-mcp/issues/62).

---

## [0.17.0] - 2026-11-13

### Added

- **November 2026 model roster** — adds GPT-6.1 Sol, GPT-6 Astra, Gemini 4 Carbon, Gemini 4 Hydrogen, Claude Sonnet 5.5, Claude Fable 5.2, and Nemotron 3.5 Super VL. Claude Sonnet tracks 5.5, and `claude_opus` / `claude_opus55` both resolve to Claude Opus 5.5. GPT-6 Astra, Gemini 4 Carbon, Claude Opus 5.5, and Claude Fable 5.2 are marked Max-only.
- **New MCP model tools** — `pplx_gpt61_sol`, `pplx_gpt6_astra`, `pplx_gemini4_carbon`, `pplx_gemini4_hydrogen`, `pplx_claude_fable52`, `pplx_grok47`, `pplx_glm53`, `pplx_kimi_k3`, and `pplx_nemotron`, each with a thinking variant where the picker offers one. `pplx_nemotron_thinking` is now `pplx_nemotron` because the model has no thinking variant.
- **Browser profile leak guard** — a pre-commit hook and test fail when Chrome or Chromium profile directories, cookies, saved logins, or local session state would be committed.

### Changed

- **Model Council default** — now GPT-6.1 Sol, Claude Sonnet 5.5, and Gemini 4 Hydrogen, so the default stays Pro-compatible.
- **API compatibility aliases** — older Claude names route to the current Sonnet and Opus models; Gemini, GPT, GLM, Kimi, Grok, and Nemotron aliases follow the November picker.

### Removed

- **Stale model keys** — `gpt56_terra`, `gpt56_sol`, `gpt6_sol`, `grok45`, `gemini38`, `glm52`, and `kimi_k26` are no longer built-in keys. Raw identifiers from the live catalog still work with `-m` and `pplx_query`.

---

## [0.16.1] - 2026-10-04

### Fixed

- **Citation footer matches answer `[n]` markers on multi-step Pro searches** — on multi-step searches, the Perplexity stream emits multiple `web_results` blocks in retrieval order while the final answer's `[n]` citation markers are indexed against the merged, model-facing source list. Accumulation alone produced mismatched footer links (0/7 correct). The client now reads the authoritative source list embedded in the thread's stored `FINAL` step after a multi-step stream ends and aligns the citation results; single-search queries skip the lookup with zero latency overhead, and accumulated stream order is preserved as a fallback if the thread is temporarily unreadable. ([#48](https://github.com/jacob-bd/perplexity-web-mcp/issues/48))
- **Test suite trace log isolation** — `test_reset_and_log_trace` now redirects `LOGS_DIR` and `TRACE_LOG_FILE` to `tmp_path`, preventing offline test runs from modifying or truncating the user's real `~/.config/perplexity-web-mcp/logs/api-trace.log`.

### Credits

- Thanks to [@almerickso](https://github.com/almerickso) for the detailed multi-step reproduction, verification on 0.14.14, and attaching full API traces in [#48](https://github.com/jacob-bd/perplexity-web-mcp/issues/48).

---

## [0.16.0] - 2026-09-29

### Added

- **File attachments on the MCP query tools** — `pplx_query` and `pplx_smart_query` now accept a `files` list of local PDF/image paths, matching the CLI's `--file` option and the existing `ask`/`smart_ask` plumbing. Validation and upload errors come back as readable text. On Free-tier accounts, attaching a file can make the query count as a Pro Search. ([#56](https://github.com/jacob-bd/perplexity-web-mcp/issues/56))
- **In-session chat toggles** — `pwm chat` gains `/source [NAME]` and `/thinking [on|off]` (both stay set for the rest of the session) and `/attach PATH` (attaches a file to your next message only, like the website). Attachments work in both `auto` and specific-model modes. ([#60](https://github.com/jacob-bd/perplexity-web-mcp/issues/60))

### Changed

- **Saved `source` default honored by `pplx_smart_query` and `pplx_ask`** — when `source_focus` is omitted, both tools now fall back to your saved default (`pwm config`), then to web, matching `pplx_query`. Model routing is unchanged and `pplx_ask` keeps its fixed model. ([#58](https://github.com/jacob-bd/perplexity-web-mcp/issues/58))
- **Strict model resolution with a lazy live-catalog fetch** — an unknown model name now triggers a single live-catalog refresh (memoized per process, with a short offline backoff) and, if the name is still unknown, returns an error with close-match suggestions instead of silently falling back to a default model. This covers `pplx_query` and `pplx_council` (the error names the failing member or chairman). Offline or fetch failures degrade gracefully, so a valid-but-uncached name is never wrongly rejected. ([#61](https://github.com/jacob-bd/perplexity-web-mcp/issues/61))

### Fixed

- **`--intent` no longer silently ignored with an explicit model** — `pwm ask -m <model> --intent ...` used to drop `--intent` with no warning. It now prints a note (to stderr, so `--json` output stays clean) telling you to pass `-m auto` to route by intent, and the `--intent` help text documents that it applies only with `-m auto`. ([#55](https://github.com/jacob-bd/perplexity-web-mcp/issues/55))
- **Stale `pplx_council` model roster** — the council tool description (which agents inject into their planning verbatim) listed only 10 models with an incomplete Max-only and thinking-toggle list. It now lists the full council roster, Max-only set, and thinking-capable models, and a new drift test derives the expected models from the metadata constants so the description can no longer fall out of sync. ([#57](https://github.com/jacob-bd/perplexity-web-mcp/issues/57))
- **Claude Code setup/doctor false negative** — `pwm setup` and `pwm doctor` reported the Claude Code MCP server as not configured whenever `claude mcp list` was slow enough to hit its 5-second timeout. The check now reads `~/.claude.json` first (the `mcpServers` block that `claude mcp add -s user` writes) and falls back to `claude mcp list`. ([#59](https://github.com/jacob-bd/perplexity-web-mcp/issues/59))

### Credits

- Thanks to [@yarco](https://github.com/yarco) for reporting or requesting everything in this release: [#55](https://github.com/jacob-bd/perplexity-web-mcp/issues/55), [#56](https://github.com/jacob-bd/perplexity-web-mcp/issues/56), [#57](https://github.com/jacob-bd/perplexity-web-mcp/issues/57), [#58](https://github.com/jacob-bd/perplexity-web-mcp/issues/58), [#59](https://github.com/jacob-bd/perplexity-web-mcp/issues/59), [#60](https://github.com/jacob-bd/perplexity-web-mcp/issues/60), [#61](https://github.com/jacob-bd/perplexity-web-mcp/issues/61).

---

## [0.15.0] - 2026-09-29

### Added

- **Interactive terminal chat** — `pwm chat` keeps one Perplexity thread across turns with in-session `/new` (new thread), `/model [NAME]` (show or switch models, including `auto` for quota-aware routing), and `/exit`. It defaults to Sonar 2 and accepts the same `-m`/`-t`/`-s` options as `pwm ask`. ([#54](https://github.com/jacob-bd/perplexity-web-mcp/issues/54))
- **Saved defaults** — `pwm config set|show|clear` stores a default model, thinking mode, and source. `pwm ask`, `pwm chat`, and MCP `pplx_query` apply those defaults when the matching option is omitted; explicit flags (including `--no-thinking`) always win. ([#51](https://github.com/jacob-bd/perplexity-web-mcp/issues/51))
- **Prompts from stdin or file** — `pwm ask -` reads the query from stdin and `--prompt-file PATH` from a UTF-8 file; empty or unreadable input fails before any quota is spent. ([#52](https://github.com/jacob-bd/perplexity-web-mcp/issues/52))
- **File attachments for `pwm ask`** — Repeatable `--file` attaches PDFs and images through the existing validation and upload path. On Free accounts an attachment may count as a Pro Search. ([#53](https://github.com/jacob-bd/perplexity-web-mcp/issues/53))

### Fixed

- **Multi-turn via `pplx_smart_query`** — The recommended default tool now forwards `conversation_id` and includes the `[Conversation ID: ...]` footer in its response, so follow-up queries continue the same thread. ([#50](https://github.com/jacob-bd/perplexity-web-mcp/issues/50))
- **`auto` model in `pwm chat`** — Chat now routes `auto` through the same quota-aware logic as `pwm ask`, instead of failing with a model-selection error when Pro quota is unavailable.

### Changed

- **Chat default model** — `pwm chat` defaults to `sonar`; use `-m auto` for quota-aware routing or `-m MODEL` for a specific model.
- **Docs and Agent Skill** — README, `pwm --ai`, and the bundled Agent Skill document chat, saved defaults, prompt input, attachments, and the new-generation model aliases.
- **Community contributions:** Thanks to [@yarco](https://github.com/yarco) for the five reports behind this release: [#50](https://github.com/jacob-bd/perplexity-web-mcp/issues/50), [#51](https://github.com/jacob-bd/perplexity-web-mcp/issues/51), [#52](https://github.com/jacob-bd/perplexity-web-mcp/issues/52), [#53](https://github.com/jacob-bd/perplexity-web-mcp/issues/53), [#54](https://github.com/jacob-bd/perplexity-web-mcp/issues/54).

---

## [0.14.14] - 2026-09-28

### Added

- **Live model catalog** — `pwm models` prints the server-driven model list (the search section of the website picker) with identifiers, tier labels, and "New" flags. The catalog is fetched from `/rest/models/config`, cached for 24 hours, and falls back to the built-in table when offline; any identifier it lists works with `pwm ask -m`, councils, and `pplx_query`. ([#49](https://github.com/jacob-bd/perplexity-web-mcp/issues/49))
- **Current-generation models** — Adds `gpt6_sol`, `gemini38`, `claude_opus55`, `grok47`, `kimi_k3`, and `glm53` aliases (with thinking variants where offered) across the CLI, MCP server, and API-compatible server. Existing aliases are unchanged.

### Fixed

- **Citation lists for multi-step answers** — Streamed `web_results` blocks are accumulated in order and deduplicated by URL instead of keeping only the last block, so appended citation lists match the answer's `[n]` markers. ([#48](https://github.com/jacob-bd/perplexity-web-mcp/issues/48))
- **Session expiry reporting** — `pwm usage` now distinguishes a rejected session from a network failure and reports `SESSION EXPIRED` with a re-login hint instead of rendering anonymous zero quotas; re-authentication hints now reference `pwm login`.
- **Trace completeness** — `PWM_TRACE` payload logging no longer truncates raw SSE lines at 400 characters.

### Changed

- **New models via `pplx_query`** — The new generation is reachable through `pplx_query(model=...)` (and `pwm ask -m`); no additional model-specific MCP tools were added.

---

## [0.14.13] - 2026-09-01

### Fixed

- **API session security:** Requires the configured API key before accepting `/v1/responses` WebSocket connections, so unauthenticated clients cannot reach the request handler.
- **Rate-limit session security:** Keeps session cookies host-only and HTTPS-only across rate-limit requests, preventing session tokens from following redirects to another host.
- **Connector policy enforcement:** Applies local connector controls while building direct conversation payloads, so Python API callers receive the same protection as CLI and MCP callers.

### Changed

- **Community contribution:** Thanks to [@beausea](https://github.com/beausea) for contributing PR [#46](https://github.com/jacob-bd/perplexity-web-mcp/pull/46), which found and fixed the API and session boundary issues.

## [0.14.12] - 2026-08-26

### Fixed

- **Connector preflight** — Fails before dispatch when a connector source cannot be verified from account limits or is exhausted, preventing unavailable connector requests from silently falling back to web search. ([#45](https://github.com/jacob-bd/perplexity-web-mcp/issues/45))

## [0.14.11] - 2026-08-22

### Fixed

- **Windows daemon liveness** — Uses a non-destructive process-handle probe, preserves managed PID files when inspection is indeterminate, and avoids duplicate daemon ownership. ([#39](https://github.com/jacob-bd/perplexity-web-mcp/pull/39))
- **Codex Streamable HTTP setup** — Registers the daemon at `/mcp`, rejects conflicting or malformed configuration, and reports setup failures with a non-zero exit status. ([#40](https://github.com/jacob-bd/perplexity-web-mcp/pull/40))
- **Atomic skill updates and read-only uninstall** — Applies target metadata before promotion and removes Windows read-only installations through the safe tree-removal path. ([#41](https://github.com/jacob-bd/perplexity-web-mcp/pull/41), [#42](https://github.com/jacob-bd/perplexity-web-mcp/pull/42))

### Changed

- **Community contributions** — Thanks to [Ronald Hickman (@Derivedbetter)](https://github.com/Derivedbetter) for contributing PRs [#39](https://github.com/jacob-bd/perplexity-web-mcp/pull/39), [#40](https://github.com/jacob-bd/perplexity-web-mcp/pull/40), [#41](https://github.com/jacob-bd/perplexity-web-mcp/pull/41), and [#42](https://github.com/jacob-bd/perplexity-web-mcp/pull/42).

---

## [0.14.10] - 2026-08-19

### Added

- **Shared MCP daemon** — Added `pwm serve-mcp` with SSE, Streamable HTTP, and stdio transport selection, daemon status/stop controls, multi-client sharing, and atomic process locking. ([#22](https://github.com/jacob-bd/perplexity-web-mcp/pull/22) — thanks to [Ronald Hickman (@Derivedbetter)](https://github.com/Derivedbetter))
- **Codex SSE setup** — Added `pwm setup add codex --sse` to connect Codex to the local MCP daemon without duplicating existing Codex configuration. ([#22](https://github.com/jacob-bd/perplexity-web-mcp/pull/22))

### Fixed

- **REST API reliability** — Added bounded timeouts and consistent CA-bundle handling to REST-backed authentication, diagnostics, and rate-limit requests. ([#24](https://github.com/jacob-bd/perplexity-web-mcp/pull/24) — thanks to [Ronald Hickman (@Derivedbetter)](https://github.com/Derivedbetter); related [#23](https://github.com/jacob-bd/perplexity-web-mcp/pull/23) work was also contributed by Ronald)
- **TLS diagnostics** — Detects certificate verification failures and reports an actionable TLS error instead of allowing an opaque transport exception to escape. ([#23](https://github.com/jacob-bd/perplexity-web-mcp/pull/23), included in [#24](https://github.com/jacob-bd/perplexity-web-mcp/pull/24))
- **Windows certificate handling** — Filters exported Windows certificate-store entries to certificates trusted for server authentication. ([#24](https://github.com/jacob-bd/perplexity-web-mcp/pull/24))
- **Test isolation** — Keeps unit tests offline while allowing explicitly marked integration tests to run against live services. ([#23](https://github.com/jacob-bd/perplexity-web-mcp/pull/23), included in [#24](https://github.com/jacob-bd/perplexity-web-mcp/pull/24))

## [0.14.9] - 2026-08-14

### Fixed

- **Blocks-only SSE answer assembly** — Reconstructs complete answers from incremental `ask_text` chunks when Perplexity omits the `text` and `answer` fields, preventing blank or truncated responses. ([#21](https://github.com/jacob-bd/perplexity-web-mcp/issues/21))

## [0.14.8] - 2026-08-05

### Fixed

- **Schematized streaming responses** — Added support for Perplexity's blocks-only SSE response format, including `ask_text` and `web_results` blocks, preventing `Missing 'text' field` errors. ([#19](https://github.com/jacob-bd/perplexity-web-mcp/issues/19))

## [0.14.7] - 2026-07-28

### Added

- **`FREE_TIER_RATE_LIMITED` Error Detection** — Added explicit error handling in core client when Perplexity's web backend returns `FREE_TIER_RATE_LIMITED` SSE frames, providing a clear user message instead of a generic blank response.
- **`Models.AUTO` Model Definition** — Added `Models.AUTO` (`identifier="auto"`, `mode="concise"`) to support standard free search routing.

### Deprecated

- **`pwm hack claude` Command Deprecation** — Deprecated `pwm hack claude` CLI command due to web scraper rate limit constraints and proprietary prompt overhead. Added an interactive pre-launch deprecation prompt.

---

## [0.14.6] - 2026-07-26

### Added

- **Diagnostic Trace Mode (`--trace`)** — Added full 4-stage request/response diagnostic tracing for `pwm api --trace` and `pwm hack claude --trace`. Logs un-truncated payloads (system prompts, prompt context transformations, raw Perplexity SSE lines, and client response deltas) to `~/.config/perplexity-web-mcp/logs/api-trace.log` with automatic credential redaction to help pinpoint API integration failures. ([#17](https://github.com/jacob-bd/perplexity-web-mcp/issues/17))

### Changed

- **Version bump** — Aligned package, desktop extension metadata, bundled skill, project skill, and lockfile at `0.14.6`.

---

## [0.14.5] - 2026-07-25

### Fixed

- **API server retries** — The Anthropic-compatible `/v1/messages` endpoint now retries transient Perplexity backend error frames (e.g. `Error in processing query.`) instead of failing the request immediately; the non-streaming path previously had no retry at all. ([#17](https://github.com/jacob-bd/perplexity-web-mcp/issues/17))

### Changed

- **Version bump** — Aligned package, desktop extension metadata, bundled skill, project skill, and lockfile at `0.14.5`.

---

## [0.14.4] - 2026-07-23

### Fixed

- **SSE error message extraction** — Preserves raw Perplexity error strings (e.g. `data: {"text": "Error in processing query."}`) in `ResponseParsingError` instead of masking backend rejections behind generic JSON decoding failures. ([#17](https://github.com/jacob-bd/perplexity-web-mcp/issues/17))
- **API stream error formatting** — Strips internal error prefixes in the Anthropic/OpenAI API compatibility server so clients receive clean, actionable error messages.

### Changed

- **Version bump** — Aligned package, desktop extension metadata, bundled skill, project skill, and lockfile at `0.14.4`.

---

## [0.14.3] - 2026-07-21

### Added

- **Continuous integration** — Added GitHub Actions checks for Ruff linting, formatting, and the unit suite across Python 3.10–3.13.
- **TOTP authentication** — Added explicit TOTP challenge support to interactive, non-interactive, and MCP authentication flows.
- **Authentication regression coverage** — Added tests for callback redirects, TOTP challenges, Perplexity application headers, MCP challenge persistence, and chunked session cookies.

### Changed

- **Perplexity application headers** — Added the current `x-app-apiclient` and `x-app-apiversion` headers to query and account-limit sessions to avoid Cloudflare 403 responses.
- **Thread library opt-in** — Added `PWM_SAVE_TO_LIBRARY` for saving shared CLI and MCP queries to the Perplexity thread library; queries remain incognito by default.
- **Community contribution** — Thanks to [@Vitamin4107](https://github.com/Vitamin4107) for contributing both improvements in [#15](https://github.com/jacob-bd/perplexity-web-mcp/pull/15).
- **Shared authentication protocol** — Consolidated duplicated CLI and MCP callback handling into one authentication module.
- **Documentation and skills** — Updated authentication, configuration, MCP tool, quick-start, bundled skill, and desktop-extension documentation, and aligned all version metadata at `0.14.3`.

### Fixed

- **Session token extraction** — Reassembles session tokens split across multiple cookies instead of reporting that no token was found.
- **Python 3.10 setup support** — Added the `tomli` fallback required by the package's declared Python 3.10 support.
- **Environment-independent setup tests** — Removed a host-dependent Codex configuration assertion that failed on clean CI runners.

---

## [0.14.2] - 2026-07-14

### Changed

- **Perplexity model roster** — Replaced GPT-5.4 and GPT-5.5 with GPT-5.6 Terra, GPT-5.6 Sol, and Grok 4.5 across the CLI, MCP tools, API-compatible server, Model Council, bundled skill, and documentation. Claude Sonnet's display name now matches Perplexity's `Claude Sonnet 5` label.
- **Version bump** — Bumped package, bundled skill, project skill, desktop extension metadata, and lockfile to `0.14.2`.

---

## [0.14.1] - 2026-07-07

### Fixed

- **API context preservation** — OpenAI-compatible Chat requests now preserve `system` and `developer` messages instead of dropping them, so workspace/bootstrap context reaches Perplexity.
- **Anthropic API system prompts** — Anthropic-compatible Messages requests now preserve bounded raw system/workspace context instead of aggressively distilling it and losing later instructions.
- **Large context search initialization** — API requests now use the latest user message as the short Perplexity search-init query while sending the full bounded context in the ask payload, avoiding URL-length issues without stripping prompt context.
- **Regression coverage** — Added API context preservation tests for OpenAI and Anthropic compatibility paths, including `init_query` behavior.

### Changed

- **Version Bump** — Bumped package, bundled skill, project skill, desktop extension metadata, and lockfile to `0.14.1`.

---

## [0.14.0] - 2026-07-02

### Added

- **Account Connector Source Routing** — Added support for routing CLI, MCP, smart-query, research, and Model Council requests through Perplexity account connector source IDs such as `pitchbook_mcp_cashmere` and `cbinsights_mcp_cashmere`.
  - **CLI Discovery**: Added `pwm connectors list` to show connector source IDs and remaining monthly source quota from the authenticated account.
  - **MCP Discovery**: Added `pplx_connectors()` so AI agents can discover connector IDs before passing them as `source_focus`.
  - **Connector Docs**: Added `docs/connectors.md` and updated README, `pwm --ai`, bundled skill docs, and MCP references with connector usage rules.
  - **Safety**: Unknown source values now fail loudly instead of silently falling back to normal web search.

### Changed

- **Perplexity Model Roster** — Aligned search model definitions and docs with the current Perplexity model set, including Claude Sonnet 5.0, GLM 5.2, and current premium model metadata.
- **Source Focus Internals** — Source focus handling now resolves built-in aliases and raw source IDs through one shared path, so CLI, MCP, smart routing, and council behavior stay consistent.
- **Version Bump** — Bumped package, bundled skill, project skill, and desktop extension metadata to `0.14.0`.

### Fixed

- **`pplx_council` error handling** — `SourceResolutionError` from an invalid `source_focus` now returns a formatted error string instead of propagating as a raw exception through FastMCP.
- **`pplx_deep_research_start` source validation** — Source focus is now validated before the background thread is spawned. An invalid source returns an error immediately instead of reporting `status: "completed"` with an error message in the body on poll.
- **Connector listing excludes builtin sources** — `pplx_connectors()` and `pwm connectors list` no longer show builtin sources (e.g. `box`, `edgar`) that happen to have a monthly quota, preventing them from being mistaken for account connector IDs.
- **Connector filter deduplication** — The logic for classifying connector sources is now shared between CLI and MCP via `get_connector_sources()` in `shared.py`.
- **Whitespace `source_focus` default** — A whitespace-only `source_focus` value now correctly falls back to `"web"` instead of raising `SourceResolutionError("Unknown source ''")`.
- **Connector ID regex rejects trailing underscores** — `pitchbook_mcp_` (trailing `_`) no longer passes the connector ID pattern and reaches the Perplexity API with an opaque error.
- **Source resolution performance** — Cheap `_BUILTIN_SOURCE_IDS` set-lookup and regex check now run before the blocking rate-limit API call in `resolve_source_focus`.

---

## [0.13.0] - 2026-06-29

### Added

- **Thread Library (FREE — no quota cost)** — A complete, natively-implemented feature to browse, retrieve, and resume past Perplexity conversations via CLI and MCP.
  - **CLI Commands**: `pwm threads` for browsing and `pwm export` for JSON backups of your entire history.
  - **MCP Tools**: `pplx_list_threads` and `pplx_get_thread`.
  - **MCP Resources**: `perplexity://library` and `perplexity://thread/{slug}`.
  - **Resume Conversations**: Any past conversation can now be resumed by passing the thread slug as `conversation_id` to any query tool.
  - _Special thanks and credit to Kyle Brodeur for the endpoint discovery in [kylebrodeur/perplexity-exporter](https://github.com/kylebrodeur/perplexity-exporter) which inspired this feature! We decided to grab the thread aspect from his repo and implement it directly against the REST API for maximum performance._

## [0.12.5] - 2026-06-25

### Fixed

- **Antigravity MCP config path** — Corrected the Antigravity `setup.py` path to properly configure the server in the global `~/.gemini/config/mcp_config.json` location instead of `~/.gemini/antigravity/mcp_config.json`.
- **Model tests** — Updated the `nemotron` model resolution in the test suite to expect the new `nv_nemotron_3_ultra` identifier.
- **Connection error diagnostics** — Improved HTTP error formatting to clearly mention blocked endpoints and network issues, making token debugging easier.

---

## [0.12.4] - 2026-06-14

### Added

- **Claude Opus 4.8** — Updated `claude_opus` to use `claude48opus` and `claude48opusthinking` identifiers, matching Perplexity's latest model roster. Claude Opus 4.7 identifiers are retained in `models.py` for reference.

### Fixed

- **`pwm ask` command name** — Added explicit `name="ask"` to the CLI command decorator. `rich_click>=1.9.8` stopped stripping the `_cmd` suffix from function names, causing `pwm ask` to appear as `pwm ask-cmd` on fresh installs.

---

## [0.12.3] - 2026-06-14

### Added

- **Claude Opus 4.8** — Updated `claude_opus` to use `claude48opus` and `claude48opusthinking` identifiers, matching Perplexity's latest model roster. Claude Opus 4.7 identifiers are retained in `models.py` for reference.

### Fixed

- **`pwm ask` command name** — Added explicit `name="ask"` to the CLI command decorator. `rich_click>=1.9.8` stopped stripping the `_cmd` suffix from function names, causing `pwm ask` to appear as `pwm ask-cmd` on fresh installs.

---

## [0.12.2] - 2026-06-10

### Fixed

- **Sonar 2 Fallback Grounding** — Changed the `Models.SONAR` definition to use standard non-Pro search (`mode="concise"`) instead of defaulting to `"copilot"`. This forces the Perplexity backend to inject search results and citations into the prompt context, generating fully grounded responses instead of returning ungrounded answers on Free-tier accounts or when Pro quota is exhausted.

### Changed

- **Documentation & Skills Update** — Updated `SKILL.md` (project and package data levels), `models.md` reference files, and embedded CLI docs (`ai_doc.py`) to detail Sonar 2's concise mode and the fallback citation grounding mechanism.
- **Version Bump** — Bumped version to `0.12.2` in `pyproject.toml` and `desktop-extension/manifest.json`.

---

## [0.12.1] - 2026-05-22

### Changed

- **Subscription-aware council defaults** — Changed the default Model Council roster from `gpt54,claude_opus,gemini_pro` to the Pro-compatible `gpt54,claude_sonnet,gemini_pro`. The default chairman remains Sonar 2 (`sonar`).
- **Centralized model metadata** — Added a shared model metadata table that tracks display names, providers, council eligibility, thinking support, and minimum subscription tier. Future model/tier changes now update in one place instead of drifting across CLI, MCP, docs, and tests.
- **Clearer usage subscription display** — `pwm usage` and `pplx_usage` now prefer the real account tier from the same `/api/user` path used by `pwm login --check`, and label `/rest/user/settings` subscription data as billing detail.

### Added

- **Sonar 2 as an optional council member** — `sonar` can now be selected as a council member when users explicitly request it, while the default council roster remains premium/provider-diverse.
- **Subscription-aware AI guidance** — MCP tool descriptions, `pwm --ai`, skill docs, and references now instruct agents to check `pplx_usage()` first and avoid Max-only `gpt55` and `claude_opus` on Pro subscriptions.
- **Regression coverage** — Added tests for Pro-compatible defaults, Max-only metadata, Sonar council membership, and subscription/billing display.

---

## [0.11.3] - 2026-05-11

### Fixed

- **Skill install tool detection** — The `pwm skill install all` detection logic was checking whether the `skills/` subdirectory existed inside a tool's config folder, which only gets created _after_ the first skill install. This falsely concluded tools like Claude Code or Cursor weren't installed even when they were. Replaced `_is_tool_detected()` with `_is_tool_installed()` which checks two independent signals (either sufficient): binary on PATH via `shutil.which()`, or the tool's root config directory existing (e.g. `~/.claude`, `~/.cursor`). Each tool now declares its `binary` name and `root_dirs` in the `SkillTarget` dataclass.
- **Clearer detection warning** — "No supported tools detected" message now explains what was checked ("No binary on PATH and no config directory found") instead of the old confusing output.

### Added

- **Hermes Agent skill support** — Added NousResearch's Hermes Agent as a supported platform for skill install/uninstall/update. User-level path: `~/.hermes/skills/`, project-level: `.hermes/skills/`. Respects the `$HERMES_HOME` environment variable. Works on both macOS and Windows (`%USERPROFILE%\.hermes\skills\`).
- **Tests for tool detection** — 11 new unit tests covering `_is_tool_installed` (binary detection, root dir detection, both-missing, no-signal), `_hermes_home` (default and `$HERMES_HOME` override), and target registry validation (Hermes presence, paths, detection metadata on all targets).

---

## [0.11.2] - 2026-05-09

### Added

- **Codex CLI Integration** — Added `/v1/responses` fallback endpoints to natively support the OpenAI Codex CLI. Added instructions in documentation to bypass strict client-side model validation by using `--local-provider lmstudio`.

---

## [0.11.1] - 2026-05-09

### Changed

- **Code Refactoring** — Unified the duplicated token retry and source-focus parsing logic found in `ask()` and `smart_ask()` into a single shared helper function `_execute_with_retry` to improve maintainability.

---

## [0.11.0] - 2026-05-09

### Added

- **Multi-Turn Conversational Context** — Added persistent session management using UUIDs to track and maintain conversational context across multiple queries. All query tools (CLI and MCP) now accept an optional `conversation_id` parameter and return a UUID for tracking the session. State is retained in memory by the MCP server for 1 hour (Resolves #6).
- **AI Docs Update** — Updated `pwm --ai` and `CLAUDE.md` to document the new multi-turn context features.
- **README Update** — Updated `README.md` with a new video preview.

### Fixed

- **403 Access Forbidden** — Fixed widespread 403 Forbidden errors by bumping the `curl-cffi` dependency minimum version to `>=0.15.0` (Resolves #5).
- **Deep Research Timeouts** — Fixed `pplx_deep_research` timing out via MCP and improved CLI UX for long-running queries (Resolves #2).

### Changed

- **Code Cleanup** — Fixed UnboundLocalError risk in `smart_ask()`, ensured consistent import styles, and cleaned up trailing whitespaces.

---

## [0.10.8] - 2026-04-29

### Fixed

- **Claude Desktop Setup** — Added `claude-desktop` to `CLIENT_REGISTRY` to fix setup and installation issues.

---

## [0.10.7] - 2026-04-27

### Changed

- **Sonar → Sonar 2** — Perplexity renamed their in-house model. Updated all user-facing labels, docstrings, CLI help, MCP tool descriptions, and skill docs. The backend API identifier remains `experimental`.
- **Sonar 2 costs 1 Pro Search** — Live testing confirmed Sonar / `pplx_sonar` / `intent='quick'` consumes 1 Pro Search query (previously documented as free). All cost tables, quota protocols, decision flowcharts, and council math corrected across every doc and skill file.
- **Council default cost: 4 Pro Searches** — Default council (3 models + Sonar 2 synthesis) now correctly documented as N+1 Pro Searches instead of N. Affects CLI help, MCP docstrings, SKILL.md, mcp-tools.md, and README.
- **Quota footer for Sonar** — `ask()` now shows "Sonar 2 query completed" instead of "Used 1 Pro Search query" for Sonar queries, distinguishing them from premium model calls while still showing the Pro counter decrement.

### Added

- **Integration test: Sonar Pro Search consumption** — New `TestIntegrationSonarProSearch` in `test_rate_limits.py` fetches `remaining_pro` before and after a live Sonar 2 query, asserts delta, and records observed values in the pytest report (`pytest -rA`).

### Fixed

- **Reference model config** — Updated `experimental` entry label from "Sonar" to "Sonar 2" and description to "Perplexity's latest in-house model." to match live API config.

---

## [0.10.6] - 2026-04-26

### Added

- **GPT-5.5** — OpenAI's latest model, available for Max subscribers. CLI `-m gpt55`, MCP `pplx_gpt55` / `pplx_gpt55_thinking`, API server aliases (`gpt-5.5`, `gpt-55`, etc.), and Model Council support. Thinking toggle supported.
- **Configurable Council Chairman** — The synthesis model (previously hardcoded to Sonar) is now configurable. CLI `--chairman MODEL`, MCP `chairman` parameter on `pplx_council`. Default remains Sonar 2. Non-Sonar chairmen cost 1 extra Pro Search and a warning is displayed.

### Fixed

- **GPT-5.4 description** — Updated from "OpenAI's latest model" to "OpenAI's versatile model" to match Perplexity's updated metadata.
- **Claude Opus display name bug** — CLI council `display_names` dict incorrectly showed "Claude Opus 4.6" instead of "4.7". Fixed.

### Improved

- **Council display names and thinking-toggle set** moved from duplicate local dicts to shared constants (`COUNCIL_DISPLAY_NAMES` and `THINKING_TOGGLEABLE` in `shared.py`). Both MCP server and CLI now import from the single source of truth.
- **Kimi K2.6 thinking toggle** — Now correctly recognized as thinking-toggleable in CLI council (was missing from the hardcoded tuple).
- Reference model config snapshot updated with latest Perplexity API config.

---

## [0.10.5] - 2026-04-22

### Added

- **Kimi K2.6** — Moonshot AI's latest model, available across all layers (CLI `-m kimi_k26`, MCP `pplx_kimi_k26` / `pplx_kimi_k26_thinking`, API server, Model Council). Thinking toggle supported.
- **Claude Opus 4.7** — Upgraded from 4.6 to 4.7 across all model definitions, aliases, council defaults, and documentation. Legacy 4.6/4.5 aliases continue to map to 4.7.

### Fixed

- **Rate limit pre-flight blocking** — Perplexity's `/rest/rate-limit/all` API reports 0 while the account still has quota. Removed the hard block so queries proceed and real 429 errors surface instead.
- **`pwm usage` crash** — `subscription_tier: null` from the API no longer throws `AttributeError`. Displays as "Unknown" gracefully.

### Improved

- Council model display names and thinking-toggleable set moved to module-level constants (derived from `MODEL_MAP`) — no longer rebuilt per query call, and no longer a hardcoded list that drifts when new models are added.
- Removed dead pre-flight rate-limit loop from `council_ask()` and redundant `invalidate_rate_limits()` call.
- **Skill docs updated** — `SKILL.md` and `references/models.md` now include Kimi K2.6, correct Claude 4.7 references, and a note clarifying that `source_focus="none"` does **not** reduce Pro quota cost for premium models.

---

## [0.10.4] - 2026-04-22

### Added

- **Council thinking control** — Enable extended thinking for all council models with `-t` / `--thinking`.
  - `pwm council "query" --thinking` enables thinking variants for GPT-5.4, Claude Sonnet, and Claude Opus. Gemini Pro and Nemotron are always-thinking (unaffected).
  - `pplx_council(query, thinking=True)` MCP tool support.
  - New `COUNCIL_DEFAULT_MODELS_THINKING` preset with thinking model variants.
  - 10 new tests covering thinking flag propagation through CLI, MCP, and core.

---

## [0.10.3] - 2026-04-21

### Fixed

- **`pwm hack claude -m` flag passthrough** -- Click was intercepting unknown flags like `-m` before they could reach the Claude subprocess. Added `ignore_unknown_options` so flags pass through correctly. (Issue #4, thanks @garthgoodson!)
- **Flaky integration test** -- `test_fetch_user_settings_has_limits` was asserting `upload_limit > 0`, which fails for free-tier accounts. Relaxed to `>= 0`.

### Added

- **Alef Agent skill frontmatter** -- When installing the skill for `alef-agent`, the SKILL.md now gets `type: tool` and `status: approved` injected into its frontmatter for Alef Agent compatibility. No other targets are affected.

---

## [0.10.2] - 2026-04-14

### Changed

- **Alef Agent skill platform** — Renamed `cc-claw` to `alef-agent` to reflect the tool's new name. Skill path updated to `~/.alef-agent/workspace/skills/`. Use `pwm skill install alef-agent`.

---

## [0.10.0] - 2026-03-21

### Added

- **Model Council** — Parallel multi-model queries with optional Sonar synthesis. Query multiple AI models simultaneously and get a unified answer combining their perspectives.
  - `pplx_council` MCP tool with interactive model selection UX — AI agents must ask the user which models and how many before executing, with clear cost communication.
  - `pwm council` CLI command with `-m` model selection, `--no-synthesis`, `--json`, and `-s` source focus options.
  - Default council: GPT-5.4, Claude Opus, Gemini Pro (3 Pro Searches). Cost scales linearly with models selected.
  - MCP tool count increased from 16 to 17.
- **Usage-Based Credits** — New "💳 Usage-Based Credits" section in `pwm usage` and `pplx_usage` showing Perplexity's credit system data.
  - Fetches from `/rest/billing/credits` endpoint.
  - Displays: Purchased Credits, Bonus/Promotional Credits (with expiry), Total Available balance, and Text/Image/Video/Audio usage breakdown.
  - `Credits`, `CreditGrant` dataclasses and `fetch_credits()` in `rate_limits.py` with thread-safe caching (5-min TTL).

### Changed

- **`pwm usage` prettified with Rich tables** — Rate Limits, Account, and Credits sections now display as formatted tables with color-coded remaining counts (green → yellow → red) instead of raw text output. Removed source limits noise from Account section.
- All documentation surfaces updated: SKILL.md, `pwm --ai`, CLAUDE.md, README.md, quickstart.md.
- 11 new council CLI tests + updated usage tests.

### Contributors

- **[@dangeReis](https://github.com/dangeReis)** — Model Council implementation (PR [#1](https://github.com/jacob-bd/perplexity-web-mcp/pull/1)). Thank you for this awesome contribution! 🎉

---

## [0.9.5] - 2026-03-16

### Added

- **OpenCode MCP setup** — `pwm setup add opencode` and `pwm setup remove opencode` now configure MCP via OpenCode's custom JSON format (`~/.config/opencode/config.json`).
- **Verify hints after MCP setup** — `pwm setup add claude-code` and `pwm setup add codex` now show verification commands to confirm the setup worked.

### Fixed

- **`pwm hack claude` settings corruption** — Claude Code's `/model` command persists model selections (e.g. `gpt54`) to `~/.claude/settings.json`, breaking normal Claude launches. The hack session now memorizes the settings file before launch and restores it after exit, crash, or Ctrl+C.
- **Claude Code setup detection** — `pwm setup add claude-code` now checks both stdout and stderr for the "already exists" message, fixing false re-configuration on some Claude versions.
- **README model count** — Corrected model count in README.

---

## [0.9.4] - 2026-03-14

### Added

- **CC-Claw skill platform** — Added CC-Claw as a supported skill target (`pwm skill install cc-claw`). Skill path: `~/.cc-claw/workspace/skills/`. Total skill platforms: 9.
- **Quick Start Guide** — New `docs/quickstart.md` covering installation, authentication, first query, MCP setup, diagnostics, models, and source focus.

### Fixed

- **Hardcoded path in model-update workflow** — Removed personal filesystem path from `.agents/workflows/model-update.md`.
- **Desktop extension manifest version** — Bumped from stale 0.9.0 to match current release.
- **Skill docs out of sync** — `skills/perplexity-web-mcp/SKILL.md` and `references/` synced from `data/` (v0.9.1 → v0.9.4, now includes full quota protocol and cost tables).

### Changed

- **docs/ un-gitignored** — `docs/` is now tracked (only `docs/plans/` remains ignored). Internal planning documents removed.
- Skill metadata version bumped to 0.9.4.

---

## [0.9.3] - 2026-03-13

### Changed

- **Gemini CLI skill path** — Updated from `~/.gemini/skills/` to `~/.agents/skills/` to align with Gemini CLI v0.33.1+ which prioritizes the `.agents/skills/` directory. The `.agents/` path is the official cross-tool compatible alias. Detection now checks for the `gemini` binary in PATH instead of the `.gemini/` config directory (same pattern as Codex).
- Skill metadata version bumped to 0.9.3.

---

## [0.9.2] - 2026-03-12

### Added

- **Codex CLI MCP setup** — `pwm setup add codex` now performs real MCP configuration via `codex mcp add` CLI with `~/.codex/config.toml` fallback. Previously redirected users to skill install. Includes `pwm setup remove codex` support.
- **"other" skill export** — `pwm skill install other` exports all skill formats to a `perplexity-web-mcp-skill-export/` directory with a README containing manual installation instructions for all 8 supported platforms.

### Changed

- **Full tool parity with NotebookLM MCP** — Both skill management (8 tools) and MCP setup (7 clients) now match the sibling project. Codex upgraded from skill-only to full auto-setup.
- **README.md overhauled** — Updated model list (8 models, removed GPT-5.2/Gemini Flash/Grok/Kimi references), MCP tool count (16), setup section (added Codex, Cline, Antigravity), API model names, and skill install examples.
- Skill metadata version bumped to 0.9.2.

---

## [0.9.1] - 2026-03-11

### Added

- **NVIDIA Nemotron 3 Super model** — NVIDIA's Nemotron 3 Super 120B added. Identifier: `nv_nemotron_3_super`. Reasoning-only model with thinking permanently enabled.
  - `pplx_nemotron_thinking` MCP tool.
  - API server aliases: `nemotron-3-super`, `nemotron`.
  - CLI: `pwm ask "query" -m nemotron`.
- **Model change detection workflow** — `scripts/detect_model_changes.py` for automated detection of Perplexity model changes. Supports `--from-browser` and `--from-file` for Cloudflare-blocked environments. Reference snapshot at `scripts/reference_model_config.json`.
- `.agents/workflows/model-update.md` — Step-by-step workflow for detecting and applying model changes.

### Removed

- **GPT-5.2** — Removed from Perplexity UI. `pplx_gpt52` and `pplx_gpt52_thinking` MCP tools removed.
- **Gemini 3 Flash** — Removed from Perplexity UI. `pplx_gemini_flash` and `pplx_gemini_flash_think` MCP tools removed.
- **Grok 4.1** — Removed from Perplexity UI. `pplx_grok` and `pplx_grok_thinking` MCP tools removed.
- **Kimi K2.5** — Removed from Perplexity UI. `pplx_kimi_thinking` MCP tool removed.

### Changed

- MCP tool count reduced from 21 to 16 (removed 7 tools for deprecated models, added 1 for Nemotron).
- All documentation surfaces updated: SKILL.md, `pwm --ai`, CLAUDE.md, reference docs.
- Skill metadata version bumped to 0.9.1.

---

## [0.9.0] - 2026-03-11

### Added

- **Quota-aware usage protocol** — Comprehensive AI agent guidelines for conserving Pro Search and Deep Research quotas. Includes a cost model table, mandatory check-before-query protocol, intent classification rubric with concrete examples, and a decision flowchart.
- **Quota footer on all direct tool responses** — Every `ask()` response now appends a footer showing the query cost (Pro Search or Deep Research), remaining quotas, and warnings when Pro quota is running low (<20%) or exhausted. Helps AI agents track usage in real-time even when bypassing smart routing.
- **Cost labels on all MCP tool docstrings** — Every tool now declares its quota cost: model-specific tools marked "COSTS 1 PRO SEARCH QUERY", `pplx_deep_research` marked "COSTS 1 DEEP RESEARCH QUERY (limited monthly pool)".
- **Quota-aware querying section in `pwm --ai`** — New section in the AI reference doc covering cost model, mandatory protocol, intent guide, and decision rules.
- **Cost summary table in `mcp-tools.md`** — Reference doc now includes per-tool cost information.

### Changed

- **MCP server instructions rewritten** — Now lead with cost model, mandatory quota-check protocol, intent classification guidance, and explicit "default to quick" directive. Previously only mentioned `pplx_smart_query` as "recommended".
- **`pplx_smart_query` docstring** — Rewritten to emphasize it is the "RECOMMENDED DEFAULT TOOL" and that `intent='quick'` uses Sonar 2.
- **`pplx_usage` docstring** — Now says "CALL THIS AT THE START OF EVERY SESSION".
- **SKILL.md overhauled** — Critical Rules section updated with quota-first behavior. New "Quota-Aware Usage Protocol (MANDATORY)" section with cost table, session checklist, classification rubric (7+ quick examples, 5 standard, 3 detailed, explicit research rules), decision flowchart, and automatic quota protection details. MCP Tools Summary table now includes a Cost column.
- Skill metadata version bumped to 0.9.0.

---

## [0.8.3] - 2026-03-08

### Added

- **Rich-Click CLI** — Entire CLI converted from manual `sys.argv` parsing to Click + `rich-click`. All commands now show colored, boxed help output with examples.
- **`pwm setup add all`** — Interactive multi-tool MCP setup. Scans system for detected AI tools, shows a Rich table with installation status, and lets you select which tools to configure.
- **`pwm setup remove all`** — Batch removal of MCP configurations with confirmation prompt.
- **Claude Desktop MCP extension** (`.mcpb`) — Bundled extension package for one-click Claude Desktop setup. Includes `run_server.py` launcher with cross-platform `uvx` discovery (macOS, Linux, Windows). Built automatically on every GitHub release.

### Fixed

- **Codex skill paths** — Updated from `.codex/skills/` to `.agents/skills/` per official OpenAI Codex documentation. Detection now checks for the `codex` binary in PATH instead of the shared `~/.agents/` directory.

### Changed

- **`claude-desktop` removed from `pwm setup`** — Claude Desktop is now configured via the `.mcpb` extension file (downloaded from GitHub releases) instead of the setup CLI.
- MCP tool count updated to 21 across all documentation surfaces.

---

## [0.8.2] - 2026-03-05

### Fixed

- **`pwm skill install all` detection** — Tool detection now verifies the config directory has content beyond the `skills/` subdirectory we create. Prevents installing to tools that aren't actually present on the system.

---

## [0.8.1] - 2026-03-05

### Added

- **`pwm skill install all`** — Install the skill to all detected tools on the system in one command. Detects which AI tools (Claude Code, Cursor, Gemini CLI, etc.) are present and installs to each one, with a summary showing installed, already current, and not detected tools.
- **`pwm skill install --help`** / **`pwm skill uninstall --help`** — Now shows usage and available tools instead of erroring with "Unknown tool '--help'".

### Changed

- **`pwm skill update` output** — Now shows a full breakdown: updated tools with version transitions, tools already at current version, and tools not installed.

---

## [0.8.0] - 2026-03-05

### Added

- **GPT-5.4 model support** — OpenAI's latest model added to Perplexity. Identifiers: `gpt54` / `gpt54_thinking`. Supports thinking toggle.
- `pplx_gpt54` and `pplx_gpt54_thinking` MCP tools.
- API server aliases: `gpt-5.4`, `gpt-5-4`, `gpt-54`, `gpt54`.
- CLI: `pwm ask "query" -m gpt54` (with optional `-t` for thinking).

### Changed

- MCP tool count increased from 17 to 19.
- GPT-5.2 descriptions updated from "latest" to reflect GPT-5.4 as the newest OpenAI model.

---

## [0.7.2] - 2026-03-01

### Added

- **No-search writing mode** (`source_focus="none"`) — Query Perplexity models using only their training data, without web search. Available across CLI (`-s none`), MCP tools, and API server. Uses the existing `SearchFocus.WRITING` mode internally.
- **`pwm setup add json`** — Interactive JSON config generator for manual MCP setup. Walks through config type (uvx / regular), command format (name / full path), and scope (server entry / full file), then prints copyable JSON with optional clipboard copy on macOS.

### Fixed

- **MCP `isError` propagation** — `AuthenticationError` and `RateLimitError` now propagate as exceptions from `ask()` and `smart_ask()` instead of being returned as plain text. FastMCP sets `isError: true` on the response, allowing AI agents to programmatically detect auth and rate-limit failures.
- **Token-from-disk retry** — On `AuthenticationError`, the cached client is invalidated and the token file is re-read. If the token changed (user re-authenticated via `pwm login`), the query is retried once automatically.
- **Claude Code setup scope** — `pwm setup add claude-code` now uses `-s user` scope flag and `--` separator, ensuring the MCP server is registered at user scope (persists across projects).
- **Gemini CLI trust flag** — `pwm setup add gemini` now includes `"trust": true` in the config entry, preventing Gemini CLI from prompting for trust confirmation on every use.
- **Antigravity skill project path** — Corrected project-level skill path from `.gemini/antigravity/skills/` to `.agent/skills/` (matching sibling projects and Antigravity docs).

### Changed

- CLI `_cmd_ask()` and `_cmd_research()` now catch `AuthenticationError` and `RateLimitError` with clean error messages to stderr instead of unhandled tracebacks.
- All documentation surfaces (SKILL.md, `pwm --ai`, MCP tool docstrings) updated with `source_focus="none"` option, examples, and workflow patterns.

---

## [0.7.1] - 2026-02-22

### Changed

- **`pwm api` merged into main CLI** — The standalone `pwm-api` entry point is replaced by `pwm api` subcommand. Options: `--host`, `--port`, `--model`, `--log-level`.

---

## [0.7.0] - 2026-02-21

### Added

- **Smart quota-aware routing** (`pplx_smart_query` MCP tool, `smart_ask()` function) — Automatically selects the best model and search type based on current rate limits. Supports four intents: `quick`, `standard`, `detailed`, `research`.
- **`SmartRouter`** — Routing engine with quota classification (healthy/low/critical/exhausted) and graceful downgrade logic.
- **`pwm ask` without `-m`** — CLI now uses smart routing by default when no model is specified. Added `--intent` flag.
- **Router data structures** — `QuotaState`, `RoutingDecision`, `SmartResponse`, `SmartRouter` in `router.py`.
- Exported router types from package `__init__.py`.
- SKILL.md updated with smart routing guidance.

---

## [0.6.0] - 2026-02-20

### Changed

- **`pwm hack claude` model handling rewritten** — Now passes `--model` directly to Claude Code (matching the gemini-web-mcp pattern). Claude Code validates model names against the running API server's `/v1/models` endpoint, and `/model` mid-session switching works with the built-in picker (sonnet, opus, haiku are mapped to Perplexity models server-side). Removed the `ANTHROPIC_MODEL` env var approach that prevented `/model` switching.

---

## [0.5.9] - 2026-02-20

### Added

- **`pwm hack claude --help`** — Added a dynamic help menu that lists all currently available models directly from the API server.
- **`-m` intercept for `pwm hack claude`** — Added support for using `-m` (e.g., `pwm hack claude -m gpt52`), which is automatically converted to `--model` under the hood since Claude Code doesn't natively support the short flag.
- **Vibe Coding Alert** — Added a disclaimer to the README emphasizing the project's educational nature.

---

## [0.5.8] - 2026-02-20

### Fixed

- **Skill Update Deduping** — Prevented duplicate skill updates in `pwm skill update` when the current working directory matches the user directory (e.g., running from `~`).
- **Skill Version Tracking** — Synchronized the internal `SKILL.md` metadata versions to track the CLI releases properly.

---

## [0.5.7] - 2026-02-20

### Added

- **`pwm hack claude` command** — Seamlessly launch Claude Code connected to the local API server.
  - Dynamically binds to an ephemeral port to prevent port collisions with other instances.
  - Automatically isolates Claude Code from existing `ANTHROPIC_` and `CLAUDE_` environment variables (e.g. Vertex configuration) to ensure clean connection.
  - Removes `ANTHROPIC_AUTH_TOKEN` to prevent Claude Code's "Auth conflict" warnings.

---

## [0.5.6] - 2026-02-20

### Changed

- **Gemini 3 Pro updated to Gemini 3.1 Pro** — Model name and identifier updated to `gemini31pro_high` (verified via Chrome DevTools network capture).

---

## [0.5.5] - 2026-02-17

### Changed

- **Claude Sonnet 4.5 replaced by Claude Sonnet 4.6** — Perplexity updated the model. Identifiers changed from `claude45sonnet` / `claude45sonnetthinking` to `claude46sonnet` / `claude46sonnetthinking` (verified via Chrome DevTools network capture). CLI name `claude_sonnet` unchanged.
- API server model mappings updated: `claude-sonnet-4-6` is now the primary name, legacy `claude-sonnet-4-5` aliases still work.

---

## [0.5.4] - 2026-02-16

### Fixed

- OpenClaw skill path corrected to `~/.openclaw/workspace/skills/` (verified against live system).
- OpenCode skill path corrected to `~/.config/opencode/skills/` (verified against nlm source).
- Cline MCP config path corrected to `~/.cline/data/settings/cline_mcp_settings.json` (verified against nlm source).
- All platform paths now verified against upstream documentation or source code.

---

## [0.5.3] - 2026-02-16

### Added

- `pwm setup`: Added support for Cline and Antigravity (7 tools total, parity with nlm CLI).
- `pwm skill`: Added support for OpenCode, Cline, and OpenClaw (8 platforms total, parity with nlm CLI).
- `pwm doctor`: Now checks all 7 MCP tools and 8 skill platforms.

---

## [0.5.2] - 2026-02-16

### Changed

- All dependencies are now included by default. No more `[all]`, `[mcp]`, or `[api]` extras needed. Install with just `pip install perplexity-web-mcp-cli`.
- `fastmcp`, `fastapi`, `uvicorn`, and `httpx` moved from optional extras into base dependencies.

---

## [0.5.1] - 2026-02-16

### Changed

- Expanded `pwm --ai` documentation with detailed model selection, source focus, and combined flag examples.
- Expanded Agent Skill (SKILL.md) with separated CLI examples, source focus table with use cases, and real-world common patterns.
- README, `--ai` doc, and skill now have consistent examples across all three surfaces.

---

## [0.5.0] - 2026-02-16

### Changed

- **Package renamed** from `perplexity-web-mcp` to `perplexity-web-mcp-cli` on PyPI. Install with: `pip install perplexity-web-mcp-cli[all]`. Python import (`perplexity_web_mcp`), CLI commands (`pwm`), and config paths are unchanged.

---

## [0.4.1] - 2026-02-16

### Removed

- Internal planning documents (`.planning/`, `plan/`, `docs/TOOL_CALLING_CHALLENGES.md`) removed from public repo.

### Fixed

- PyPI project URLs corrected from `jbendavi` to `jacob-bd`.

---

## [0.4.0] - 2026-02-16

### Added

- **Unified `pwm` CLI** replacing `pwm-auth` (removed). All commands under one entry point.
- `pwm ask` — query any Perplexity model from the terminal with model selection (`-m`), thinking (`-t`), source focus (`-s`), JSON output, and citation control.
- `pwm research` — deep research from the terminal.
- `pwm login` — authentication (interactive + non-interactive), replaces `pwm-auth`.
- `pwm usage` — check remaining rate limits and quotas.
- `pwm setup` — configure MCP server for AI tools (Claude Code, Claude Desktop, Cursor, Windsurf, Gemini CLI). Supports `add`, `remove`, `list`.
- `pwm skill` — install/uninstall/update Agent Skill across platforms (Claude Code, Cursor, Gemini CLI, Codex, Antigravity). Supports user and project level.
- `pwm doctor` — diagnose installation, authentication, rate limits, MCP configuration, skill installation, and token security.
- `pwm --ai` — comprehensive AI-optimized reference document for LLM agents.
- `shared.py` — single source of truth for model mappings, source focus, client management, rate limits, and the `ask()` function. Both MCP server and CLI import from here (no duplication).
- Agent Skill following the open standard (SKILL.md + references/). Portable across Claude, Cursor, Gemini, Codex, Antigravity.
- Skill data bundled inside the package at `data/` for pip/pipx installs.
- GitHub Actions workflow rewritten for tag-based Trusted Publishing (OIDC, no API token).
- 81 new tests (209 total).

### Removed

- `pwm-auth` CLI entry point (replaced by `pwm login`).

### Changed

- MCP server (`mcp/server.py`) refactored to import from `shared.py` instead of defining its own model maps and query logic.
- README rewritten with PyPI install commands (uv, pipx, pip), full CLI reference, and updated examples.

---

## [0.3.0] - 2026-02-13

Comprehensive stability, performance, and correctness overhaul. No breaking API changes.

### Fixed

- **Resource leak: CurlMime in file upload** (`core.py`) — `CurlMime()` is now wrapped in `try/finally` so it is always closed, even when S3 upload raises an exception.
- **Resource leak: unclosed HTTP sessions** (`rate_limits.py`) — `fetch_rate_limits()` and `fetch_user_settings()` now use context managers to close `curl_cffi` sessions after each call.
- **Resource leak: MCP client never closed** (`mcp/server.py`) — The Perplexity client was created fresh per request but never closed, leaking `curl_cffi` sessions. Replaced with a cached client (see Performance below).
- **RateLimiter blocked all threads during sleep** (`resilience.py`) — `acquire()` held the lock for the entire sleep duration, serializing all threads. Now reserves the time slot under the lock but sleeps outside it.
- **RateLimitError never retried despite being listed as retryable** (`http.py`) — `get()` and `post()` intercepted `RateLimitError` before tenacity could handle it. Now correctly propagates through the retry decorator.
- **Dead code in retry exception handling** (`http.py`) — `_handle_error()` always raises, so the trailing `raise error` after it was unreachable. Removed.
- **Streaming errors left HTTP connections open** (`core.py`) — Both `_complete()` and `_stream()` now use `try/finally` with `gen.close()` to ensure the underlying HTTP response is cleaned up on error.
- **`_process_data()` raised ValueError instead of ResponseParsingError** (`core.py`) — Missing/invalid JSON in SSE data now raises `ResponseParsingError` (part of the exception hierarchy) instead of bare `ValueError`.
- **`_parse_line()` crashed on malformed JSON** (`core.py`) — `JSONDecodeError` and `UnicodeDecodeError` are now caught gracefully; malformed SSE lines return `None` instead of crashing the stream.
- **Race condition in rate limit cache** (`rate_limits.py`) — Added a dedicated `_fetch_lock` with double-checked locking to prevent thundering herd when multiple threads hit a stale cache simultaneously.
- **Unprotected global state in MCP server** (`mcp/server.py`) — `_get_limit_cache()` now uses a `Lock` to prevent duplicate cache creation under concurrent requests.
- **Auth session objects leaked indefinitely** (`mcp/server.py`) — The `_auth_session` global now has a 10-minute TTL. Stale sessions are automatically discarded.
- **`init_search()` had no retry logic** (`http.py`) — Unlike `get()` and `post()`, this endpoint had no retry decorator. Now retries on transient failures with the same strategy.
- **Session rotation silently suppressed all exceptions** (`http.py`) — `with suppress(Exception)` replaced with `try/except` that logs the error at debug level.
- **Silent exception swallowing** (`token_store.py`, `cli/auth.py`) — `save_token()`, `load_token()`, and `get_user_info()` now log failures instead of silently returning `False`/`None`.
- **`get_user_info()` leaked session** (`cli/auth.py`) — Now uses a context manager for the `curl_cffi` session.
- **`ConversationConfig` was mutable** (`config.py`) — Now `frozen=True`, consistent with `ClientConfig`, preventing accidental mutation after creation.

### Performance

- **Cached Perplexity client in MCP server** — The client is now created once and reused across requests, with automatic recreation on token change. Eliminates ~50-100ms of `curl_cffi` session setup overhead per MCP tool call.
- **Smarter error handling in MCP server** — `get_user_info()` is now only called on 403/429 errors (not every error), removing an unnecessary HTTP round-trip on transient failures. Rate limit cache is only invalidated after successful queries or rate-limit errors, not all errors.

### Added

- `tests/test_resilience.py` — 16 tests covering `RateLimiter` behavior, lock-free sleep verification, thread safety, `get_random_browser_profile()`, `RetryConfig` defaults, and `create_retry_decorator` retry/no-retry/callback behavior.
- `tests/test_token_store.py` — 10 tests covering `save_token`, `load_token` priority and fallback, whitespace handling, empty files, and `get_token_or_raise` error message.
- `tests/test_core.py` — 47 tests covering `Perplexity` initialization, `_validate_files` edge cases, `_build_payload` structure, `_format_citations` modes, `_parse_line` SSE parsing, `_process_data` state updates and error handling, and `_build_response` output.
- `pytest-cov` and `pytest-mock` added to test dependency group.

### Changed

- All dependency version constraints now include upper bounds (e.g., `pydantic>=2.12.5,<3.0`) to prevent breakage from major version bumps.

---

## [0.2.0] - 2026-02-13

### Added

- **Rate limit checking** via Perplexity internal REST API (`/rest/rate-limit/all` and `/rest/user/settings`).
- `pplx_usage` MCP tool — check remaining Pro Search, Deep Research, Labs, and Browser Agent quotas.
- `RateLimitCache` — thread-safe, time-based cache for rate limit and user settings data (30s TTL for limits, 5min for settings).
- Pre-flight limit checking before every query in the MCP server.
- `RateLimits`, `UserSettings`, `ConnectorLimits`, `SourceLimit` data models.
- `fetch_rate_limits()` and `fetch_user_settings()` low-level fetch functions.
- Comprehensive test suite for rate limits (`tests/test_rate_limits.py`, 66 tests).

---

## [0.1.0] - 2026-02-03 to 2026-02-05

Initial release. Forked from [perplexity-webui-scraper](https://github.com/henrique-coder/perplexity-webui-scraper) by henrique-coder and rebranded as `perplexity-web-mcp`.

### Core

- `Perplexity` client with session token authentication and browser fingerprint rotation.
- `Conversation` class with query, follow-up, file upload, and streaming support.
- `HTTPClient` with retry (tenacity), rate limiting, and error mapping.
- Custom exception hierarchy: `PerplexityError`, `HTTPError`, `AuthenticationError`, `RateLimitError`, `FileUploadError`, `FileValidationError`, `ResponseParsingError`, `StreamingError`, `ResearchClarifyingQuestionsError`.
- Citation formatting modes: `DEFAULT`, `CLEAN` (remove), `MARKDOWN` (convert to links).
- Search focus (`WEB`, `WRITING`) and source focus (`WEB`, `ACADEMIC`, `SOCIAL`, `FINANCE`).
- Time range filtering (`ALL`, `DAY`, `WEEK`, `MONTH`, `YEAR`).
- Configurable logging with `loguru`.

### Models

- `Models.BEST` — auto-select best model.
- `Models.DEEP_RESEARCH` — in-depth reports.
- `Models.SONAR` — Perplexity's model.
- `Models.GPT_52` / `Models.GPT_52_THINKING` — OpenAI.
- `Models.CLAUDE_45_SONNET` / `Models.CLAUDE_45_SONNET_THINKING` — Anthropic.
- `Models.CLAUDE_46_OPUS` / `Models.CLAUDE_46_OPUS_THINKING` — Anthropic.
- `Models.GEMINI_3_FLASH` / `Models.GEMINI_3_FLASH_THINKING` — Google.
- `Models.GEMINI_3_PRO_THINKING` — Google.
- `Models.GROK_41` / `Models.GROK_41_THINKING` — xAI.
- `Models.KIMI_K25_THINKING` — Moonshot AI.

### MCP Server

- `pplx_query` — flexible model selection with thinking toggle.
- `pplx_ask` — auto-select best model.
- `pplx_deep_research` — deep research reports.
- `pplx_sonar`, `pplx_gpt52`, `pplx_gpt52_thinking`, `pplx_claude_sonnet`, `pplx_claude_sonnet_think`, `pplx_gemini_flash`, `pplx_gemini_flash_think`, `pplx_gemini_pro_think`, `pplx_grok`, `pplx_grok_thinking`, `pplx_kimi_thinking` — model-specific tools.
- `pplx_auth_status`, `pplx_auth_request_code`, `pplx_auth_complete` — in-band authentication for AI agents.
- All query tools support `source_focus` parameter (`web`, `academic`, `social`, `finance`, `all`).

### Anthropic API Compatibility

- Drop-in `/v1/messages` endpoint compatible with Anthropic SDK.
- Model mapping from Anthropic model names to Perplexity models.
- Streaming support via SSE.

### CLI

- `pwm-auth` — interactive and non-interactive authentication.
- `--check` flag to verify token validity.
- `--help` flag.
- Token stored in `~/.config/perplexity-web-mcp/token` with `0600` permissions.
- Environment variable fallback (`PERPLEXITY_SESSION_TOKEN`).

### Documentation

- Comprehensive README with installation options (pipx, pip, git clone).
- MCP config examples for Claude Code CLI, Claude Desktop, and Cursor.
- Project logo.
- Tool calling research and v1 requirements.
- Model Council implementation plan.
