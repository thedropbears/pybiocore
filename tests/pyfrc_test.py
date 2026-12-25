# NB: autonomous is tested separately in autonomous_test.py
from wpilib.testing.robot_tests import (
    test_disabled,
    test_operator_control,
)

# Make pyflakes happy about our imports.
__all__ = (
    "test_disabled",
    "test_operator_control",
)
