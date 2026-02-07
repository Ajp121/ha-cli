# Home Assistant CLI - Quick Reference

## Installation

```bash
cd ha-cli
pip install -r requirements.txt
pip install -e .
```

## First Time Setup

```bash
ha configure
```

Enter:
- Home Assistant URL: `http://homeassistant.local:8123`
- Long-lived access token (get from HA profile)

## Quick Commands

### Lights
```bash
ha light list                           # List all lights
ha light on bedroom                     # Turn on
ha light on bedroom -b 50               # Turn on at 50% brightness
ha light on bedroom --color red         # Turn on with color
ha light off bedroom                    # Turn off
```

### Switches
```bash
ha switch list                          # List all switches
ha switch on coffee_maker               # Turn on
ha switch off coffee_maker              # Turn off
```

### States
```bash
ha state list                           # List all entities
ha state list --domain light            # List lights only
ha state get light.bedroom              # Get specific state
ha state list --filter bedroom          # Filter by name
```

## Color Names
red, green, blue, white, yellow, orange, purple

Or use RGB: `--color "255,128,0"`

## Tips

- Entity IDs: Can omit domain prefix (use `bedroom` instead of `light.bedroom`)
- Filter: Use `--filter` or `-f` to search by name
- Help: Add `--help` to any command for more info

## Config Location

`~/.ha-cli/config.json`

## Project Structure

```
ha-cli/
├── ha_cli/
│   ├── cli.py          # Main CLI commands
│   ├── config.py       # Config management
│   ├── ha_api.py       # HA API client
│   ├── entities.py     # Entity utilities
│   └── setup.py        # Setup utilities
├── README.md           # Full documentation
├── TESTING.md          # Testing guide
├── requirements.txt
└── setup.py
```
