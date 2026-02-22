# SPDX-License-Identifier: AGPL-3.0-or-later
# pylint: disable=missing-module-docstring,disable=missing-class-docstring,invalid-name

from urllib.parse import urlparse

import searx
import searx.plugins
import searx.preferences
import searx.results

from searx.result_types import Result
from searx.extended_types import sxng_request

from tests import SearxTestCase
from .test_plugins import get_search_mock


class PluginExcludedDomains(SearxTestCase):

    def setUp(self):
        super().setUp()
        engines = {}

        self.storage = searx.plugins.PluginStorage()
        self.storage.load_settings({"searx.plugins.excluded_domains.SXNGPlugin": {"active": True}})
        self.storage.init(self.app)
        self.pref = searx.preferences.Preferences(["simple"], ["general"], engines, self.storage)
        self.pref.parse_dict({"locale": "en"})

    def test_plugin_store_init(self):
        self.assertEqual(1, len(self.storage))

    def _on_result(self, url):
        result = Result()
        result.url = url  # type: ignore
        result.parsed_url = urlparse(url)
        search = get_search_mock("test", user_plugins=["excluded_domains"])

        with self.app.test_request_context():
            sxng_request.preferences = self.pref
            return self.storage.on_result(sxng_request, search, result)

    def test_excluded_domain_is_filtered(self):
        self.assertFalse(self._on_result("https://www.zhihu.com/question/123"))

    def test_non_excluded_domain_is_kept(self):
        self.assertTrue(self._on_result("https://www.example.org/page"))

    def test_subdomain_of_excluded_is_filtered(self):
        # www.zhihu.com is in the excluded list; a sub-subdomain should also match
        self.assertFalse(self._on_result("https://foo.www.zhihu.com/bar"))

    def test_result_without_url_is_kept(self):
        result = Result()
        search = get_search_mock("test", user_plugins=["excluded_domains"])
        with self.app.test_request_context():
            sxng_request.preferences = self.pref
            self.assertTrue(self.storage.on_result(sxng_request, search, result))
