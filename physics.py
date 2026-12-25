from __future__ import annotations

import typing

from phoenix6.swerve.sim_swerve_drivetrain import SimSwerveDrivetrain
from wpilib.simulation import SystemcoreSim
from wpimath import Translation2d, units

if typing.TYPE_CHECKING:
    from robot import MyRobot


class PhysicsEngine:
    def __init__(self, robot: MyRobot) -> None:
        self.field = robot.field
        self.chassis = robot.chassis

        constants = self.chassis.tuner_constants
        module_constants = [
            constants.front_left,
            constants.front_right,
            constants.back_left,
            constants.back_right,
        ]
        self.swerve = SimSwerveDrivetrain(
            [
                Translation2d(module.location_x, module.location_y)
                for module in module_constants
            ],
            self.chassis.imu.sim_state,
            module_constants,
        )

    def update_sim(self, tm_diff: units.seconds) -> None:
        self.swerve.update(
            tm_diff, SystemcoreSim.get_vin_voltage(), self.chassis.modules
        )

        fl, fr, bl, br = (
            module.get_current_velocity() for module in self.chassis.modules
        )
        velocities = self.chassis.kinematics.to_chassis_velocities((fl, fr, bl, br))
        self.field.set_robot_pose(
            self.field.get_robot_pose() + velocities.to_twist2d(tm_diff).exp()
        )
