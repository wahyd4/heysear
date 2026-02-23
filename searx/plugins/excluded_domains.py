# SPDX-License-Identifier: AGPL-3.0-or-later
"""Filter out search results from domains configured in ``excluded_domains``
in ``settings.yml``.

.. code:: yaml

   excluded_domains:
     - www.zhihu.com
     - example.com

A result is removed when its hostname (from ``parsed_url``) matches or is a
subdomain of any entry in the list.  For instance, adding ``zhihu.com`` will
also block ``www.zhihu.com`` and ``zhuanlan.zhihu.com``.
"""

import typing as t

from flask_babel import gettext  # pyright: ignore[reportUnknownVariableType]

from searx import settings
from searx.plugins import Plugin, PluginInfo

if t.TYPE_CHECKING:
    import flask
    from searx.search import SearchWithPlugins
    from searx.extended_types import SXNG_Request
    from searx.result_types import Result
    from searx.plugins import PluginCfg

EXCLUDED: set[str] = set()


@t.final
class SXNGPlugin(Plugin):
    """Filter out results whose hostname matches a configured excluded domain."""

    id = "excluded_domains"

    def __init__(self, plg_cfg: "PluginCfg") -> None:
        super().__init__(plg_cfg)
        self.info = PluginInfo(
            id=self.id,
            name=gettext("Excluded domains"),
            description=gettext("Filter out search results from configured excluded domains."),
            preference_section="general",
        )

    def on_result(
        self, request: "SXNG_Request", search: "SearchWithPlugins", result: "Result"
    ) -> bool:  # pylint: disable=unused-argument
        parsed_url = getattr(result, "parsed_url", None)
        if not parsed_url:
            return True
        hostname = parsed_url.hostname
        if not hostname:
            return True
        hostname = hostname.lower()
        for domain in EXCLUDED:
            if hostname == domain or hostname.endswith("." + domain):
                return False
        return True

    def init(self, app: "flask.Flask") -> bool:  # pylint: disable=unused-argument
        global EXCLUDED  # pylint: disable=global-statement
        domains = settings.get("excluded_domains")
        if not domains:
            return False
        EXCLUDED = {d.lower().strip() for d in domains if isinstance(d, str)}
        return bool(EXCLUDED)
