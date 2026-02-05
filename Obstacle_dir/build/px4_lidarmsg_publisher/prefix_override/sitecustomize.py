import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/nightfury/obstacle_avoidance/Collision-prevention-PX4-ROS2/Obstacle_dir/install/px4_lidarmsg_publisher'
