"""The served tier of the console: a gate, an opener, projections, one server.

Six modules and no seventh: :mod:`orchestration.web.gate` measures whether the
console state may be served at all, :mod:`orchestration.web.reader` opens it
read-only and renders what the console renders, :mod:`orchestration.web.views_json`
projects every read the seven documents and the `/api/*` rows answer,
:mod:`orchestration.web.server` serves the pattern route table,
:mod:`orchestration.web.client` connects to the host-side write service and
nothing else, and this package's assets carry the one template, the one
stylesheet and the one script.

**Nothing here opens the store for writing.** No module under this package
imports :class:`orchestration.state.Store`, mints a token, spends one or takes a
worker lock: the one writable opener is :mod:`orchestration.bridge`, which is
outside the served tier on purpose (`R-OG-14.1`, `R-OG-14.4`).
"""
