import threading
import time
from pythonosc import udp_client
from pythonosc import osc_server
from pythonosc.dispatcher import Dispatcher
from PySide6.QtCore import QObject, Signal

class Parameter:
    def __init__(self, name, param_type, value):
        self.name = name
        self.type = param_type
        self.value = value
        self.last_update = time.time()

class OSCManager(QObject):
    params_updated = Signal(dict)
    
    def __init__(self, ip="127.0.0.1", port_out=9000, port_in=9001):
        super().__init__()
        self.ip = ip
        self.port_out = port_out
        self.port_in = port_in
        self.client = None
        self.server = None
        self.receiver_thread = None
        self.params_cache = {}
        self._running = False
        self._dirty = False
        self._lock = threading.Lock()
    
    def connect(self):
        try:
            self.client = udp_client.SimpleUDPClient(self.ip, self.port_out)
            self._running = True
            self.start_receiver()
            return True
        except Exception:
            return False
    
    def disconnect(self):
        self._running = False
        if self.server:
            self.server.shutdown()
            self.server = None
        if self.receiver_thread and self.receiver_thread.is_alive():
            self.receiver_thread.join(timeout=2)
    
    def start_receiver(self):
        dispatcher = Dispatcher()
        dispatcher.map("/avatar/parameters/*", self._handle_avatar_parameter)
        dispatcher.map("/avatar/change", self._handle_avatar_change)
        
        self.server = osc_server.ThreadingOSCUDPServer(
            (self.ip, self.port_in), dispatcher
        )
        self.server.timeout = 0.1
        
        self.receiver_thread = threading.Thread(
            target=self.server.serve_forever, daemon=True
        )
        self.receiver_thread.start()
    
    def _handle_avatar_parameter(self, address, *args):
        if not args:
            return
        
        param_name = address.replace("/avatar/parameters/", "")
        value = args[0]
        
        param_type = self._infer_type(value)
        
        with self._lock:
            self.params_cache[param_name] = Parameter(param_name, param_type, value)
            self._dirty = True
    
    def _handle_avatar_change(self, address, *args):
        if args:
            with self._lock:
                self.params_cache["AvatarID"] = Parameter("AvatarID", "string", str(args[0]))
                self._dirty = True
    
    def _infer_type(self, value):
        if isinstance(value, bool):
            return "bool"
        elif isinstance(value, int):
            return "int"
        elif isinstance(value, float):
            return "float"
        else:
            return "string"
    
    def poll_updates(self):
        with self._lock:
            if self._dirty:
                self._dirty = False
                return dict(self.params_cache)
        return None
    
    def send(self, address, value, value_type="float"):
        if not self.client:
            return
        
        try:
            if value_type == "bool":
                self.client.send_message(address, int(value))
            elif value_type == "int":
                self.client.send_message(address, int(value))
            elif value_type == "float":
                self.client.send_message(address, float(value))
            elif value_type == "string":
                self.client.send_message(address, str(value))
            else:
                self.client.send_message(address, value)
        except Exception:
            pass
    
    def send_chatbox_message(self, text, bypass_keyboard=True, play_notification=True):
        if not self.client:
            return
        try:
            self.client.send_message(
                "/chatbox/input",
                [text, bypass_keyboard, play_notification]
            )
        except Exception:
            pass
    
    def send_chatbox_typing(self, typing):
        if not self.client:
            return
        try:
            self.client.send_message("/chatbox/typing", typing)
        except Exception:
            pass
    
    def get_cached_params(self):
        with self._lock:
            return dict(self.params_cache)
    
    def get_param_value(self, name):
        with self._lock:
            param = self.params_cache.get(name)
            return param.value if param else None
    
    def get_param_type(self, name):
        with self._lock:
            param = self.params_cache.get(name)
            return param.type if param else "float"
    
    def is_connected(self):
        return self.client is not None and self._running