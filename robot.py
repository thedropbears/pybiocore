from typing import override

import magicbot
import ntcore
import tunables
import wpilib
import wpilib.deployinfo
from magicbot import tunable

import utilities.magicbot_compat  # noqa: F401
from components.chassis import ChassisComponent
from utilities.game import is_red
from utilities.scalers import rescale_js


class MyRobot(magicbot.MagicRobot):
    # Components
    chassis: ChassisComponent

    # Driving constraints
    max_speed = tunable(0.8)  # m/s
    max_spin_rate = tunable(2.5)  # rad/s

    slowed_speed = tunable(1)

    test_x = tunable(0.0)
    test_y = tunable(0.0)
    test_omega = tunable(0.0)

    is_command_driving = tunable(False)

    test_max_speed = tunable(0.8)
    test_spin_rate = tunable(1)

    @override
    def create_objects(self) -> None:
        self.data_log = wpilib.DataLogManager.get_log()

        # Log driver station data
        wpilib.DriverStation.start_data_log(self.data_log)

        # Log deploy info to show in AdvantageScope.
        meta_table = ntcore.NetworkTableInstance.get_default().get_table("Metadata")
        deploy_info = wpilib.deployinfo.get_deploy_data()
        if deploy_info is not None:
            for k, v in deploy_info.items():
                meta_table.put_string(k, v)

        # Also log Systemcore metadata.
        meta_table.put_string("runtime_type", self.get_runtime_type().name)
        meta_table.put_string(
            "serial_number", wpilib.RobotController.get_serial_number()
        )

        self.gamepad = wpilib.Gamepad(0)

        self.field = wpilib.Field2d()
        tunables.publish("Field", self.field)

    @override
    def simulation_init(self) -> None:
        from physics import PhysicsEngine

        self.physics = PhysicsEngine(self)
        self.last_sim_time = wpilib.Timer.get_timestamp()

    @override
    def simulation_periodic(self) -> None:
        now = wpilib.Timer.get_timestamp()
        self.physics.update_sim(now - self.last_sim_time)
        self.last_sim_time = now

    @override
    def teleop_periodic(self) -> None:
        drive_speed = self.max_speed
        spin_rate = self.max_spin_rate

        if self.gamepad.get_left_trigger() > 0.5:
            drive_speed = self.slowed_speed

        drive_x = -rescale_js(self.gamepad.get_left_y(), 0.05, 1.5) * drive_speed
        drive_y = -rescale_js(self.gamepad.get_left_x(), 0.05, 1.5) * drive_speed
        drive_z = (
            -rescale_js(self.gamepad.get_right_x(), 0.1, exponential=2.0) * spin_rate
        )

        local_driving = self.gamepad.get_right_bumper_button()

        if local_driving:
            self.chassis.drive_robot(drive_x, drive_y, drive_z)
        else:
            # Field +X points away from the red driver station.
            if not is_red():
                drive_x = -drive_x
                drive_y = -drive_y
            self.chassis.drive_field(drive_x, drive_y, drive_z)

    @override
    def utility_periodic(self) -> None:
        allowed_to_drive = self.gamepad.get_right_bumper_button()

        if allowed_to_drive:
            # Set max speed
            max_speed = self.test_max_speed
            max_spin_rate = self.test_spin_rate

            if self.gamepad.get_face_left_button():
                drive_x = 0.75 * max_speed
                drive_y = 0.0
                drive_z = 0.0
            else:
                # Driving
                drive_x = -rescale_js(self.gamepad.get_left_y(), 0.05, 15) * max_speed
                drive_y = -rescale_js(self.gamepad.get_left_x(), 0.05, 15) * max_speed
                drive_z = (
                    -rescale_js(self.gamepad.get_right_x(), 0.1, exponential=20)
                    * max_spin_rate
                )

            self.chassis.drive_robot(drive_x, drive_y, drive_z)
        else:
            self.chassis.stop()

        if self.is_command_driving:
            direction = -1 if self.gamepad.get_left_stick_button() else 1

            if self.gamepad.get_face_left_button():
                self.chassis.drive_robot(self.test_x * direction, 0, 0)

            if self.gamepad.get_face_up_button():
                self.chassis.drive_robot(0, self.test_y * direction, 0)

            if self.gamepad.get_face_down_button():
                self.chassis.drive_robot(0, 0, self.test_omega * direction)

        self.chassis.execute()

    @magicbot.feedback
    def get_robot_voltage(self) -> float:
        return wpilib.RobotController.get_battery_voltage()

    @override
    def disabled_periodic(self) -> None:
        self.chassis.update_alliance()
        self.chassis.update_odometry()
