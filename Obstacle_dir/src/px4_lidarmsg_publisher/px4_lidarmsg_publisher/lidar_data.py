import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile
from px4_msgs.msg import ObstacleDistance
import math

class lidarPublisher(Node):
    def __init__(self):
        super().__init__('Lidar_publisher')
        qos_profile = QoSProfile(depth=10)
        self.publisher_ = self.create_publisher(ObstacleDistance, '/fmu/in/obstacle_distance', 10)
        self.timer = self.create_timer(0.1, self.lidar_callback)
        self.subscription_ = self.create_subscription(LaserScan, '/scan', self.scan_data, qos_profile)
        self.Laser_data_filter = []
        self.window_size = 5
        

    def scan_data(self, msg):
        if msg.ranges:
            self.scan_data = msg.ranges
            self.get_logger().info(f'scandata:{len(self.scan_data)}')
            for i in range(len(self.scan_data)):
                if math.isnan(self.scan_data[i]): 
                    self.scan_data[i] = 12  # max range of the lidar in meters

            # self.get_logger().info(f'scandataafternan:{self.scan_data}')
            # self.Laser_data_filter = self.Laser_data_filter[:455]
            self.get_logger().info(f'scandatacappedto455:{len(self.Laser_data_filter)}')
            self.Laser_data_filter = [int(value * 100) for value in  self.scan_data]  # Convert to cm and to int
            self.remove_data = self.process_data(self.Laser_data_filter)
            # self.get_logger().info(f'lidardata:{len(self.remove_data)}')

         
        else:
            self.get_logger().warning('Data not received on /scan topic.')

    def process_data(self,lst):
        num_to_remove = 23
        lst = lst[:455]
        step = len(lst) // num_to_remove  # Compute step size for removal
        data_after_removal=[val for i, val in enumerate(lst) if (i + 1) % step != 0]
        self.get_logger().info(f'length after rmoval 23 points=432:{len(data_after_removal)}')
        reseized_value = []
        for i in range(0,len(data_after_removal),6):
            value = data_after_removal[i:i+6]
            min_value = min(value)
            reseized_value.append(min_value)
            
        return reseized_value           

    
    def lidar_callback(self):
        if len(self.Laser_data_filter) > 0: 
            msg = ObstacleDistance()
            msg.timestamp = (self.get_clock().now().to_msg().sec * 1000000) + (self.get_clock().now().to_msg().nanosec // 1000)
            msg.frame = 12
            msg.sensor_type = 0
            msg.increment = 5.0
            msg.min_distance = 0
            msg.max_distance = 2500
            msg.angle_offset = 0.0
            msg.distances = self.remove_data

            self.get_logger().info(f'Distance measured: {msg.distances}')
            self.publisher_.publish(msg)
        else:
            self.get_logger().warning('No laser data received yet; skipping publish.')


def main(args=None):
    rclpy.init(args=args)
    node = lidarPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
