import os
import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from datetime import datetime


class CameraViewerNode(Node):
    def __init__(self):
        super().__init__('camera_viewer')

        # Declare parameters
        self.declare_parameter('image_topic', '/image_raw')
        self.declare_parameter('save_directory', '~/images')

        # Retrieve parameters
        image_topic = self.get_parameter('image_topic').get_parameter_value().string_value
        save_dir = self.get_parameter('save_directory').get_parameter_value().string_value
        self.save_directory = os.path.expanduser(save_dir)

        # Create save directory if it doesn't exist
        os.makedirs(self.save_directory, exist_ok=True)

        # OpenCV bridge and frame cache
        self.bridge = CvBridge()
        self.latest_frame = None

        # Subscriber
        self.subscription = self.create_subscription(
            Image,
            image_topic,
            self.image_callback,
            10
        )

        # 30 Hz display / input timer
        self.timer = self.create_timer(1.0 / 30.0, self.timer_callback)

        self.get_logger().info(
            f'\n'
            f'  Camera Viewer started\n'
            f'  Subscribed topic : {image_topic}\n'
            f'  Save directory   : {self.save_directory}\n'
            f'  Key bindings     : [s] save frame   [q] quit'
        )

    # ------------------------------------------------------------------
    def image_callback(self, msg: Image):
        """Convert incoming ROS Image to BGR8 OpenCV frame and cache it."""
        try:
            self.latest_frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'cv_bridge conversion error: {e}')

    # ------------------------------------------------------------------
    def timer_callback(self):
        """Display the latest frame and handle keyboard input at 30 Hz."""
        if self.latest_frame is None:
            return

        cv2.imshow('Camera Viewer', self.latest_frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            self._save_frame()
        elif key == ord('q'):
            self.get_logger().info('Quit key pressed — shutting down.')
            cv2.destroyAllWindows()
            rclpy.shutdown()

    # ------------------------------------------------------------------
    def _save_frame(self):
        """Save the current frame as a timestamped JPEG."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]  # trim µs → ms
        filename = f'capture_{timestamp}.jpg'
        filepath = os.path.join(self.save_directory, filename)
        cv2.imwrite(filepath, self.latest_frame)
        self.get_logger().info(f'Frame saved: {filepath}')


# ----------------------------------------------------------------------
def main(args=None):
    rclpy.init(args=args)
    node = CameraViewerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()


if __name__ == '__main__':
    main()
