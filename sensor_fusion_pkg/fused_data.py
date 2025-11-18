#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_msgs.msg import Float32
from collections import deque
import numpy as np

class FusedDataNode(Node):

    def __init__(self):
        super().__init__('fused_data')
        
        # Parameters
        self.declare_parameter('window_size', 5)
        self.declare_parameter('publish_rate', 20.0)
        
        self.window_size = self.get_parameter('window_size').value
        self.publish_rate = self.get_parameter('publish_rate').value
        
        # Subscribers
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )
        
        self.depth_sub = self.create_subscription(
            Float32,
            '/depth',
            self.depth_callback,
            10
        )
        
        # Publisher
        self.velocity_pub = self.create_publisher(
            Float32,
            '/vertical_velocity',
            10
        )
        
        # Data storage for velocity estimation
        self.depth_history = deque(maxlen=self.window_size)
        self.time_history = deque(maxlen=self.window_size)
        
        # Latest IMU data (for future fusion enhancements)
        self.latest_imu = None
        
        # Current velocity estimate
        self.current_velocity = 0.0
        
        # Timer for publishing at fixed rate
        self.timer = self.create_timer(
            1.0 / self.publish_rate,
            self.publish_velocity
        )
        
        self.get_logger().info(
            f'Sensor Fusion Node initialized with window_size={self.window_size}, '
            f'publish_rate={self.publish_rate} Hz'
        )

    def imu_callback(self, msg):
        self.latest_imu = msg
        
    def depth_callback(self, msg):
        current_time = self.get_clock().now()
        
        # Store depth and timestamp
        self.depth_history.append(msg.data)
        self.time_history.append(current_time)
        
        # Estimate velocity if we have enough data points
        if len(self.depth_history) >= 2:
            self.current_velocity = self.estimate_velocity()
            
    def estimate_velocity(self):
        if len(self.depth_history) < 2:
            return 0.0
        
        # Calculate velocity using linear regression for smoothing
        depths = np.array(self.depth_history)
        times = np.array([
            t.nanoseconds / 1e9 for t in self.time_history
        ])
        
        # Normalize times to start at zero
        times = times - times[0]
        
        # Linear least squares fit: depth = a*t + b
        # Velocity is the slope (a), but with inverted sign
        # (decreasing depth = upward motion = positive velocity)
        if len(times) > 1 and times[-1] > times[0]:
            slope = np.polyfit(times, depths, 1)[0]
            velocity = -slope  # Invert sign for intuitive direction
        else:
            # Fallback to simple difference
            dt = times[-1] - times[0]
            if dt > 0:
                velocity = -(depths[-1] - depths[0]) / dt
            else:
                velocity = 0.0
                
        return velocity
    
    def publish_velocity(self):
        msg = Float32()
        msg.data = float(self.current_velocity)
        self.velocity_pub.publish(msg)
        
        self.get_logger().debug(
            f'Published velocity: {self.current_velocity:.3f} m/s'
        )


def main(args=None):
    rclpy.init(args=args)
    
    node = FusedDataNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
        
if __name__ == '__main__':
    main()
