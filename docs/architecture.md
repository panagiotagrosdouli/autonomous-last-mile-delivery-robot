# Architecture
RGB/RGB-D -> segmentation -> pixel labels and depth -> semantic obstacle point cloud -> optional Nav2 obstacle layer. LiDAR remains independent. Wheel odometry and IMU -> EKF diagnostic output; simulation Gazebo owns odom->base_link by default. SLAM Toolbox or AMCL owns map->odom, never both. Robot state publisher owns fixed and wheel transforms.
 
Command chain: Nav2 or teleop -> /cmd_vel_requested (Twist) -> safety gate -> /cmd_vel -> Gazebo. Do not run competing command publishers. Verify Nav2 remaps and Twist type for installed version before commanding movement. Safety checks scan and command arrival freshness, rejects reverse, limits speed. Does not guarantee braking distance or cover blind spots; hardware requires independent E-stop and validated control.

Camera publishes /camera/image, /camera/depth_image, /camera/camera_info. Inspect actual frame IDs and sensor topics using ros2 topic list and gz topic -l; correct bridge if needed. Project semantic obstacles only with aligned calibrated depth, matching timestamps, and optical TF. Treat uncertain and unseen areas conservatively. Crosswalk detection is not permission to cross.
