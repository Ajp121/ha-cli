"""Home Assistant CLI main entry point."""
import click
from ha_cli.config import Config


@click.group()
@click.pass_context
def cli(ctx):
    """Home Assistant CLI - Control your Home Assistant from the command line."""
    ctx.ensure_object(dict)
    ctx.obj['config'] = Config()


@cli.group()
def light():
    """Control lights."""
    pass


@light.command('on')
@click.argument('entity_id')
@click.option('--brightness', '-b', type=click.IntRange(0, 100), help='Brightness percentage (0-100)')
@click.option('--color', '-c', help='Color name or RGB (e.g., "red" or "255,0,0")')
@click.pass_context
def light_on(ctx, entity_id, brightness, color):
    """Turn on a light."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    # Ensure entity_id has light. prefix
    if not entity_id.startswith('light.'):
        entity_id = f'light.{entity_id}'
    
    service_data = {}
    
    if brightness is not None:
        # Convert percentage to 0-255 range
        service_data['brightness'] = int((brightness / 100) * 255)
    
    if color:
        # Simple color name mapping
        color_map = {
            'red': [255, 0, 0],
            'green': [0, 255, 0],
            'blue': [0, 0, 255],
            'white': [255, 255, 255],
            'yellow': [255, 255, 0],
            'orange': [255, 165, 0],
            'purple': [128, 0, 128],
        }
        
        if color.lower() in color_map:
            service_data['rgb_color'] = color_map[color.lower()]
        elif ',' in color:
            try:
                rgb = [int(x.strip()) for x in color.split(',')]
                if len(rgb) == 3 and all(0 <= x <= 255 for x in rgb):
                    service_data['rgb_color'] = rgb
                else:
                    click.echo(click.style('✗ Invalid RGB values. Use format: "255,0,0"', fg='red'))
                    raise click.Abort()
            except ValueError:
                click.echo(click.style('✗ Invalid color format', fg='red'))
                raise click.Abort()
    
    try:
        if api.call_service('light', 'turn_on', entity_id, **service_data):
            click.echo(click.style(f'✓ Turned on {entity_id}', fg='green'))
        else:
            click.echo(click.style(f'✗ Failed to turn on {entity_id}', fg='red'))
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@light.command('off')
@click.argument('entity_id')
@click.pass_context
def light_off(ctx, entity_id):
    """Turn off a light."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    if not entity_id.startswith('light.'):
        entity_id = f'light.{entity_id}'
    
    try:
        if api.call_service('light', 'turn_off', entity_id):
            click.echo(click.style(f'✓ Turned off {entity_id}', fg='green'))
        else:
            click.echo(click.style(f'✗ Failed to turn off {entity_id}', fg='red'))
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@light.command('list')
@click.option('--filter', '-f', help='Filter lights by name')
@click.option('--all', '-a', is_flag=True, help='Show all lights including unavailable ones')
@click.pass_context
def light_list(ctx, filter, all):
    """List all lights."""
    from ha_cli.setup import ensure_configured
    from ha_cli.entities import format_entity_list, filter_entities_by_name
    
    api = ensure_configured(ctx)
    
    try:
        lights = api.get_entities_by_domain('light')
        
        # Filter out unavailable unless --all flag is used
        if not all:
            lights = [light for light in lights if light.get('state', '').lower() != 'unavailable']
        
        if filter:
            lights = filter_entities_by_name(lights, filter)
        
        click.echo(f'\nFound {len(lights)} light(s):\n')
        format_entity_list(lights)
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@cli.group()
def switch():
    """Control switches."""
    pass


@switch.command('on')
@click.argument('entity_id')
@click.pass_context
def switch_on(ctx, entity_id):
    """Turn on a switch."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    if not entity_id.startswith('switch.'):
        entity_id = f'switch.{entity_id}'
    
    try:
        if api.call_service('switch', 'turn_on', entity_id):
            click.echo(click.style(f'✓ Turned on {entity_id}', fg='green'))
        else:
            click.echo(click.style(f'✗ Failed to turn on {entity_id}', fg='red'))
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@switch.command('off')
@click.argument('entity_id')
@click.pass_context
def switch_off(ctx, entity_id):
    """Turn off a switch."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    if not entity_id.startswith('switch.'):
        entity_id = f'switch.{entity_id}'
    
    try:
        if api.call_service('switch', 'turn_off', entity_id):
            click.echo(click.style(f'✓ Turned off {entity_id}', fg='green'))
        else:
            click.echo(click.style(f'✗ Failed to turn off {entity_id}', fg='red'))
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@switch.command('list')
@click.option('--filter', '-f', help='Filter switches by name')
@click.option('--all', '-a', is_flag=True, help='Show all switches including unavailable ones')
@click.pass_context
def switch_list(ctx, filter, all):
    """List all switches."""
    from ha_cli.setup import ensure_configured
    from ha_cli.entities import format_entity_list, filter_entities_by_name
    
    api = ensure_configured(ctx)
    
    try:
        switches = api.get_entities_by_domain('switch')
        
        # Filter out unavailable unless --all flag is used
        if not all:
            switches = [switch for switch in switches if switch.get('state', '').lower() != 'unavailable']
        
        if filter:
            switches = filter_entities_by_name(switches, filter)
        
        click.echo(f'\nFound {len(switches)} switch(es):\n')
        format_entity_list(switches)
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@cli.group()
def state():
    """Query entity states."""
    pass


@cli.group()
def energy():
    """Monitor energy usage and power consumption."""
    pass


@energy.command('power')
@click.option('--circuit', '-c', help='Filter by specific circuit number')
@click.pass_context
def energy_power(ctx, circuit):
    """Show current power usage across your home."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    try:
        # Get all power sensors
        all_states = api.get_states()
        power_sensors = [s for s in all_states if 'power' in s['entity_id'] and s['entity_id'].startswith('sensor.')]
        
        # Get total power
        total = next((s for s in power_sensors if 'total_power' in s['entity_id']), None)
        
        if total:
            total_watts = float(total['state'])
            total_kw = total_watts / 1000
            click.echo(f'\n🔌 Total Home Power: {click.style(f"{total_kw:.2f} kW", fg="cyan", bold=True)} ({total_watts:.0f} watts)\n')
        
        # Show phases
        phase_l = next((s for s in power_sensors if 'phase_l_power' in s['entity_id']), None)
        phase_r = next((s for s in power_sensors if 'phase_r_power' in s['entity_id']), None)
        
        if phase_l and phase_r:
            click.echo('Electrical Phases:')
            click.echo(f'  Phase L: {click.style(f"{float(phase_l["state"]):.0f}W", fg="green")}')
            click.echo(f'  Phase R: {click.style(f"{float(phase_r["state"]):.0f}W", fg="green")}\n')
        
        # Show circuits
        circuit_sensors = [s for s in power_sensors if 'circuit_' in s['entity_id'] and '_power' in s['entity_id']]
        circuit_sensors.sort(key=lambda x: x['entity_id'])
        
        if circuit:
            circuit_sensors = [s for s in circuit_sensors if f'circuit_{circuit}' in s['entity_id']]
        
        if circuit_sensors:
            click.echo('Circuits:')
            for sensor in circuit_sensors:
                watts = float(sensor['state'])
                name = sensor.get('attributes', {}).get('friendly_name', sensor['entity_id'])
                
                if watts > 0:
                    click.echo(f'  {name}: {click.style(f"{watts:.1f}W", fg="yellow")}')
                else:
                    click.echo(f'  {name}: {watts:.1f}W')
        
        # Show device-specific power
        device_sensors = [s for s in power_sensors if 'sonoff' in s['entity_id'].lower() and '_power' in s['entity_id']]
        if device_sensors:
            click.echo('\nDevices:')
            for sensor in device_sensors:
                try:
                    watts = float(sensor['state'])
                    name = sensor.get('attributes', {}).get('friendly_name', sensor['entity_id'])
                    click.echo(f'  {name}: {click.style(f"{watts:.2f}W", fg="cyan")}')
                except:
                    pass
                    
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@energy.command('today')
@click.option('--circuit', '-c', help='Filter by specific circuit number')
@click.pass_context
def energy_today(ctx, circuit):
    """Show today's energy consumption."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    try:
        # Get all energy sensors
        all_states = api.get_states()
        energy_sensors = [s for s in all_states if 'daily_energy' in s['entity_id'] and s['entity_id'].startswith('sensor.')]
        
        # Get total
        total = next((s for s in energy_sensors if 'total_daily_energy' in s['entity_id'] and 'emporia' in s['entity_id'].lower()), None)
        
        if total:
            total_kwh = float(total['state']) / 1000  # Convert Wh to kWh
            click.echo(f'\n📊 Total Energy Today: {click.style(f"{total_kwh:.2f} kWh", fg="cyan", bold=True)}\n')
        
        # Show circuits
        circuit_sensors = [s for s in energy_sensors if 'circuit_' in s['entity_id']]
        circuit_sensors.sort(key=lambda x: x['entity_id'])
        
        if circuit:
            circuit_sensors = [s for s in circuit_sensors if f'circuit_{circuit}' in s['entity_id']]
        
        if circuit_sensors:
            click.echo('By Circuit:')
            for sensor in circuit_sensors:
                wh = float(sensor['state'])
                kwh = wh / 1000
                name = sensor.get('attributes', {}).get('friendly_name', sensor['entity_id'])
                
                if kwh > 1.0:
                    click.echo(f'  {name}: {click.style(f"{kwh:.2f} kWh", fg="yellow")}')
                else:
                    click.echo(f'  {name}: {wh:.0f} Wh')
        
        # Show device-specific energy
        device_sensors = [s for s in energy_sensors if 'sonoff' in s['entity_id'].lower() and 'total_daily' in s['entity_id']]
        if device_sensors:
            click.echo('\nDevices:')
            for sensor in device_sensors:
                try:
                    wh = float(sensor['state'])
                    name = sensor.get('attributes', {}).get('friendly_name', sensor['entity_id'])
                    click.echo(f'  {name}: {wh:.0f} Wh')
                except:
                    pass
                    
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@energy.command('status')
@click.pass_context  
def energy_status(ctx):
    """Quick energy overview - power and daily total."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    try:
        all_states = api.get_states()
        
        # Current power
        total_power = next((s for s in all_states if 'total_power' in s['entity_id']), None)
        if total_power:
            watts = float(total_power['state'])
            kw = watts / 1000
            click.echo(f'\n⚡ Current: {click.style(f"{kw:.2f} kW", fg="green", bold=True)} ({watts:.0f} watts)')
        
        # Today's energy
        total_energy = next((s for s in all_states if 'total_daily_energy' in s['entity_id'] and 'emporia' in s['entity_id'].lower()), None)
        if total_energy:
            wh = float(total_energy['state'])
            kwh = wh / 1000
            click.echo(f'📊 Today: {click.style(f"{kwh:.2f} kWh", fg="cyan", bold=True)}')
        
        # Top consumers today
        circuit_energy = [s for s in all_states if 'circuit_' in s['entity_id'] and 'daily_energy' in s['entity_id']]
        if circuit_energy:
            # Sort by consumption
            circuit_energy.sort(key=lambda x: float(x['state']), reverse=True)
            top_3 = circuit_energy[:3]
            
            click.echo('\n🔥 Top Consumers Today:')
            for i, sensor in enumerate(top_3, 1):
                wh = float(sensor['state'])
                kwh = wh / 1000
                name = sensor.get('attributes', {}).get('friendly_name', sensor['entity_id'])
                click.echo(f'  {i}. {name}: {click.style(f"{kwh:.2f} kWh", fg="yellow")}')
        
        click.echo()
        
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@state.command('get')
@click.argument('entity_id')
@click.pass_context
def state_get(ctx, entity_id):
    """Get the state of a specific entity."""
    from ha_cli.setup import ensure_configured
    
    api = ensure_configured(ctx)
    
    try:
        entity_state = api.get_state(entity_id)
        
        if not entity_state:
            click.echo(click.style(f'✗ Entity {entity_id} not found', fg='red'))
            raise click.Abort()
        
        state = entity_state['state']
        attributes = entity_state.get('attributes', {})
        friendly_name = attributes.get('friendly_name', entity_id)
        
        click.echo(f'\n{entity_id} ({friendly_name})')
        click.echo(f'State: {click.style(state.upper(), fg="green" if state == "on" else "yellow")}')
        
        # Show relevant attributes
        if attributes:
            click.echo('\nAttributes:')
            for key, value in attributes.items():
                if key not in ['friendly_name', 'supported_features']:
                    click.echo(f'  {key}: {value}')
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@state.command('list')
@click.option('--domain', '-d', help='Filter by domain (e.g., light, switch)')
@click.option('--filter', '-f', help='Filter by name')
@click.option('--all', '-a', is_flag=True, help='Show all entities including unavailable ones')
@click.pass_context
def state_list(ctx, domain, filter, all):
    """List all entities or filter by domain."""
    from ha_cli.setup import ensure_configured
    from ha_cli.entities import format_entity_list, filter_entities_by_name
    
    api = ensure_configured(ctx)
    
    try:
        if domain:
            entities = api.get_entities_by_domain(domain)
        else:
            entities = api.get_states()
        
        # Filter out unavailable unless --all flag is used
        if not all:
            entities = [entity for entity in entities if entity.get('state', '').lower() != 'unavailable']
        
        if filter:
            entities = filter_entities_by_name(entities, filter)
        
        click.echo(f'\nFound {len(entities)} entit{"y" if len(entities) == 1 else "ies"}:\n')
        format_entity_list(entities)
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


@cli.command()
@click.option('--url', prompt='Home Assistant URL', help='Your Home Assistant URL (e.g., http://homeassistant.local:8123)')
@click.option('--token', prompt='Access Token', hide_input=True, help='Long-lived access token from Home Assistant')
@click.pass_context
def configure(ctx, url, token):
    """Configure Home Assistant connection settings."""
    config = ctx.obj['config']
    
    # Test connection before saving
    click.echo('Testing connection...')
    from ha_cli.ha_api import HomeAssistantAPI
    
    try:
        api = HomeAssistantAPI(url, token)
        if api.test_connection():
            config.save(url, token)
            click.echo(click.style('✓ Configuration saved successfully!', fg='green'))
        else:
            click.echo(click.style('✗ Failed to connect to Home Assistant. Please check your URL and token.', fg='red'))
            raise click.Abort()
    except Exception as e:
        click.echo(click.style(f'✗ Error: {str(e)}', fg='red'))
        raise click.Abort()


def main():
    """Main entry point for the CLI."""
    cli(obj={})


if __name__ == '__main__':
    main()
