"""Setup utilities for first-run configuration."""
import click
from ha_cli.config import Config
from ha_cli.ha_api import HomeAssistantAPI


def ensure_configured(ctx) -> HomeAssistantAPI:
    """Ensure the CLI is configured before running commands.
    
    If not configured, prompts user to run configure command.
    
    Args:
        ctx: Click context object
        
    Returns:
        Initialized HomeAssistantAPI instance
        
    Raises:
        click.Abort: If not configured
    """
    config = ctx.obj.get('config') or Config()
    
    if not config.exists():
        click.echo(click.style('✗ Home Assistant is not configured.', fg='red'))
        click.echo('Please run: ha configure')
        raise click.Abort()
    
    url = config.get_url()
    token = config.get_token()
    
    if not url or not token:
        click.echo(click.style('✗ Configuration is incomplete.', fg='red'))
        click.echo('Please run: ha configure')
        raise click.Abort()
    
    return HomeAssistantAPI(url, token)
