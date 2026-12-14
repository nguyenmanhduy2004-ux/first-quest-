from html import unescape
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from app import create_app
from app.views import main


class OutingTests(TestCase):
    def setUp(self):
        app = create_app()
        app.config.update(TESTING=True, GOOGLE_MAPS_API_KEY="")
        self.app = app
        self.client = app.test_client()

    def test_home_serves_the_search_form_and_stylesheet(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'name="zipcode"', response.data)
        stylesheet = self.client.get("/static/outing.css")
        self.addCleanup(stylesheet.close)
        self.assertEqual(stylesheet.mimetype, "text/css")
        self.assertEqual(stylesheet.status_code, 200)

    def test_invalid_postal_code_returns_to_the_search_form(self):
        with patch.object(main, "get_address") as lookup:
            response = self.client.get("/check?zipcode=123", follow_redirects=True)
        self.assertEqual(response.request.path, "/")
        self.assertEqual([step.status_code for step in response.history], [302])
        self.assertIn("郵便番号は7桁の数字で入力してください。", response.get_data(as_text=True))
        lookup.assert_not_called()

    def test_map_and_forecast_share_the_same_coordinates(self):
        address = {"pref": "東京都", "city": "渋谷区", "town": "渋谷"}
        forecast = [{"date": "12/14", "weather": "晴れ", "max": 15, "min": 4, "rain": 0}]
        air = [{"date": "12/14", "pm2_5": 6, "uv_index": 1}]

        for fallback, coordinates in ((False, (35.6589, 139.70665)), (True, (35.6895, 139.6917))):
            with self.subTest(fallback=fallback):
                lat, lng = coordinates
                location = {
                    "name": "東京都" if fallback else "渋谷",
                    "latitude": lat,
                    "longitude": lng,
                    "elevation": None,
                    "is_capital": fallback,
                }
                with (
                    patch.object(main, "get_address", return_value=address) as lookup,
                    patch.object(main, "get_location", return_value=location),
                    patch.object(main, "get_forecast", return_value=forecast) as weather,
                    patch.object(main, "get_air_quality", return_value=air) as quality,
                ):
                    self.app.config["GOOGLE_MAPS_API_KEY"] = ""
                    response = self.client.get("/check?zipcode=150-0002")
                    self.assertEqual(response.status_code, 200)
                    lookup.assert_called_once_with("1500002")
                    weather.assert_called_once_with(lat, lng)
                    quality.assert_called_once_with(lat, lng)

                    html = response.get_data(as_text=True)
                    self.assertIn("1週間の天気", html)
                    self.assertIn("PM2.5", html)
                    start = html.index("https://www.google.com/maps/search/")
                    url = unescape(html[start:html.index('"', start)])
                    self.assertEqual(parse_qs(urlsplit(url).query)["query"], [f"{lat},{lng}"])
                    self.assertNotIn("forecast-map.js", html)

                    self.app.config["GOOGLE_MAPS_API_KEY"] = "test-key"
                    embedded = self.client.get("/check?zipcode=150-0002").get_data(as_text=True)
                    self.assertIn(f'data-latitude="{lat}" data-longitude="{lng}"', embedded)
                    self.assertIn("/static/forecast-map.js", embedded)

    def test_weather_api_failure_returns_to_the_search_form(self):
        with patch.object(main, "get_address", side_effect=main.ApiError("API unavailable")):
            response = self.client.get("/check?zipcode=150-0002", follow_redirects=True)
        self.assertEqual(response.request.path, "/")
        self.assertEqual([step.status_code for step in response.history], [302])
        self.assertIn(b"API unavailable", response.data)