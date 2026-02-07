"""Home Assistant API client."""
import requests
from typing import Dict, List, Optional, Any
import click


class HomeAssistantAPIError(Exception):
    """Base exception for Home Assistant API errors."""
    pass


class ConnectionError(HomeAssistantAPIError):
    """Raised when connection to Home Assistant fails."""
    pass


class AuthenticationError(HomeAssistantAPIError):
    """Raised when authentication fails."""
    pass


class HomeAssistantAPI:
    """Client for interacting with Home Assistant REST API."""
    
    def __init__(self, url: str, token: str):
        """Initialize the API client.
        
        Args:
            url: Home Assistant URL (e.g., http://homeassistant.local:8123)
            token: Long-lived access token
        """
        self.url = url.rstrip('/')
        self.token = token
        self.headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
    
    def test_connection(self) -> bool:
        """Test the connection to Home Assistant.
        
        Returns:
            True if connection successful, False otherwise.
        """
        try:
            response = requests.get(
                f'{self.url}/api/',
                headers=self.headers,
                timeout=10
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def get_states(self) -> List[Dict[str, Any]]:
        """Get all entity states from Home Assistant.
        
        Returns:
            List of entity state dictionaries.
            
        Raises:
            ConnectionError: If unable to connect to Home Assistant.
            AuthenticationError: If authentication fails.
        """
        try:
            response = requests.get(
                f'{self.url}/api/states',
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 401:
                raise AuthenticationError('Invalid access token')
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.Timeout:
            raise ConnectionError(f'Connection timeout. Is Home Assistant running at {self.url}?')
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f'Unable to connect to {self.url}. Check the URL and network.')
        except requests.exceptions.RequestException as e:
            raise HomeAssistantAPIError(f'API request failed: {str(e)}')
    
    def get_state(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get state of a specific entity.
        
        Args:
            entity_id: Entity ID (e.g., 'light.living_room')
            
        Returns:
            Entity state dictionary or None if not found.
            
        Raises:
            ConnectionError: If unable to connect to Home Assistant.
            AuthenticationError: If authentication fails.
        """
        try:
            response = requests.get(
                f'{self.url}/api/states/{entity_id}',
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 401:
                raise AuthenticationError('Invalid access token')
            
            if response.status_code == 404:
                return None
                
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.Timeout:
            raise ConnectionError(f'Connection timeout. Is Home Assistant running at {self.url}?')
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f'Unable to connect to {self.url}. Check the URL and network.')
        except requests.exceptions.RequestException as e:
            if not isinstance(e, (requests.exceptions.Timeout, requests.exceptions.ConnectionError)):
                raise HomeAssistantAPIError(f'API request failed: {str(e)}')
            raise
    
    def call_service(self, domain: str, service: str, entity_id: str, 
                    **kwargs) -> bool:
        """Call a service on an entity.
        
        Args:
            domain: Service domain (e.g., 'light', 'switch')
            service: Service name (e.g., 'turn_on', 'turn_off')
            entity_id: Entity ID to target
            **kwargs: Additional service data (e.g., brightness, color)
            
        Returns:
            True if service call successful, False otherwise.
            
        Raises:
            ConnectionError: If unable to connect to Home Assistant.
            AuthenticationError: If authentication fails.
        """
        service_data = {'entity_id': entity_id}
        service_data.update(kwargs)
        
        try:
            response = requests.post(
                f'{self.url}/api/services/{domain}/{service}',
                headers=self.headers,
                json=service_data,
                timeout=10
            )
            
            if response.status_code == 401:
                raise AuthenticationError('Invalid access token')
            
            response.raise_for_status()
            return True
            
        except requests.exceptions.Timeout:
            raise ConnectionError(f'Connection timeout. Is Home Assistant running at {self.url}?')
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f'Unable to connect to {self.url}. Check the URL and network.')
        except requests.exceptions.RequestException as e:
            if not isinstance(e, (requests.exceptions.Timeout, requests.exceptions.ConnectionError)):
                raise HomeAssistantAPIError(f'Service call failed: {str(e)}')
            raise
    
    def get_entities_by_domain(self, domain: str) -> List[Dict[str, Any]]:
        """Get all entities of a specific domain (light, switch, etc.).
        
        Args:
            domain: Domain to filter by (e.g., 'light', 'switch')
            
        Returns:
            List of entity state dictionaries.
        """
        all_states = self.get_states()
        return [
            state for state in all_states 
            if state['entity_id'].startswith(f'{domain}.')
        ]
