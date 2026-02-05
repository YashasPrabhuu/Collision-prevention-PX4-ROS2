from setuptools import find_packages, setup

package_name = 'px4_lidarmsg_publisher'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='nightfury',
    maintainer_email='yt-235840@hs-weingarten.de',
    description='Publishing lidar msgs to px4 msgs',
    license='Apache-2.0',
    # tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'lidar_px4msg = px4_lidarmsg_publisher.lidar_msg_pub:main',
            'lidar_pub_2 = px4_lidarmsg_publisher.Lidar_custom:main',
            'Lidar_trouble = px4_lidarmsg_publisher.lidar_raw:main',
            'lidardata = px4_lidarmsg_publisher.lidar_data:main'
        ],
    },
)