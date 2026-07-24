import json
import os
import sys

DEFAULT_CONFIG = {
    "osc": {
        "ip": "127.0.0.1",
        "port_out": 9000,
        "port_in": 9001,
        "update_interval": 50
    },
    "forward_rules": [],
    "presets": {},
    "chatbox": {
        "bypass_keyboard": True,
        "play_notification": True
    }
}

def get_config_path():
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        return os.path.join(exe_dir, "config.json")
    else:
        return os.path.join(os.path.dirname(__file__), "default_config.json")

class SettingsManager:
    def __init__(self, config_path=None):
        if config_path is None:
            self.config_path = get_config_path()
        else:
            self.config_path = config_path
        self.load()
    
    def load(self):
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.config = DEFAULT_CONFIG.copy()
            self.save()
    
    def save(self):
        dir_path = os.path.dirname(self.config_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def save_as(self, new_path):
        dir_path = os.path.dirname(new_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        with open(new_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        self.config_path = new_path
    
    def get_config_path(self):
        return self.config_path
    
    def get_osc_settings(self):
        return self.config.get("osc", DEFAULT_CONFIG["osc"])
    
    def get_forward_rules(self):
        return self.config.get("forward_rules", [])
    
    def save_forward_rules(self, rules):
        self.config["forward_rules"] = rules
        self.save()
    
    def get_presets(self):
        return self.config.get("presets", {})
    
    def get_chatbox_settings(self):
        return self.config.get("chatbox", DEFAULT_CONFIG["chatbox"])
    
    def update_osc_settings(self, **kwargs):
        self.config["osc"].update(kwargs)
        self.save()
    
    def update_chatbox_settings(self, **kwargs):
        self.config["chatbox"].update(kwargs)
        self.save()