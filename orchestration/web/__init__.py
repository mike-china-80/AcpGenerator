"""The read tier of the console: a store gate, a read-only opener, one page.

Three modules and no fourth in this landing: :mod:`orchestration.web.gate`
measures whether the console state may be served at all, 
:mod:`orchestration.web.reader` opens it read-only and renders what the console
renders, and :mod:`orchestration.web.server` serves one loopback page from a
fixed route table. Nothing here imports :class:`orchestration.state.Store`: the
only writable opener is the host-side service, which is a later increment.
"""
