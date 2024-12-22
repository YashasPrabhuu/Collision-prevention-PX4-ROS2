#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from px4_msgs.msg import ObstacleDistance
from sensor_msgs.msg import LaserScan
import numpy as np


class LidarMessage(Node):
    def __init__(self):
        super().__init__('Lidar_sensor_msg_to_px4_msg')

        # Configure QoS profile for publishing and subscribing
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Create publisher
        self.lidar_publisher = self.create_publisher(
            ObstacleDistance, '/fmu/in/Obstacle_avoidance', qos_profile
        )

        # Create subscriber
        self.LD_06_lidar = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, qos_profile
        )

        # Sensor configuration constants
        self.min_distance = 100  # Minimum distance in cm
        self.max_distance = 1200  # Maximum distance in cm
        self.angle_increment = 0.79  # Angular resolution in degrees of the lidar
        self.increment = 5.0  # Desired angular increment in the reduced data
        self.angle_offset = 0.0
        self.MAV_FRAME_BODY_FRD = 12
        self.MAV_DISTANCE_SENSOR_LASER = 0

    def scan_callback(self, msg: LaserScan):
        """
        Callback for processing incoming LaserScan messages.
        """
        self.scandata = msg.ranges  # Assuming ranges is a list of distances in meters
        self.publish_lidar_sensor_msg()

    def data_reducing(self, scandata):
        """
        Reduces lidar data from original size to 72 elements by selecting ranges
        at 5° increments.
        """
        # Desired angles for the reduced data
        desired_angles = np.arange(0, 360, 5)  # Target angles at 5° increments
        indices = (desired_angles / self.angle_increment).astype(int)  # Calculate indices

        # Ensure indices are within the bounds of scandata
        indices = np.clip(indices, 0, len(scandata) - 1)

        # Select distances corresponding to the desired indices
        reduced_data = [scandata[i] for i in indices]

        # Replace invalid or out-of-range values with max_distance
        reduced_data = [
            int(distance * 100) if self.min_distance <= distance * 100 <= self.max_distance else 0
            for distance in reduced_data
        ]

        return reduced_data

    def publish_lidar_sensor_msg(self):
        """
        Publishes the processed lidar data as an ObstacleDistance message.
        """
        if not hasattr(self, 'scandata') or not self.scandata:
            return  # Skip if no data is available

        # Reduce the data to 72 elements
        reduced_distances = self.data_reducing(self.scandata)

        # Initialize the ObstacleDistance message
        msg = ObstacleDistance()
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        msg.frame = self.MAV_FRAME_BODY_FRD
        msg.sensor_type = self.MAV_DISTANCE_SENSOR_LASER
        msg.distances = reduced_distances
        msg.increment = self.increment
        msg.min_distance = self.min_distance
        msg.max_distance = self.max_distance
        msg.angle_offset = self.angle_offset

        # Publish the message
        self.lidar_publisher.publish(msg)


def main(args=None):
    """
    Entry point for the ROS2 node.
    """
    rclpy.init(args=args)
    lidar_message_node = LidarMessage()

    print("Publishing laser scan messages onto the ObstacleDistance topic...")
    try:
        rclpy.spin(lidar_message_node)
    except KeyboardInterrupt:
        print("Node interrupted.")
    finally:
        lidar_message_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()