#!/bin/bash

# Define the file to flash
HEX_FILE="microbitv1template-combined.hex"

# Check if the hex file exists locally
if [ ! -f "$HEX_FILE" ]; then
    echo "Error: File '$HEX_FILE' not found in the current directory."
    exit 1
fi

# Detect mount point based on the operating system
MICROBIT_PATH=""

if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    MICROBIT_PATH="/Volumes/MICROBIT"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux (checks typical user mount directories)
    if [ -d "/media/$USER/MICROBIT" ]; then
        MICROBIT_PATH="/media/$USER/MICROBIT"
    elif [ -d "/run/media/$USER/MICROBIT" ]; then
        MICROBIT_PATH="/run/media/$USER/MICROBIT"
    fi
fi

# Verify if the drive is connected and found
if [ -n "$MICROBIT_PATH" ] && [ -d "$MICROBIT_PATH" ]; then
    echo "Found micro:bit at: $MICROBIT_PATH"
    echo "Flashing $HEX_FILE..."
    cp "$HEX_FILE" "$MICROBIT_PATH/"
    sync
    echo "Flash complete! Your micro:bit should restart automatically."
else
    echo "Error: MICROBIT drive not found. Make sure your micro:bit is plugged in."
    exit 1
fi
