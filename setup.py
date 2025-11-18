from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'sensor_fusion_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Shalini Agrawal',
    maintainer_email='agrawal.shal@northeastern.edu',
    description='A ROS2 package for fusing IMU and depth sensor data to estimate vertical velocity',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'fused_data = sensor_fusion_pkg.fused_data:main'
        ],
    },
)
