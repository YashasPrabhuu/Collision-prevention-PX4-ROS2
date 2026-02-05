import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32  # <--- Changed to single integer type
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile
import math

class LidarPublisher(Node):
    def __init__(self):
        super().__init__('lidar_publisher')
        qos_profile = QoSProfile(depth=10)
        
        # 1. Change publisher to Int32 (Single number)
        self.publisher_ = self.create_publisher(Int32, 'lidar_single_val', 10)
        
        self.subscription_ = self.create_subscription(
            LaserScan, 
            '/scan', 
            self.scan_callback, 
            qos_profile
        )

    def scan_callback(self, msg):
        if not msg.ranges:
            return

        # 2. Pick the index you want (e.g., Center of the scan)
        # LaserScan usually goes from Right to Left. 
        # The middle index is usually "Straight Ahead".
        mid_index = len(msg.ranges) // 2
        
        raw_val = msg.ranges[mid_index]

        # 3. Handle NaN / Infinity for this single value
        if math.isnan(raw_val) or raw_val == float('inf'):
            processed_val = 1200 # Max range in cm
        else:
            processed_val = int(raw_val * 100) # Convert to cm

        # 4. Create and publish the single integer message
        new_msg = Int32()
        new_msg.data = processed_val 
        
        self.publisher_.publish(new_msg)
        
        self.get_logger().info(f'Published single value: {new_msg.data}')

def main(args=None):
    rclpy.init(args=args)
    node = LidarPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()