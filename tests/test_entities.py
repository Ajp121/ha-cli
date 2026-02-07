"""Tests for entity utilities."""
import pytest
from ha_cli.entities import filter_entities_by_name, format_entity_list
from io import StringIO
import sys


def test_filter_entities_by_name_by_entity_id():
    """Test filtering entities by entity_id."""
    entities = [
        {'entity_id': 'light.bedroom', 'attributes': {'friendly_name': 'Bedroom Light'}},
        {'entity_id': 'light.kitchen', 'attributes': {'friendly_name': 'Kitchen Light'}},
        {'entity_id': 'switch.bedroom_fan', 'attributes': {'friendly_name': 'Bedroom Fan'}},
    ]
    
    result = filter_entities_by_name(entities, 'light')
    assert len(result) == 2
    assert all('light' in e['entity_id'] for e in result)


def test_filter_entities_by_friendly_name():
    """Test filtering entities by friendly name."""
    entities = [
        {'entity_id': 'light.bedroom', 'attributes': {'friendly_name': 'Bedroom Light'}},
        {'entity_id': 'light.kitchen', 'attributes': {'friendly_name': 'Kitchen Light'}},
        {'entity_id': 'switch.bedroom_fan', 'attributes': {'friendly_name': 'Bedroom Fan'}},
    ]
    
    result = filter_entities_by_name(entities, 'bedroom')
    assert len(result) == 2
    assert all('bedroom' in e['entity_id'].lower() or 
               'bedroom' in e['attributes']['friendly_name'].lower() 
               for e in result)


def test_filter_case_insensitive():
    """Test that filtering is case insensitive."""
    entities = [
        {'entity_id': 'light.BEDROOM', 'attributes': {'friendly_name': 'BeDrOoM'}},
    ]
    
    result = filter_entities_by_name(entities, 'bedroom')
    assert len(result) == 1
    
    result = filter_entities_by_name(entities, 'BEDROOM')
    assert len(result) == 1
    
    result = filter_entities_by_name(entities, 'BeDrOoM')
    assert len(result) == 1


def test_filter_no_matches():
    """Test filtering with no matches."""
    entities = [
        {'entity_id': 'light.bedroom', 'attributes': {'friendly_name': 'Bedroom'}},
    ]
    
    result = filter_entities_by_name(entities, 'garage')
    assert len(result) == 0


def test_filter_partial_match():
    """Test partial string matching."""
    entities = [
        {'entity_id': 'light.bedroom_ceiling', 'attributes': {'friendly_name': 'Bedroom Ceiling'}},
        {'entity_id': 'light.bedroom_lamp', 'attributes': {'friendly_name': 'Bedroom Lamp'}},
        {'entity_id': 'light.kitchen', 'attributes': {'friendly_name': 'Kitchen'}},
    ]
    
    result = filter_entities_by_name(entities, 'bed')
    assert len(result) == 2


def test_filter_entities_missing_friendly_name():
    """Test filtering when entity has no friendly_name."""
    entities = [
        {'entity_id': 'light.bedroom', 'attributes': {}},
        {'entity_id': 'light.kitchen', 'attributes': {'friendly_name': 'Kitchen'}},
    ]
    
    result = filter_entities_by_name(entities, 'bedroom')
    assert len(result) == 1
    assert result[0]['entity_id'] == 'light.bedroom'


def test_format_entity_list_empty(capsys):
    """Test formatting empty entity list."""
    format_entity_list([])
    captured = capsys.readouterr()
    assert 'No entities found' in captured.out


def test_format_entity_list_with_state(capsys):
    """Test formatting entity list with state."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'on',
            'attributes': {'friendly_name': 'Bedroom Light'}
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    
    assert 'light.bedroom' in captured.out
    assert 'Bedroom Light' in captured.out
    assert 'ON' in captured.out


def test_format_entity_list_on_state_color(capsys):
    """Test that ON state is displayed (would be green in terminal)."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'on',
            'attributes': {'friendly_name': 'Bedroom'}
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    assert 'ON' in captured.out


def test_format_entity_list_off_state(capsys):
    """Test that OFF state is displayed."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'off',
            'attributes': {'friendly_name': 'Bedroom'}
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    assert 'OFF' in captured.out


def test_format_entity_list_with_brightness(capsys):
    """Test formatting light with brightness attribute."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'on',
            'attributes': {
                'friendly_name': 'Bedroom',
                'brightness': 128
            }
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    
    # Brightness should be shown as percentage (128/255 * 100 = ~50%)
    assert 'Brightness' in captured.out
    assert '50%' in captured.out


def test_format_entity_list_no_brightness_when_off(capsys):
    """Test that brightness is not shown when light is off."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'off',
            'attributes': {
                'friendly_name': 'Bedroom',
                'brightness': 255
            }
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    
    assert 'Brightness' not in captured.out


def test_format_entity_list_unavailable_state(capsys):
    """Test formatting unavailable entity."""
    entities = [
        {
            'entity_id': 'light.broken',
            'state': 'unavailable',
            'attributes': {'friendly_name': 'Broken Light'}
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    
    assert 'UNAVAILABLE' in captured.out


def test_format_entity_list_without_state_display(capsys):
    """Test formatting without showing state."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'on',
            'attributes': {'friendly_name': 'Bedroom'}
        }
    ]
    
    format_entity_list(entities, show_state=False)
    captured = capsys.readouterr()
    
    assert 'light.bedroom' in captured.out
    assert 'Bedroom' in captured.out
    # State should not be shown
    assert 'ON' not in captured.out


def test_format_entity_list_multiple_entities(capsys):
    """Test formatting multiple entities."""
    entities = [
        {
            'entity_id': 'light.bedroom',
            'state': 'on',
            'attributes': {'friendly_name': 'Bedroom'}
        },
        {
            'entity_id': 'light.kitchen',
            'state': 'off',
            'attributes': {'friendly_name': 'Kitchen'}
        },
        {
            'entity_id': 'light.garage',
            'state': 'unavailable',
            'attributes': {'friendly_name': 'Garage'}
        }
    ]
    
    format_entity_list(entities)
    captured = capsys.readouterr()
    
    assert 'Bedroom' in captured.out
    assert 'Kitchen' in captured.out
    assert 'Garage' in captured.out
    assert 'ON' in captured.out
    assert 'OFF' in captured.out
    assert 'UNAVAILABLE' in captured.out
