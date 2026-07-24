class ForwardRule:
    def __init__(self, rule_id, source_param, target_address, 
                 transform_type="passthrough", params=None, enabled=True):
        self.id = rule_id
        self.source_param = source_param
        self.target_address = target_address
        self.transform_type = transform_type
        self.params = params or {}
        self.enabled = enabled
        self.last_value = None
    
    def to_dict(self):
        return {
            "id": self.id,
            "source_param": self.source_param,
            "target_address": self.target_address,
            "transform_type": self.transform_type,
            "params": self.params,
            "enabled": self.enabled
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            data["id"],
            data["source_param"],
            data["target_address"],
            data.get("transform_type", "passthrough"),
            data.get("params", {}),
            data.get("enabled", True)
        )

class ForwardRuleEngine:
    def __init__(self, osc_manager):
        self.osc_manager = osc_manager
        self.rules = []
        self._rule_id_counter = 1
    
    def add_rule(self, source_param, target_address, 
                 transform_type="passthrough", params=None):
        rule = ForwardRule(
            self._rule_id_counter,
            source_param,
            target_address,
            transform_type,
            params or {}
        )
        self._rule_id_counter += 1
        self.rules.append(rule)
        return rule
    
    def remove_rule(self, rule_id):
        self.rules = [r for r in self.rules if r.id != rule_id]
    
    def update_rule(self, rule_id, **kwargs):
        for rule in self.rules:
            if rule.id == rule_id:
                for key, value in kwargs.items():
                    setattr(rule, key, value)
                return rule
        return None
    
    def process_rules(self):
        for rule in self.rules:
            if not rule.enabled:
                continue
            
            raw_value = self.osc_manager.get_param_value(rule.source_param)
            if raw_value is None:
                continue
            
            transformed_value = self.transform_value(raw_value, rule)
            target_type = self._infer_target_type(rule.target_address)
            
            if transformed_value != rule.last_value:
                self.osc_manager.send(
                    rule.target_address,
                    transformed_value,
                    target_type
                )
                rule.last_value = transformed_value
    
    def transform_value(self, value, rule):
        transform_func = {
            "passthrough": self._transform_passthrough,
            "invert": self._transform_invert,
            "scale": self._transform_scale,
            "threshold": self._transform_threshold,
            "clamp": self._transform_clamp,
            "map": self._transform_map,
        }.get(rule.transform_type, self._transform_passthrough)
        
        return transform_func(value, rule.params)
    
    def _transform_passthrough(self, value, params):
        return value
    
    def _transform_invert(self, value, params):
        if isinstance(value, bool):
            return not value
        elif isinstance(value, (int, float)):
            return -value
        return value
    
    def _transform_scale(self, value, params):
        factor = params.get("scale_factor", 1.0)
        try:
            return value * float(factor)
        except (TypeError, ValueError):
            return value
    
    def _transform_threshold(self, value, params):
        threshold = params.get("threshold", 0.0)
        try:
            return 1 if value > float(threshold) else 0
        except (TypeError, ValueError):
            return value
    
    def _transform_clamp(self, value, params):
        min_val = params.get("min", -float("inf"))
        max_val = params.get("max", float("inf"))
        try:
            return max(float(min_val), min(float(max_val), value))
        except (TypeError, ValueError):
            return value
    
    def _transform_map(self, value, params):
        in_min = params.get("in_min", 0)
        in_max = params.get("in_max", 1)
        out_min = params.get("out_min", 0)
        out_max = params.get("out_max", 1)
        try:
            in_range = float(in_max) - float(in_min)
            if in_range == 0:
                return out_min
            normalized = (value - float(in_min)) / in_range
            return normalized * (float(out_max) - float(out_min)) + float(out_min)
        except (TypeError, ValueError):
            return value
    
    def _infer_target_type(self, address):
        if address.startswith("/input/"):
            if address in [
                "/input/Jump", "/input/Run", "/input/LookLeft", "/input/LookRight",
                "/input/ComfortLeft", "/input/ComfortRight", "/input/GrabRight",
                "/input/GrabLeft", "/input/UseRight", "/input/UseLeft",
                "/input/DropRight", "/input/DropLeft", "/input/MoveForward",
                "/input/MoveBackward", "/input/MoveLeft", "/input/MoveRight",
                "/input/Voice", "/input/PanicButton",
                "/input/QuickMenuToggleLeft", "/input/QuickMenuToggleRight"
            ]:
                return "int"
            return "float"
        return "float"
    
    def get_rules(self):
        return self.rules
    
    def get_rule_by_id(self, rule_id):
        for rule in self.rules:
            if rule.id == rule_id:
                return rule
        return None
    
    def rules_to_dict(self):
        return [rule.to_dict() for rule in self.rules]
    
    def load_rules_from_dict(self, rules_data):
        self.rules = []
        for data in rules_data:
            rule = ForwardRule.from_dict(data)
            self.rules.append(rule)
            if rule.id >= self._rule_id_counter:
                self._rule_id_counter = rule.id + 1