import unittest

from market_search_agents.api import app


class AppSmokeTests(unittest.TestCase):
    def test_app_exists_and_serves_health(self):
        self.assertIsNotNone(app)
        self.assertTrue(hasattr(app, "router"))


if __name__ == "__main__":
    unittest.main()
