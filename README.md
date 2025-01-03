# Obstacle-avoidance-drone
Implementation of ROS2 on PX4 platform to detect Obstacles and avoid them using a 2d-lidar.
## Hardware used
- LD-06 lidar
- RPI-4
- Cube pilot -orange
- Holybro X500 V2
## Procedure and setup of companion computer
## Folder structure and Software setup
- Flash ubuntu 22.04 server version onto the RPi.
- Install and set up ROS2 humble base version.
- The following folder structure is important to avoid dependency issues.
- Setting up Micro-XRCE-DDS-Agent
  ```bash
  mkdir Obstacle_Avoidance
  cd Obstacle_Avoidance
  git clone https://github.com/eProsima/Micro-XRCE-DDS-Agent.git
  cd Micro-XRCE-DDS-Agent
  mkdir build
  cd build
  cmake ..
  make
  sudo make install
  sudo ldconfig /usr/local/lib/
- Setting up PX4 folder
  ```bash
  cd ~/Obstacle_Avoidance
  git clone https://github.com/PX4/PX4-Autopilot.git --recursive
  bash ./PX4-Autopilot/Tools/setup/ubuntu.sh
  cd PX4-Autopilot/
  make px4_sitl
  

  


- Check whether the client side of the uxrce DDS is turned on by typing the following command into the MAVlink console on QGC.If the MAVlink console responds with "service already in process, " your client is running successfully. (Ref: Companion computer setup PX4 document)
  ```bash
   uxrce_dds_client start -t serial -d /dev/ttyS3 -b 921600
  
- On the RPi terminal enter the following command to start the Uxrce agent
  ```bash
  uxrce_dds_client status
  sudo MicroXRCEAgent serial --dev /dev/serial0 -b 921600

- Now that the agent and client are running, you should see activity on the MAVLink console and the RPi terminal. You can view the available topics using the following command on the RPi:
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 topic list
 ## Parameters on QGC that needs to be changed
 - Change the following params on the QGC to establish communication between the Cube and companion computer
    ```bash
      MAV_1_CONFIG = TELEM2
      UXRCE_DDS_CFG = 0 (Disabled)
      SER_TEL2_BAUD = 57600
## Simulation setup FOR obstacle detection using 2D lidar.
- Open a new terminal and change to directory PX4 and execute the following command.
  ```bash
  make px4_sitl gz_x500_lidar_2d

![Screenshot from 2025-01-03 15-02-04](https://github.com/user-attachments/assets/ca7a81c3-8a99-4c86-9cb0-5b00440a3b5d)


- Open another terminal change the directory to the Micro XRCE directory and execute the following command.
  ```bash
  MicroXRCEAgent udp4 -p 8888

- Open Q-ground control and check that the connection between Gazebo sim and the QGC is established.
This can be confirmed when topics appear on the Micro xrce terminal or one can "ros2 topic list"
to check out the topics.
- Enable joystick input on QGC to control the drone.   


## git repositories and documents referred.
- ROS2 integration PX4 document
  - https://docs.px4.io/main/en/ros2/user_guide.html
- Companion computer setup PX4 document.
  - https://docs.px4.io/main/en/companion_computer/pixhawk_rpi.html
- LD-06 lidar ROS2 setup it repo
  - https://github.com/ldrobotSensorTeam/ldlidar_stl_ros?tab=readme-ov-file#Instructions
- Collision prevention setup and companion computer param setup
  - https://docs.px4.io/main/en/computer_vision/collision_prevention.html 
