import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
from std_msgs.msg import Int32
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

        # --- Publishers ---
        self.ultrasonic_pub = self.create_publisher(Range, 'ultrasonic/distance', 10)
        self.throttle_pub = self.create_publisher(Int32, 'ultrasonic/throttle', 10)

        # --- Timer for reading sensor ---
        self.timer = self.create_timer(0.1, self.read_sensor)  # 10Hz

    def read_sensor(self):
        try:
            line = self.ser.readline().decode('utf-8').strip()
            if not line:
                return

            # Example: "3389.6"
            throttle_str = line[:2]     # first 2 characters
            distance_str = line[2:]     # rest of the string

            try:
                throttle = int(throttle_str)
                distance = float(distance_str)
            except ValueError:
                self.get_logger().warn(f"Invalid data format: {line}")
                return

            # Log both values
            self.get_logger().info(f"Throttle: {throttle}, Distance: {distance} cm")

            # Publish throttle
            throttle_msg = Int32()
            throttle_msg.data = throttle
            self.throttle_pub.publish(throttle_msg)

            # Publish distance
            self.publish_range(distance,throttle)

        except serial.SerialException as e:
            self.get_logger().error(f"Serial error: {e}")

    def publish_range(self, distance_cm,throttle):
            msg = Range()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = f"{self.get_parameter('frame_id').value}_throttle_{throttle}"
            msg.radiation_type = Range.ULTRASOUND
            msg.field_of_view = 0.5
            msg.min_range = 0.02
            msg.max_range = 400.0
            msg.range = distance_cm
            self.ultrasonic_pub.publish(msg)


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
