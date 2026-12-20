# -*- coding: utf-8 -*-

# Copyright (C) 2014 Osmo Salomaa
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import poor.test
from poor.geocoder import parse_dms_coordinates


class RecordingGeocoderProvider:

    def __init__(self):
        self.queries = []

    def geocode(self, query, **kwargs):
        self.queries.append(query)
        return []

    def autocomplete(self, query, **kwargs):
        self.queries.append(query)
        return []


class TestGeocoder(poor.test.TestCase):

    def test___new____no(self):
        a = poor.Geocoder("digitransit")
        b = poor.Geocoder("opencage")
        assert a is not b

    def test___new____yes(self):
        a = poor.Geocoder("digitransit")
        b = poor.Geocoder("digitransit")
        assert a is b

    def test_geocode__geo_uri(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("geo:60.169,24.941")
        assert point[0]["x"] == 24.941
        assert point[0]["y"] == 60.169

    def test_geocode__geo_uri_negative(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("geo:-60.169,-24.941")
        assert point[0]["x"] == -24.941
        assert point[0]["y"] == -60.169

    def test_geocode__lat_lon_comma(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("60.169,24.941")
        assert point[0]["x"] == 24.941
        assert point[0]["y"] == 60.169

    def test_geocode__lat_lon_comma_negative(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("-60.169,-24.941")
        assert point[0]["x"] == -24.941
        assert point[0]["y"] == -60.169

    def test_geocode__lat_lon_space(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("60.169 24.941")
        assert point[0]["x"] == 24.941
        assert point[0]["y"] == 60.169

    def test_geocode__lat_lon_space_negative(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("-60.169 -24.941")
        assert point[0]["x"] == -24.941
        assert point[0]["y"] == -60.169

    def test_geocode__lat_lon_separators(self):
        geocoder = poor.Geocoder("default")
        for query in ("60.169, 24.941", " 60.169 , 24.941 ",
                      "60.169   24.941", "-60.169 , -24.941"):
            point = geocoder.geocode(query)
            sign = -1 if query.startswith("-") else 1
            assert point[0]["x"] == sign * 24.941
            assert point[0]["y"] == sign * 60.169

    def test_geocode__invalid_coordinates_use_provider(self):
        geocoder = object.__new__(poor.Geocoder)
        geocoder._provider = RecordingGeocoderProvider()
        queries = ("60°75' N, 24°56' E",
                   "60°10'61\" N, 24°56' E",
                   "91°10' N, 24°56' E",
                   "60.169;24.941", "60.169/24.941",
                   "60.169,,24.941", "60.169,24.941 extra",
                   "60 10' N, 24°56' E")
        for query in queries:
            assert geocoder.geocode(query) == []
        assert geocoder._provider.queries == list(queries)

    def test_autocomplete__coordinate_recognition(self):
        geocoder = object.__new__(poor.Geocoder)
        geocoder._provider = RecordingGeocoderProvider()
        for query in ("60.169,24.941", "60.169 , 24.941",
                      "-60.169 -24.941",
                      "60°10'08.4\" N, 24°56'27.6\" E"):
            assert geocoder.autocomplete(query) == []
        assert geocoder._provider.queries == []
        queries = ("60.169;24.941", "60.169,24.941 extra",
                   "60°75' N, 24°56' E")
        for query in queries:
            assert geocoder.autocomplete(query) == []
        assert geocoder._provider.queries == list(queries)

    def test_geocode__dms(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("60°10'08.4\" N, 24°56'27.6\" E")
        assert abs(point[0]["x"] - 24.941) < 1e-9
        assert abs(point[0]["y"] - 60.169) < 1e-9

    def test_geocode__dms_south_west(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("60°10'08.4\" S, 24°56'27.6\" W")
        assert abs(point[0]["x"] + 24.941) < 1e-9
        assert abs(point[0]["y"] + 60.169) < 1e-9

    def test_geocode__dms_degrees_minutes(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("60°10' N, 24°56' E")
        assert abs(point[0]["x"] - (24 + 56 / 60)) < 1e-9
        assert abs(point[0]["y"] - (60 + 10 / 60)) < 1e-9

    def test_geocode__dms_unicode_primes(self):
        geocoder = poor.Geocoder("default")
        point = geocoder.geocode("60°10′08.4″N, 24°56′27.6″E")
        assert abs(point[0]["x"] - 24.941) < 1e-9
        assert abs(point[0]["y"] - 60.169) < 1e-9

    def test_parse_dms_coordinates__invalid(self):
        # Minutes and seconds must be below 60.
        assert parse_dms_coordinates("60°75' N, 24°56' E") is None
        assert parse_dms_coordinates("60°10'61\" N, 24°56' E") is None
        # Fractional degrees cannot be combined with minutes/seconds.
        assert parse_dms_coordinates("60.5°10' N, 24°56' E") is None
        # A single component, plain text and decimal pairs are not DMS.
        assert parse_dms_coordinates("60°10'08.4\" N") is None
        assert parse_dms_coordinates("Helsinki") is None
        assert parse_dms_coordinates("60.169,24.941") is None
        assert parse_dms_coordinates(None) is None
