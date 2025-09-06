from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseComponent(ABC):
    """Base class for all workflow components"""

    @abstractmethod
    async def execute(self, context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the component with given context and configuration"""
        pass

    @abstractmethod
    def get_config_schema(self) -> Dict[str, Any]:
        """Return the configuration schema for this component"""
        pass

    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate the configuration for this component"""
        return True  # Default implementation

    def get_component_info(self) -> Dict[str, Any]:
        """Return information about this component"""
        return {
            "name": self.__class__.__name__,
            "type": getattr(self, "component_type", "unknown"),
            "description": getattr(self, "description", ""),
            "config_schema": self.get_config_schema()
        }