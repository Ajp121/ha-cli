"""Entity discovery and formatting utilities."""
from typing import List, Dict, Any
import click


def format_entity_list(entities: List[Dict[str, Any]], show_state: bool = True) -> None:
    """Format and display a list of entities.
    
    Args:
        entities: List of entity state dictionaries
        show_state: Whether to show state information
    """
    if not entities:
        click.echo('No entities found.')
        return
    
    for entity in entities:
        entity_id = entity['entity_id']
        state = entity['state']
        attributes = entity.get('attributes', {})
        friendly_name = attributes.get('friendly_name', entity_id)
        
        if show_state:
            # Color code based on state
            if state == 'on':
                state_str = click.style('ON', fg='green', bold=True)
            elif state == 'off':
                state_str = click.style('OFF', fg='red')
            else:
                state_str = click.style(state.upper(), fg='yellow')
            
            click.echo(f'{entity_id} ({friendly_name}): {state_str}')
            
            # Show additional attributes for lights
            if entity_id.startswith('light.') and state == 'on':
                brightness = attributes.get('brightness')
                if brightness:
                    brightness_pct = int((brightness / 255) * 100)
                    click.echo(f'  └─ Brightness: {brightness_pct}%')
        else:
            click.echo(f'{entity_id} ({friendly_name})')


def filter_entities_by_name(entities: List[Dict[str, Any]], 
                           search: str) -> List[Dict[str, Any]]:
    """Filter entities by name or friendly name.
    
    Args:
        entities: List of entity state dictionaries
        search: Search string (case-insensitive)
        
    Returns:
        Filtered list of entities
    """
    search_lower = search.lower()
    return [
        entity for entity in entities
        if search_lower in entity['entity_id'].lower() or
           search_lower in entity.get('attributes', {}).get('friendly_name', '').lower()
    ]
