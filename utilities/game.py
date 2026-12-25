"""Descriptions of the field and match state.

Poses use the WPILib 2027 field coordinate system: the origin is the centre of
the field, with +X towards the blue alliance wall and +Y to the left when
facing +X.
"""

import wpilib
from wpimath import Pose2d, Rotation2d, Translation2d


# TODO update this: this assumes the field is mirrored.
def field_flip_pose2d(p: Pose2d) -> Pose2d:
    return Pose2d(
        field_flip_translation2d(p.translation()),
        field_flip_rotation2d(p.rotation()),
    )


def field_flip_rotation2d(r: Rotation2d) -> Rotation2d:
    return Rotation2d(-r.cos(), r.sin())


def field_flip_translation2d(t: Translation2d) -> Translation2d:
    return Translation2d(-t.x, t.y)


# This will default to the blue alliance if a proper link to the driver station has not yet been established
def is_red() -> bool:
    return wpilib.MatchState.get_alliance() == wpilib.Alliance.RED
