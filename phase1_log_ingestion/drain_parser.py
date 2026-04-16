import re
import os
from drain3 import TemplateMiner
from drain3.template_miner_config import TemplateMinerConfig
from drain3.masking import MaskingInstruction

class AdvancedDrainParser:
    def __init__(self, config):
        self.drain_config = config.get("drain", {})
        
        # Configure Drain3
        self.tm_config = TemplateMinerConfig()
        self.tm_config.load("drain3.ini") if os.path.exists("drain3.ini") else None
        
        # Override with our config
        self.tm_config.drain_depth = self.drain_config.get("depth", 4)
        self.tm_config.drain_sim_th = self.drain_config.get("sim_th", 0.5)
        self.tm_config.drain_max_children = self.drain_config.get("max_children", 100)
        
        # Masking instructions
        self.tm_config.masking_instructions = [
            MaskingInstruction(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z", "TIMESTAMP"),
            MaskingInstruction(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}", "TIMESTAMP"),
            MaskingInstruction(r"(?:\d{1,3}\.){3}\d{1,3}", "IP"),
            MaskingInstruction(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", "UUID"),
            MaskingInstruction(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "EMAIL"),
            MaskingInstruction(r"(?<=\s|^)\d+(?=\s|$)", "NUM"),
        ]
        
        self.miner = TemplateMiner(config=self.tm_config)
        
    def parse(self, log_message):
        # We process a single log message.
        # Ensure it is a string
        if not isinstance(log_message, str):
            log_message = str(log_message)
            
        result = self.miner.add_log_message(log_message)
        
        # extract parameters roughly by finding differences between template and raw
        # drain3 provides extraction out of the box in some versions, but we can do a simple parameter dictionary
        template = result["template_mined"]
        template_id = result["cluster_id"]
        
        return {
            "template_id": f"T{template_id:04d}",
            "template_pattern": template,
            "parameters": self._extract_parameters(template, log_message),
            "original_log": log_message
        }
        
    def _extract_parameters(self, template, log_message):
        # A simple parameter extraction: split by <*> and match
        # This is a basic implementation. drain3.template_miner extract_parameters might do better.
        try:
            params = self.miner.extract_parameters(template, log_message)
            if params:
                return {"param_" + str(i): p for i, p in enumerate(params)}
        except AttributeError:
            # Fallback if extract_parameters is not directly available
            pass
            
        parts = template.split("<*>")
        if len(parts) <= 1:
            return {}
            
        pattern = "^"
        for i, part in enumerate(parts):
            escaped_part = re.escape(part)
            if i < len(parts) - 1:
                pattern += escaped_part + "(.*?)"
            else:
                pattern += escaped_part + "$"
                
        try:
            match = re.search(pattern, log_message)
            if match:
                return {f"param_{i}": g for i, g in enumerate(match.groups())}
        except:
            pass
            
        return {}
        
    def get_templates(self):
        return self.miner.drain.clusters
