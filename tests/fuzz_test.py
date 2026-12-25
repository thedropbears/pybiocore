from __future__ import annotations

import os
import random
import typing

import hal
import pytest
import wpilib.simulation
from wpilib.simulation import DriverStationSim

if typing.TYPE_CHECKING:
    from wpilib.testing.controller import RobotTestController

pytestmark = pytest.mark.integration_test


def rand_bool() -> bool:
    return random.getrandbits(1) != 0


def rand_axis() -> float:
    """Get a random number between -1 and 1."""
    return random.random() * 2 - 1


def rand_pov() -> wpilib.POVDirection:
    """Pick a random POV hat value."""
    return random.choice(list(wpilib.POVDirection.__members__.values()))


class AllTheThings:
    """Fuzzer for robot hardware inputs."""

    def __init__(self) -> None:
        self.dios = [
            dio
            for dio in map(
                wpilib.simulation.DIOSim,
                range(wpilib.SensorUtil.get_num_smart_io_ports()),
            )
            if dio.get_initialized()
        ]

    def fuzz(self) -> None:
        for dio in self.dios:
            if dio.get_is_input():  # pragma: no branch
                dio.set_value(rand_bool())


class DSInputs:
    """Fuzzer for HIDs attached to the driver station."""

    def __init__(self) -> None:
        self.gamepad = wpilib.simulation.GamepadSim(0)
        self.joystick = wpilib.simulation.JoystickSim(1)

    def fuzz(self) -> None:
        fuzz_gamepad(self.gamepad)
        fuzz_joystick(self.joystick)


def fuzz_joystick(joystick: wpilib.simulation.JoystickSim) -> None:
    """Fuzz a Logitech Extreme 3D Pro flight stick."""
    for axis in range(5):
        joystick.set_raw_axis(axis, rand_axis())
    for button in range(12):
        joystick.set_raw_button(button, rand_bool())
    joystick.set_pov(rand_pov())


def fuzz_gamepad(gamepad: wpilib.simulation.GamepadSim) -> None:
    """Fuzz a gamepad."""
    gamepad.set_left_x(rand_axis())
    gamepad.set_left_y(rand_axis())
    gamepad.set_right_x(rand_axis())
    gamepad.set_right_y(rand_axis())
    gamepad.set_left_trigger_axis(random.random())
    gamepad.set_right_trigger_axis(random.random())
    for button in wpilib.Gamepad.Button.__members__.values():
        gamepad.set_button(button, rand_bool())
    gamepad.set_pov(rand_pov())


def get_alliance_stations() -> list[str]:
    choices_env_var = "FUZZ_ALLIANCE_STATIONS"
    choices_env = os.environ.get(choices_env_var, None)
    if choices_env is not None:  # pragma: no cover
        return choices_env.split(",")

    stations = (1, 2, 3)
    if "CI" in os.environ:  # pragma: no branch
        choices = [
            f"{alliance}_{station}"
            for alliance in ("BLUE", "RED")
            for station in stations
        ]
    else:  # pragma: no cover
        choices = [f"BLUE_{random.choice(stations)}", f"RED_{random.choice(stations)}"]

    os.environ[choices_env_var] = ",".join(choices)
    return choices


@pytest.mark.parametrize("station", get_alliance_stations())
def test_fuzz(control: RobotTestController, station: str) -> None:
    station_id = getattr(hal.AllianceStationID, station)

    with control.run_robot():
        things = AllTheThings()
        hids = DSInputs()

        # Disabled mode
        control.step_timing(seconds=0.2, autonomous=False, enabled=False)
        DriverStationSim.set_alliance_station_id(station_id)
        things.fuzz()
        hids.fuzz()
        control.step_timing(seconds=0.2, autonomous=False, enabled=False)

        # Autonomous mode
        things.fuzz()
        control.step_timing(seconds=0.2, autonomous=True, enabled=False)
        things.fuzz()
        control.step_timing(seconds=0.2, autonomous=True, enabled=True)

        # Transition between autonomous and teleop
        things.fuzz()
        control.step_timing(seconds=0.2, autonomous=False, enabled=False)
        things.fuzz()
        control.step_timing(seconds=0.2, autonomous=False, enabled=True)

        # Teleop
        for _ in range(20):
            things.fuzz()
            hids.fuzz()
            control.step_timing(seconds=0.1, autonomous=False, enabled=True)

        DriverStationSim.set_alliance_station_id(hal.AllianceStationID.UNKNOWN)


def test_fuzz_test(control: RobotTestController) -> None:
    with control.run_robot():
        hids = DSInputs()

        # Start the robot in disabled mode for a short period
        control.step_timing(seconds=0.5, autonomous=False, enabled=False)

        # ... in disabled utility mode too
        DriverStationSim.set_robot_mode(hal.RobotMode.UTILITY)
        control.step_timing(seconds=0.5, autonomous=False, enabled=False)

        DriverStationSim.set_enabled(True)

        assert control.robot_is_alive

        for _ in range(20):
            hids.fuzz()
            DriverStationSim.notify_new_data()
            wpilib.simulation.step_timing(0.2)
            assert control.robot_is_alive
