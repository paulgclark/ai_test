import io
import sys
import unittest
from unittest.mock import MagicMock, patch

import requests

import weather
from weather import CITIES, display_table, fetch_high_temps, parse_results


def _make_api_entry(temp, date="2026-03-28"):
    return {"daily": {"temperature_2m_max": [temp], "time": [date]}}


def _make_api_data(cities, temp=72.0, date="2026-03-28"):
    return [_make_api_entry(temp, date) for _ in cities]


class TestCitiesData(unittest.TestCase):
    def test_exactly_50_cities(self):
        self.assertEqual(len(CITIES), 50)

    def test_ranks_are_1_to_50(self):
        ranks = [c["rank"] for c in CITIES]
        self.assertEqual(ranks, list(range(1, 51)))

    def test_all_cities_have_required_fields(self):
        for c in CITIES:
            for field in ("rank", "city", "state", "lat", "lon"):
                self.assertIn(field, c, f"Missing '{field}' in {c}")

    def test_coordinates_are_in_us_bounds(self):
        for c in CITIES:
            self.assertTrue(24 <= c["lat"] <= 50, f"Unexpected lat for {c['city']}: {c['lat']}")
            self.assertTrue(-125 <= c["lon"] <= -66, f"Unexpected lon for {c['city']}: {c['lon']}")


class TestFetchHighTemps(unittest.TestCase):
    def _mock_response(self, data):
        mock_resp = MagicMock()
        mock_resp.json.return_value = data
        mock_resp.raise_for_status.return_value = None
        return mock_resp

    @patch("weather.requests.get")
    def test_sends_all_coordinates(self, mock_get):
        cities = CITIES[:3]
        mock_get.return_value = self._mock_response(_make_api_data(cities))
        fetch_high_temps(cities)

        _, kwargs = mock_get.call_args
        params = kwargs["params"]
        self.assertEqual(params["latitude"].count(","), 2)
        self.assertEqual(params["longitude"].count(","), 2)

    @patch("weather.requests.get")
    def test_request_parameters(self, mock_get):
        mock_get.return_value = self._mock_response(_make_api_data(CITIES[:1]))
        fetch_high_temps(CITIES[:1])

        _, kwargs = mock_get.call_args
        params = kwargs["params"]
        self.assertEqual(params["daily"], "temperature_2m_max")
        self.assertEqual(params["temperature_unit"], "fahrenheit")
        self.assertEqual(params["timezone"], "auto")
        self.assertEqual(params["forecast_days"], 1)
        self.assertEqual(kwargs["timeout"], 15)

    @patch("weather.requests.get")
    def test_raises_on_http_error(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.side_effect = requests.exceptions.HTTPError(
            response=MagicMock(status_code=500, text="server error")
        )
        mock_get.return_value = mock_resp
        with self.assertRaises(requests.exceptions.HTTPError):
            fetch_high_temps(CITIES[:1])


class TestParseResults(unittest.TestCase):
    def test_returns_one_row_per_city(self):
        cities = CITIES[:5]
        api_data = _make_api_data(cities, temp=80.0)
        rows = parse_results(cities, api_data)
        self.assertEqual(len(rows), 5)

    def test_row_contains_city_fields(self):
        cities = CITIES[:1]
        rows = parse_results(cities, _make_api_data(cities, temp=75.5))
        self.assertEqual(rows[0]["city"], "New York")
        self.assertEqual(rows[0]["state"], "NY")
        self.assertEqual(rows[0]["rank"], 1)

    def test_row_contains_temp_and_date(self):
        cities = CITIES[:1]
        rows = parse_results(cities, _make_api_data(cities, temp=65.3, date="2026-03-28"))
        self.assertAlmostEqual(rows[0]["high_f"], 65.3)
        self.assertEqual(rows[0]["date"], "2026-03-28")

    def test_preserves_city_order(self):
        cities = CITIES[:3]
        api_data = [
            _make_api_entry(50.0),
            _make_api_entry(60.0),
            _make_api_entry(70.0),
        ]
        rows = parse_results(cities, api_data)
        self.assertEqual([r["high_f"] for r in rows], [50.0, 60.0, 70.0])

    def test_none_temp_is_preserved(self):
        cities = CITIES[:1]
        api_data = [_make_api_entry(None)]
        rows = parse_results(cities, api_data)
        self.assertIsNone(rows[0]["high_f"])


class TestDisplayTable(unittest.TestCase):
    def _capture(self, rows):
        buf = io.StringIO()
        sys.stdout = buf
        try:
            display_table(rows)
        finally:
            sys.stdout = sys.__stdout__
        return buf.getvalue()

    def _make_rows(self, cities=None, temp=72.0, date="2026-03-28"):
        cities = cities or CITIES[:3]
        return parse_results(cities, _make_api_data(cities, temp, date))

    def test_prints_all_city_rows(self):
        rows = self._make_rows(CITIES)
        output = self._capture(rows)
        data_lines = [l for l in output.splitlines() if l and l[0].isdigit()]
        self.assertEqual(len(data_lines), 50)

    def test_shows_date_in_header(self):
        rows = self._make_rows(date="2026-03-28")
        output = self._capture(rows)
        self.assertIn("2026-03-28", output)

    def test_shows_temperature(self):
        rows = self._make_rows(CITIES[:1], temp=88.4)
        output = self._capture(rows)
        self.assertIn("88.4", output)

    def test_none_temp_renders_as_na(self):
        rows = parse_results(CITIES[:1], [_make_api_entry(None)])
        output = self._capture(rows)
        self.assertIn("N/A", output)

    def test_shows_city_and_state(self):
        rows = self._make_rows(CITIES[:1])
        output = self._capture(rows)
        self.assertIn("New York", output)
        self.assertIn("NY", output)


class TestMain(unittest.TestCase):
    @patch("weather.fetch_high_temps")
    def test_successful_run_prints_table(self, mock_fetch):
        mock_fetch.return_value = _make_api_data(CITIES)
        buf = io.StringIO()
        sys.stdout = buf
        try:
            weather.main()
        finally:
            sys.stdout = sys.__stdout__
        output = buf.getvalue()
        self.assertIn("New York", output)
        data_lines = [l for l in output.splitlines() if l and l[0].isdigit()]
        self.assertEqual(len(data_lines), 50)

    @patch("weather.fetch_high_temps", side_effect=requests.exceptions.ConnectionError)
    def test_connection_error_exits_1(self, _):
        with self.assertRaises(SystemExit) as cm:
            weather.main()
        self.assertEqual(cm.exception.code, 1)

    @patch("weather.fetch_high_temps", side_effect=requests.exceptions.Timeout)
    def test_timeout_exits_1(self, _):
        with self.assertRaises(SystemExit) as cm:
            weather.main()
        self.assertEqual(cm.exception.code, 1)

    @patch("weather.fetch_high_temps")
    def test_http_error_exits_1(self, mock_fetch):
        mock_fetch.side_effect = requests.exceptions.HTTPError(
            response=MagicMock(status_code=429, text="rate limited")
        )
        with self.assertRaises(SystemExit) as cm:
            weather.main()
        self.assertEqual(cm.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
