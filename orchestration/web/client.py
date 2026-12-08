"""The connector: encode, connect, send, read one reply, raise one unavailability.

This module **connects** and nothing else. It does not mint a token, does not hold
one, does not spend one and does not map a protocol code onto an HTTP status -
:mod:`orchestration.bridge` owns the custody and :mod:`orchestration.web.server`
owns the status. Keeping the three apart is what makes `R-OG-14.3`'s "no token is
rendered" a property of the module list rather than of a careful reviewer.

The unavailability is one named exception with one sentence, and the server
answers `503` from it (`R-OG-8.6`). A refusal that raised a library error would
reach the client as a status-less reply, which is the defect `R-OG-8.4` refuses.
Both ends of the connection carry a timeout (`bridge.SOCKET_TIMEOUT_SECONDS`), so
a peer that accepts and never answers arrives here as the same unavailability
rather than holding the served thread; `socket.timeout` is an `OSError`, so the
two `except OSError` arms below already carry it.
"""

import json

from ..bridge import BridgeUnavailable, connect, family_available, round_trip

REFUSAL_ABSENT = (
    "The host-side write service is unavailable: no endpoint at the declared path."
)

__all__ = [
    "ClientUnavailable",
    "connect_to_service",
    "family_available",
    "request",
    "round_trip",
]


class ClientUnavailable(Exception):
    """The service cannot be reached, or answered nothing usable."""


def connect_to_service(root):
    """A connected socket to the service at ``root``, or :class:`ClientUnavailable`."""

    try:
        return connect(root)
    except BridgeUnavailable as exc:
        raise ClientUnavailable(str(exc)) from exc
    except OSError as exc:
        raise ClientUnavailable(REFUSAL_ABSENT) from exc


def request(root, payload):
    """One request, one reply: the only call the served tier makes on this module.

    The socket is closed before the reply is returned, so a served request never
    holds a handle on the service while it answers the client.
    """

    connected = connect_to_service(root)
    try:
        reply = round_trip(connected, payload)
    except OSError as exc:
        raise ClientUnavailable(REFUSAL_ABSENT) from exc
    finally:
        connected.close()
    if not isinstance(reply, dict) or "code" not in reply:
        raise ClientUnavailable("The host-side write service answered no protocol line.")
    return reply


def encode(payload):
    """The protocol's one line encoding, named so a test can compare bytes."""

    return (json.dumps(payload, ensure_ascii=True) + "\n").encode("utf-8")
