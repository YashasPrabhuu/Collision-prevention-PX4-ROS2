import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
import serial
import time

class UltrasonicNode(Node):
    def __init__(self):
        super().__init__('ultrasonic_node')

        # --- Parameters ---
        self.declare_parameter('port', '/dev/ttyACM0')
        self.declare_parameter('baudrate', 9600)
        self.declare_parameter('frame_id', 'ultrasonic_link')

        port = self.get_parameter('port').value
        baud = self.get_parameter('baudrate').value

        # --- Serial Setup ---
        try:
            self.ser = serial.Serial(port, baud, timeout=1)
            time.sleep(2)  # allow serial to stabilize
            self.get_logger().info(f"Connected to {port} at {baud} baud.")
        except serial.SerialException as e:
            self.get_logger().error(f"Serial connection failed: {e}")
            raise

        # --- Publisher ---
        self.publisher_ = self.create_publisher(Range, 'ultrasonic/distance', 10)

        # --- Timer for reading sensor ---
        self.timer = self.create_timer(0.1, self.read_sensor)  # 10Hz

    def read_sensor(self):
        try:
            line = self.ser.readline().decode('utf-8').strip()
            if not line:
                return

            distance = float(line)  # expecting the sensor sends cm or mm
            self.publish_range(distance)

        except ValueError:
            self.get_logger().warn(f"Invalid data: {line}")
        except serial.SerialException as e:
            self.get_logger().error(f"Serial error: {e}")

    def publish_range(self, distance_cm):
        msg = Range()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.get_parameter('frame_id').value
        msg.radiation_type = Range.ULTRASOUND
        msg.field_of_view = 0.5  # radians, adjust for your sensor
        msg.min_range = 0.02     # 2cm
        msg.max_range = 4.0      # 4m
        msg.range = distance_cm  
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = UltrasonicNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()