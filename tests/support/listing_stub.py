"""A catalogue refresh (`R-OG-80.1`) that answers without any client or file of the host."""

from unittest import mock

from orchestration import bridge


def refresh_lists(case, *models):
    """For the duration of ``case``, every refresh reads exactly ``models``."""

    listed = list(models)
    for name, reply in (
            ("listing_reading", (listed, 0, bridge.LISTING_ANSWERED)),
            ("read_model_file", bridge.ModelFile(listed, [], "stub file", ""))):
        patcher = mock.patch.object(bridge, name, lambda *_a, _reply=reply, **_k: _reply)
        patcher.start()
        case.addCleanup(patcher.stop)
