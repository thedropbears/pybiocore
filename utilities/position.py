import math

from wpimath import Pose2d

from utilities.game import field_flip_pose2d


# TODO update with new game info
class TeamPoses:
    BLUE_TEST_POSE = Pose2d(5.82, -1.47, math.pi)
    RED_TEST_POSE = field_flip_pose2d(BLUE_TEST_POSE)
    BLUE_PODIUM = Pose2d(5.28, -0.05, 0)
    RED_PODIUM = field_flip_pose2d(BLUE_PODIUM)
