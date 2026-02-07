# Installation and Testing Guide

Since Python installation varies by system, here's how to install and test the Home Assistant CLI:

## Step 1: Install Dependencies

```bash
# Using pip
pip install click requests

# Or using python -m pip
python -m pip install click requests

# Or from requirements.txt
pip install -r requirements.txt
```

## Step 2: Test the CLI

### Option A: Run as a module (without installation)
```bash
# From the ha-cli directory
python -m ha_cli.cli --help
python -m ha_cli.cli configure
python -m ha_cli.cli light list
```

### Option B: Install the package
```bash
# From the ha-cli directory
pip install -e .

# Then use the 'ha' command
ha --help
ha configure
ha light list
```

## Step 3: Configure

```bash
ha configure
```

Enter your Home Assistant URL and access token when prompted.

## Manual Verification Checklist

✅ **Project Structure**
- [x] requirements.txt created
- [x] setup.py created
- [x] ha_cli/ package directory created
- [x] All Python modules created (cli.py, config.py, ha_api.py, entities.py, setup.py)

✅ **Features Implemented**
- [x] Configuration management (save/load config from ~/.ha-cli/config.json)
- [x] Home Assistant API client with authentication
- [x] Light control commands (on/off/list with brightness and color support)
- [x] Switch control commands (on/off/list)
- [x] State query commands (get/list)
- [x] Error handling with custom exceptions
- [x] First-run setup with connection testing
- [x] Entity discovery and filtering
- [x] Color-coded terminal output
- [x] Comprehensive README with examples

✅ **Code Quality**
- [x] Proper docstrings on all functions
- [x] Type hints used throughout
- [x] Error handling with meaningful messages
- [x] User-friendly CLI with --help text

## Testing Without Home Assistant

If you don't have a Home Assistant instance running, you can still verify:

1. **CLI loads correctly:**
   ```bash
   python -m ha_cli.cli --help
   ```

2. **Commands are available:**
   ```bash
   python -m ha_cli.cli light --help
   python -m ha_cli.cli switch --help
   python -m ha_cli.cli state --help
   ```

3. **Configuration wizard runs:**
   ```bash
   python -m ha_cli.cli configure
   # Press Ctrl+C to cancel if you don't have credentials
   ```

## Testing With Home Assistant

Once you have configured the tool:

```bash
# List all lights
ha light list

# Turn on a light
ha light on light.bedroom

# Turn on with brightness
ha light on light.living_room --brightness 50

# Turn on with color
ha light on light.kitchen --color red

# Get state of an entity
ha state get light.bedroom

# List all switches
ha switch list

# Control a switch
ha switch on switch.coffee_maker
ha switch off switch.coffee_maker
```
