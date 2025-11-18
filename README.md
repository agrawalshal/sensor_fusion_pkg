# Sensor Fusion Package

A ROS2 package that fuses IMU and depth sensor data to estimate vertical velocity in real-time.

## Overview

This package implements a sensor fusion node (`fused_data`) that:
- Subscribes to `/imu/data` (sensor_msgs/Imu) and `/depth` (std_msgs/Float32)
- Estimates vertical velocity using depth measurements over time with windowed linear regression
- Publishes results to `/vertical_velocity` (std_msgs/Float32) at a configurable rate

## System Requirements

- **ROS2**: Humble or later
- **Python**: 3.8+
- **Dependencies**: NumPy
- **Docker**: For containerized deployment

## Package Structure
```
sensor_fusion_pkg/
├── sensor_fusion_pkg/
│   ├── __init__.py
│   └── fused_data.py              # Main sensor fusion node
├── launch/
│   └── sensor_fusion.launch.py    # Launch configuration
├── resource/
│   └── sensor_fusion_pkg          # Package marker file
├── docker/
│   └── ros_entrypoint.sh          # Docker entrypoint script
├── test/                          # Test files
├── package.xml                    # Package manifest
├── setup.py                       # Python setup configuration
├── setup.cfg                      # Setup config
├── Dockerfile                     # Container definition
└── README.md                      # This file
```

---

## Building and Running (Native)

### 1. Clone and Build
```bash
# Navigate to your ROS2 workspace
cd ~/ros2_ws/src

# Clone the repository
git clone https://github.com/agrawalshal/sensor_fusion_pkg.git

# Install dependencies
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y

# Build the package
colcon build --packages-select sensor_fusion_pkg

# Source the workspace
source install/setup.bash
```

### 2. Run the Node

**Using the launch file (recommended):**
```bash
ros2 launch sensor_fusion_pkg sensor_fusion.launch.py
```

**Running the node directly:**
```bash
ros2 run sensor_fusion_pkg fused_data
```

**With custom parameters:**
```bash
ros2 run sensor_fusion_pkg fused_data --ros-args -p window_size:=10 -p publish_rate:=30.0
```

---

## Docker Deployment

### Building the Docker Image

From the package root directory:
```bash
cd ~/ros2_ws/src/sensor_fusion_pkg
docker build -t sensor_fusion:latest .
```

This will:
- Install all dependencies (Python, NumPy)
- Build the ROS2 package
- Set up the environment for running the node

### Running the Container

**Basic execution (launches node automatically):**
```bash
docker run --rm -it --network host sensor_fusion:latest
```

**Interactive shell (for debugging):**
```bash
docker run --rm -it --network host sensor_fusion:latest bash

# Inside container:
ros2 run sensor_fusion_pkg fused_data
# or
ros2 launch sensor_fusion_pkg sensor_fusion.launch.py
```

**With custom parameters:**
```bash
docker run --rm -it --network host sensor_fusion:latest \
  ros2 run sensor_fusion_pkg fused_data \
  --ros-args -p window_size:=10 -p publish_rate:=30.0
```

**Note:** The `--network host` flag is required for ROS2 communication between the container and host.

---

## Configuration

### Node Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `window_size` | int | 5 | Number of depth measurements used for velocity estimation |
| `publish_rate` | float | 20.0 | Frequency (Hz) at which velocity estimates are published |

### Setting Parameters

**Via launch file:**  
Edit `launch/sensor_fusion.launch.py` and modify the parameters dictionary.

**Via command line:**
```bash
ros2 run sensor_fusion_pkg fused_data --ros-args -p window_size:=10 -p publish_rate:=30.0
```

---

## Topics

### Subscribed Topics

- **`/imu/data`** (sensor_msgs/Imu)
  - IMU measurements including linear acceleration and angular velocity
  - Currently stored for future fusion enhancements (complementary filtering, Kalman filtering)

- **`/depth`** (std_msgs/Float32)
  - Depth measurements in meters
  - Used for velocity estimation via temporal differentiation

### Published Topics

- **`/vertical_velocity`** (std_msgs/Float32)
  - Estimated vertical velocity in m/s
  - **Positive values**: Upward motion (decreasing depth)
  - **Negative values**: Downward motion (increasing depth)
  - Published at the configured `publish_rate` (default: 20 Hz)

---

## Algorithm Details

### Velocity Estimation Approach

The node uses a **windowed linear regression** method:

1. Maintains a sliding window of the last N depth measurements with timestamps
2. Fits a linear model: `depth = slope × time + intercept`
3. Velocity is computed as `-slope` (negative sign for intuitive direction)
4. Window size balances noise reduction vs. responsiveness

**Mathematical Formula:**
```
velocity = -(depth_new - depth_old) / (time_new - time_old)
```

Using linear regression over multiple points instead of simple differences provides:
- Better noise reduction through temporal averaging
- More robust estimates with noisy sensors
- Computational efficiency (O(n) complexity)

**Future Enhancements:**
- Integrate IMU acceleration data for complementary filtering
- Implement Extended Kalman Filter (EKF) for optimal sensor fusion
- Add outlier detection and rejection for depth measurements
- Adaptive window sizing based on motion characteristics

---

## Testing

### Basic Functionality Test

**Terminal 1 - Start the node:**
```bash
ros2 launch sensor_fusion_pkg sensor_fusion.launch.py
```

**Terminal 2 - Publish test depth data:**
```bash
ros2 topic pub /depth std_msgs/Float32 "data: 1.0" --rate 10
```

**Terminal 3 - Monitor velocity output:**
```bash
ros2 topic echo /vertical_velocity
```

You should see velocity values being published at 20 Hz.

### Docker Testing
```bash
# Terminal 1 - Run container
docker run --rm -it --network host sensor_fusion:latest

# Terminal 2 - Publish test data
ros2 topic pub /depth std_msgs/Float32 "data: 1.0" --rate 10

# Terminal 3 - Monitor output
ros2 topic echo /vertical_velocity
```

## Verification Commands

### Check Package Installation
```bash
# List packages
ros2 pkg list | grep sensor_fusion

# List executables
ros2 pkg executables sensor_fusion_pkg

# Get package info
ros2 pkg prefix sensor_fusion_pkg
```

### Check Node Status
```bash
# List active nodes
ros2 node list

# Get node info
ros2 node info /fused_data

# Check parameters
ros2 param list /fused_data
ros2 param get /fused_data window_size
ros2 param get /fused_data publish_rate
```

### Check Topics
```bash
# List all topics
ros2 topic list

# Get topic info
ros2 topic info /vertical_velocity
ros2 topic info /depth
ros2 topic info /imu/data

# Check message types
ros2 topic type /vertical_velocity
ros2 topic type /depth

# Monitor publishing rate
ros2 topic hz /vertical_velocity

# Echo topic data
ros2 topic echo /vertical_velocity
```

---

## Troubleshooting

### Build Errors

**Issue:** Package fails to build

**Solution:**
```bash
# Install missing dependencies
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y

# Clean build
rm -rf build install log
colcon build --packages-select sensor_fusion_pkg

# Check for Python syntax errors
python3 -m py_compile src/sensor_fusion_pkg/sensor_fusion_pkg/fused_data.py
```

### Node Not Receiving Data

**Issue:** Node runs but doesn't receive depth messages

**Solution:**
```bash
# Check if topics exist
ros2 topic list

# Check if anyone is publishing
ros2 topic info /depth

# Verify message types match
ros2 topic type /depth
# Should output: std_msgs/msg/Float32

# Check ROS domain ID matches
echo $ROS_DOMAIN_ID
```

### Docker Networking Issues

**Issue:** Container can't communicate with host

**Solution:**
```bash
# Use host network mode
docker run --rm -it --network host sensor_fusion:latest

# Set matching domain ID on host
export ROS_DOMAIN_ID=0

# Restart ROS daemon
ros2 daemon stop
ros2 daemon start
```

**Issue:** `ros2 node list` doesn't show node from host (when using Docker)

**Explanation:** This is a known ROS2 + Docker discovery limitation due to DDS multicast discovery. The node is still fully functional.

**Verification:**
```bash
# Check topics exist (this works)
ros2 topic list

# Check if node is publishing (this works)
ros2 topic info /vertical_velocity
# Output should show: Publisher count: 1

# Test functionality (this works)
ros2 topic echo /vertical_velocity

# Check node list inside container (this works)
docker run --rm -it --network host sensor_fusion:latest bash
ros2 node list  # Shows /fused_data inside container
```

### No Velocity Output

**Issue:** Node runs but `/vertical_velocity` shows no data

**Solution:**
```bash
# Ensure depth is being published
ros2 topic echo /depth

# Check if node is receiving data (look at container logs)
docker logs <container_id>

# Publish changing depth values (node needs at least 2 measurements)
for i in 1 2 3 4 5; do
  ros2 topic pub /depth std_msgs/Float32 "data: $i.0" --once
  sleep 0.5
done

# Check velocity while publishing
ros2 topic echo /vertical_velocity
```

### Python Import Errors

**Issue:** `ImportError: No module named 'numpy'`

**Solution:**
```bash
# Install NumPy
pip3 install numpy

# Or via apt (recommended for ROS)
sudo apt install python3-numpy

# For Docker, rebuild the image
docker build --no-cache -t sensor_fusion:latest .
```

---

## Development

### Code Style

The code follows:
- **PEP 8** style guidelines for Python
- **Google-style** docstrings for all functions and classes
- Type hints where applicable
- Comprehensive inline comments

### Linting and Testing
```bash
# Run linters
ament_flake8 sensor_fusion_pkg/
ament_pep257 sensor_fusion_pkg/

# Run tests
cd ~/ros2_ws
colcon test --packages-select sensor_fusion_pkg
colcon test-result --verbose
```

### Modifying the Node

After making changes to the code:
```bash
# Rebuild the package
cd ~/ros2_ws
colcon build --packages-select sensor_fusion_pkg
source install/setup.bash

# Test natively first
ros2 run sensor_fusion_pkg fused_data

# Once confirmed working, rebuild Docker
cd ~/ros2_ws/src/sensor_fusion_pkg
docker build -t sensor_fusion:latest .
```

---

## License

Apache-2.0

---

## Authors

- Shalini Agrawal

---

## Acknowledgments

- Built with ROS2 Humble
- Uses standard ROS2 `sensor_msgs` and `std_msgs` packages
- NumPy for numerical computations

---

## Additional Resources

- [ROS2 Documentation](https://docs.ros.org/)
- [sensor_msgs Package](https://github.com/ros2/common_interfaces/tree/rolling/sensor_msgs)
- [Docker Documentation](https://docs.docker.com/)
- [ROS2 + Docker Best Practices](https://docs.ros.org/en/humble/How-To-Guides/Run-2-nodes-in-single-or-separate-docker-containers.html)
