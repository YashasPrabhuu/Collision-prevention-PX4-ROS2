import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile
from px4_msgs.msg import ObstacleDistance
import math

class lidarPublisher(Node):
    def __init__(self):
        super().__init__('Lidar_publisher')
        # Subscription to /detections topic
        qos_profile = QoSProfile(depth=10)
        #Defining publisher for publishing lidar data
        self.publisher_ = self.create_publisher(ObstacleDistance, '/fmu/in/obstacle_distance', 10)
        #Defining callback timer to callback publisher method
        self.timer = self.create_timer(0.01,self.lidar_callback)
        #Defining subscriber to subscribe incoming scan data from LD-06 lidar
        self.subscription_ = self.create_subscription(LaserScan,'/scan',self.scan_data,qos_profile)

        #Empty array to store laser values at every 5 degrees increment
        self.Laser_data_filter = []

    def scan_data(self,msg):
        if msg.ranges:
            scan_data = msg.ranges
            self.Laser_data_filter = [scan_data[i] for i in range(0, len(scan_data), 6)]
            for i in range(len(self.Laser_data_filter)):
                if math.isnan(self.Laser_data_filter[i]): 
                    self.Laser_data_filter[i] = 25 #max range of the lidar in meters
            
            self.Laser_data_filter = self.Laser_data_filter[:72]
            self.Laser_data_filter = [int(value*100) for value in self.Laser_data_filter] #Converting into cms
        else:
            self.get_logger().warning('data not received on /scan topic.')

                
        #self.get_logger().info(f'Scan data from laser:{len(self.Laser_data_filter)}')
        #self.get_logger().info(f'filtered Scan data from laser:{(self.Laser_data_filter)}')
    
    #Implementing filter to filter out the lidar data points which are outbound
    def MVG_filter(self):

    
    def lidar_callback(self):
        if self.Laser_data_filter: 
            msg = ObstacleDistance()
            msg.timestamp = (self.get_clock().now().to_msg().sec * 1000000) + (self.get_clock().now().to_msg().nanosec // 1000)# Convert to microseconds
            msg.frame = 12
            msg.sensor_type = 0
            msg.increment = 5.0
            msg.min_distance = 0
            msg.max_distance = 2500
            msg.angle_offset = 0.0
            msg.distances = (self.Laser_data_filter)

            self.get_logger().info(f'Distance measured:{msg.distances}')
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

