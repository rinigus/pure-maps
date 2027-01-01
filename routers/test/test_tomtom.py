# -*- coding: utf-8 -*-

# Copyright (C) 2015 Osmo Salomaa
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
from routers import tomtom


class TestModule(poor.test.TestCase):

    def setup_method(self, method):
        self.router = poor.Router("tomtom")

    def test_geocode(self):
        result = self.router.route([(25.0201,60.2251), (25.0836,60.2366)])
        result = poor.AttrDict(result)
        assert result.maneuvers
        assert result.x
        assert result.y


def test_instruction_between_route_points():
    result = poor.AttrDict({
        "legs": [{"points": [
            {"longitude": 0, "latitude": 0},
            {"longitude": 2, "latitude": 0},
            {"longitude": 3, "latitude": 0},
        ]}],
        "summary": {},
        "guidance": {"instructions": [
            {"pointIndex": 0, "point": {"longitude": 0, "latitude": 0},
             "maneuver": "DEPART", "routeOffsetInMeters": 0, "travelTimeInSeconds": 0},
            {"pointIndex": 0, "point": {"longitude": 1, "latitude": 0},
             "maneuver": "FOLLOW", "routeOffsetInMeters": 100, "travelTimeInSeconds": 10},
            {"pointIndex": 2, "point": {"longitude": 3, "latitude": 0},
             "maneuver": "ARRIVE", "routeOffsetInMeters": 300, "travelTimeInSeconds": 30},
        ]},
    })
    route = tomtom.parse_result([(0, 0), (3, 0)], result, "car", "en-GB")
    assert route["x"] == [0, 1, 2, 3]
    assert route["location_indexes"] == [0, 3]
    assert [m["duration"] for m in route["maneuvers"]] == [10, 20, 0]


def test_instruction_after_waypoint():
    result = poor.AttrDict({
        "legs": [
            {"points": [{"longitude": 0, "latitude": 0},
                        {"longitude": 2, "latitude": 0}]},
            {"points": [{"longitude": 2, "latitude": 0},
                        {"longitude": 4, "latitude": 0}]},
        ],
        "summary": {},
        "guidance": {"instructions": [
            {"pointIndex": 0, "point": {"longitude": 0, "latitude": 0},
             "maneuver": "DEPART", "routeOffsetInMeters": 0, "travelTimeInSeconds": 0},
            {"pointIndex": 2, "point": {"longitude": 2, "latitude": 0},
             "maneuver": "WAYPOINT_REACHED", "routeOffsetInMeters": 200,
             "travelTimeInSeconds": 20},
            {"pointIndex": 2, "point": {"longitude": 3, "latitude": 0},
             "maneuver": "FOLLOW", "routeOffsetInMeters": 300, "travelTimeInSeconds": 30},
            {"pointIndex": 3, "point": {"longitude": 4, "latitude": 0},
             "maneuver": "ARRIVE", "routeOffsetInMeters": 400, "travelTimeInSeconds": 40},
        ]},
    })
    route = tomtom.parse_result([(0, 0), (2, 0), (4, 0)], result, "car", "en-GB")
    assert route["x"] == [0, 2, 2, 3, 4]
    assert route["location_indexes"] == [0, 1, 4]
