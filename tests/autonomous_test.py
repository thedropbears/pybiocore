import hal
import pytest
from robotpy_ext.autonomous.selector_tests import (  # type: ignore[import-untyped]
    test_all_autonomous as _test_all_autonomous,
)
from wpilib.simulation import DriverStationSim
from wpilib.testing.controller import RobotTestController


@pytest.mark.slow_integration_test
@pytest.mark.parametrize("alliance", ["RED", "BLUE"])
def test_all_autonomous(control: RobotTestController, alliance: str):
    station: hal.AllianceStationID = getattr(hal.AllianceStationID, f"{alliance}_1")
    DriverStationSim.set_alliance_station_id(station)

    _test_all_autonomous(control)

    # Clean up the global simulation state we set.
    DriverStationSim.set_alliance_station_id(hal.AllianceStationID.UNKNOWN)
