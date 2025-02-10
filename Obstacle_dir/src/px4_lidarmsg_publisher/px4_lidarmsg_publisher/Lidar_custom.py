import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile
from px4_msgs.msg import ObstacleDistance
import math

from scipy.ndimage import median_filter
import numpy as np

class lidarPublisher(Node):
    def __init__(self):
        super().__init__('Lidar_publisher')
        qos_profile = QoSProfile(depth=10)
        # self.publisher_ = self.create_publisher(ObstacleDistance, '/fmu/in/obstacle_distance', 10)
        # self.timer = self.create_timer(0.1, self.lidar_callback)
        self.subscription_ = self.create_subscription(LaserScan, '/scan', self.scan_data, qos_profile)
        self.Laser_data_filter = []
        self.window_size = 9
          # Define window size for moving average filter

    def scan_data(self, msg):
        if msg.ranges:
            scan_data = msg.ranges
            self.Laser_data_filter = [scan_data[i] for i in range(0, len(scan_data), 6)]
            for i in range(len(self.Laser_data_filter)):
                if math.isnan(self.Laser_data_filter[i]): 
                    self.Laser_data_filter[i] = 25  # max range of the lidar in meters
            
            self.Laser_data_filter = self.Laser_data_filter[:72]
            self.Laser_data_filter = [int(value * 100) for value in self.Laser_data_filter]  # Convert to cm
            
            # Apply moving average filter
            # self.Laser_data_filter = self.MVG_filter(self.Laser_data_filter)
            self.Laser_data_filter = self.median_filter_skimage(self.Laser_data_filter)
        else:
            self.get_logger().warning('Data not received on /scan topic.')

    # def MVG_filter(self, data):
    #     if len(data) < self.window_size:
    #         return None # Return original data if not enough points for averaging
        
    #     filtered_data = []
    #     for i in range(len(data)):
    #         start = max(0, i - self.window_size // 2)
    #         end = min(len(data), i + self.window_size // 2 + 1)
    #         filtered_data.append(int(sum(data[start:end]) / (end - start)))
            
    #     if len(filtered_data) == 72:
    #         # self.get_logger().info(f'Distance measured: {filtered_data}')
    #         return filtered_data
            

    #     else: 
    #         return None
            
    def median_filter_skimage(self,data):
    
          # Ensure the data is a numpy array
        data = np.array(data)
        if data.size < self.window_size:
            return data 
    # Apply the median filter (selem as a 1D array of ones)
        filtered_data = median_filter(data, size=self.window_size)
        self.get_logger().info(f'Distance measured: {filtered_data}')

        return filtered_data

                    

    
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
            msg.distances = self.Laser_data_filter

            # self.get_logger().info(f'Distance measured: {msg.distances}')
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
