import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/abdelghafor/ros2_ws/install/smart_wheelchair_navigation'
