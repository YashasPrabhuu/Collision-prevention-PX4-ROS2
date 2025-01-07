import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from px4_msgs.msg import ObstacleDistance


class LaserScanToObstacleDistanceNode(Node):
    def __init__(self):
        super().__init__('laserscan_to_obstacle_distance_node')

        qos = rclpy.qos.QoSProfile(depth=20)
        qos.reliability = rclpy.qos.QoSReliabilityPolicy.BEST_EFFORT

        self.publisher_ = self.create_publisher(ObstacleDistance, '/fmu/in/obstacle_distance', qos)
        self.subscription_ = self.create_subscription(LaserScan,'/scan',self.listener_callback,qos)

    def listener_callback(self, msg: LaserScan):
        obstacle_distance = self.laserscan_to_obstacle_distance(msg)
        self.publisher_.publish(obstacle_distance)

    def laserscan_to_obstacle_distance(self, scan: LaserScan) -> ObstacleDistance:
        obstacle_distance = ObstacleDistance()
        obstacle_distance.timestamp = (
            scan.header.stamp.sec * 1000000 + scan.header.stamp.nanosec // 1000
        )  # Convert to microseconds
        obstacle_distance.frame = 12  # MAV_FRAME_BASE_LINK
        obstacle_distance.sensor_type = 0  # Generic laser sensor
        obstacle_distance.increment = 5.0  # Set a default increment
        obstacle_distance.min_distance = int(scan.range_min * 100)  # Convert to centimeters
        obstacle_distance.max_distance = int(scan.range_max * 100)  # Convert to centimeters
        obstacle_distance.angle_offset = 0.0  # Assuming the lidar is mounted in the front

        # Initialize distances with zeros
        distances = [0] * 72

        # Fill distances array with valid data from the scan
        for i in range(min(len(scan.ranges), 72)):
            if scan.range_min <= scan.ranges[i] <= scan.range_max:
                distances[i] = max(
                    min(int(scan.ranges[i] * 100), obstacle_distance.max_distance),
                    obstacle_distance.min_distance
                )

        # Ensure all distances are unsigned integers in [0, 65535]
        obstacle_distance.distances = [min(max(0, d), 65535) for d in distances]

        self.get_logger().info(
            f'Total length of the final array with distances: {len(obstacle_distance.distances)}'
        )

        return obstacle_distance


def main(args=None):
    rclpy.init(args=args)
    node = LaserScanToObstacleDistanceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
