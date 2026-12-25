"""Compatibility fix for running MagicBot on the WPILib 2027 beta.

robotpy-wpilib-utilities 2027.0.0a8 uses
``DriverStationBackend.get_control_word()``, which WPILib 2027.1.0b1 removed.

TODO: delete this, and the wpilib override in pyproject.toml, once a version of
robotpy-wpilib-utilities that supports the beta is released.
"""

import hal
import wpilib

if not hasattr(wpilib.DriverStationBackend, "get_control_word"):
    setattr(  # noqa: B010
        wpilib.DriverStationBackend, "get_control_word", hal.get_control_word
    )
