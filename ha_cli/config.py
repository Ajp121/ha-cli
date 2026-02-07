"""Configuration management for Home Assistant CLI."""
import json
import os
from pathlib import Path
from typing import Optional, Dict


class Config:
    """Manages configuration for the Home Assistant CLI."""
    
    def __init__(self):
        self.config_dir = Path.home() / '.ha-cli'
        self.config_file = self.config_dir / 'config.json'
    
    def ensure_config_dir(self) -> None:
        """Create config directory if it doesn't exist."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def load(self) -> Optional[Dict[str, str]]:
        """Load configuration from file.
        
        Returns:
            Dictionary with 'url' and 'token' keys, or None if config doesn't exist.
        """
        if not self.config_file.exists():
            return None
        
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None
    
    def save(self, url: str, token: str) -> None:
        """Save configuration to file.
        
        Args:
            url: Home Assistant URL (e.g., http://homeassistant.local:8123)
            token: Long-lived access token
        """
        self.ensure_config_dir()
        
        config_data = {
            'url': url.rstrip('/'),  # Remove trailing slash
            'token': token
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def exists(self) -> bool:
        """Check if configuration file exists.
        
        Returns:
            True if config file exists, False otherwise.
        """
        return self.config_file.exists()
    
    def get_url(self) -> Optional[str]:
        """Get Home Assistant URL from config.
        
        Returns:
            URL string or None if not configured.
        """
        config = self.load()
        return config.get('url') if config else None
    
    def get_token(self) -> Optional[str]:
        """Get access token from config.
        
        Returns:
            Token string or None if not configured.
        """
        config = self.load()
        return config.get('token') if config else None
