INPUT_AXES = {
    "/input/Vertical": {"name": "前后移动", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
    "/input/Horizontal": {"name": "左右移动", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
    "/input/LookHorizontal": {"name": "水平视角", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
    "/input/MoveHoldFB": {"name": "持物前后", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
    "/input/SpinHoldCwCcw": {"name": "持物旋转", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
    "/input/SpinHoldUD": {"name": "持物上下", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
    "/input/SpinHoldLR": {"name": "持物左右", "type": "float", "range": (-1.0, 1.0), "default": 0.0},
}

INPUT_BUTTONS = {
    "/input/Jump": {"name": "跳跃", "type": "int", "mode": "Desktop/VR"},
    "/input/Run": {"name": "跑步", "type": "int", "mode": "Desktop/VR"},
    "/input/LookLeft": {"name": "向左看", "type": "int", "mode": "Desktop"},
    "/input/LookRight": {"name": "向右看", "type": "int", "mode": "Desktop"},
    "/input/ComfortLeft": {"name": "左快转", "type": "int", "mode": "VR"},
    "/input/ComfortRight": {"name": "右快转", "type": "int", "mode": "VR"},
    "/input/GrabRight": {"name": "右手抓取", "type": "int", "mode": "VR"},
    "/input/GrabLeft": {"name": "左手抓取", "type": "int", "mode": "VR"},
    "/input/UseRight": {"name": "右手使用", "type": "int", "mode": "VR"},
    "/input/UseLeft": {"name": "左手使用", "type": "int", "mode": "VR"},
    "/input/DropRight": {"name": "右手丢弃", "type": "int", "mode": "VR"},
    "/input/DropLeft": {"name": "左手丢弃", "type": "int", "mode": "VR"},
    "/input/MoveForward": {"name": "向前移动", "type": "int", "mode": "Desktop"},
    "/input/MoveBackward": {"name": "向后移动", "type": "int", "mode": "Desktop"},
    "/input/MoveLeft": {"name": "向左移动", "type": "int", "mode": "Desktop"},
    "/input/MoveRight": {"name": "向右移动", "type": "int", "mode": "Desktop"},
    "/input/Voice": {"name": "语音开关", "type": "int", "mode": "Desktop/VR"},
    "/input/PanicButton": {"name": "安全模式", "type": "int", "mode": "Desktop/VR"},
    "/input/QuickMenuToggleLeft": {"name": "左快捷菜单", "type": "int", "mode": "VR"},
    "/input/QuickMenuToggleRight": {"name": "右快捷菜单", "type": "int", "mode": "VR"},
}

AVATAR_PARAMETERS = {
    "VRCEmote": {"type": "int", "description": "当前表情编号"},
    "IsGrounded": {"type": "bool", "description": "是否着地"},
    "VelocityX": {"type": "float", "description": "X轴速度"},
    "VelocityY": {"type": "float", "description": "Y轴速度"},
    "VelocityZ": {"type": "float", "description": "Z轴速度"},
    "Upright": {"type": "float", "description": "直立程度"},
    "AngularY": {"type": "float", "description": "Y轴角速度"},
    "MoveSpeed": {"type": "float", "description": "移动速度"},
    "IsMoving": {"type": "bool", "description": "是否正在移动"},
    "IsRunning": {"type": "bool", "description": "是否正在跑步"},
    "AvatarVersion": {"type": "int", "description": "头像版本"},
}

CHATBOX_ADDRESSES = {
    "input": "/chatbox/input",
    "typing": "/chatbox/typing",
}

TRANSFORM_TYPES = [
    ("passthrough", "直通"),
    ("invert", "反相"),
    ("scale", "缩放"),
    ("threshold", "阈值"),
    ("clamp", "钳位"),
    ("map", "映射"),
]