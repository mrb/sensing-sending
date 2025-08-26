# SPDX-FileCopyrightText: Copyright (c) 2022 ladyada for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

import time
import mido
import board
import threading
import queue
import math
import adafruit_ltr329_ltr303 as adafruit_ltr329
import adafruit_tca9548a as adafruit_tca9548a

i2c = board.I2C()  # uses board.SCL and board.SDA
tca = adafruit_tca9548a.TCA9548A(i2c)

time.sleep(0.1)  # sensor takes 100ms to 'boot' on power up

ltr1 = adafruit_ltr329.LTR329(tca[0])
ltr2 = adafruit_ltr329.LTR329(tca[1])
ltr3 = adafruit_ltr329.LTR329(tca[2])
ltr4 = adafruit_ltr329.LTR329(tca[3])

# Can set the ALS light gain, can be: 1, 2, 4, 8, 48 or 96 times
# to range from 1~64 kLux to 0.01~600 Lux
ltr1.als_gain = 8
ltr2.als_gain = 8
ltr3.als_gain = 8
ltr4.als_gain = 8

# Can set the ALS measurement integration time, how long the sensor
# 'looks' for light data. Default is 100ms.
# Set to: 50, 100, 150, 200, 250, 300, 350, or 400 milliseconds
ltr1.integration_time = 50
ltr2.integration_time = 50
ltr3.integration_time = 50
ltr4.integration_time = 50

# Can set the ALS measurement rate, how often the data register updates
# Default is 500ms. Must be equal or greater than the integration time
# Set to: 50, 100, 200, 500, 1000, 2000 milliseconds
ltr1.measurement_rate = 50
ltr2.measurement_rate = 50
ltr3.measurement_rate = 50
ltr4.measurement_rate = 50

# Can put into stand-by mode at any time, for low power usage
# self.active_mode = False
outport = mido.open_output('IAC Driver Bus 2')

# Create a queue for MIDI messages
midi_queue = queue.Queue()

# MIDI worker thread function
def midi_worker():
    while True:
        # Get message from queue (blocks until a message is available)
        msg_data = midi_queue.get()
        
        if msg_data is None:  # None is a signal to exit
            break
            
        # Unpack the message data
        note, channel= msg_data
        
        msg = mido.Message('note_on', note=note, channel=channel)
        outport.send(msg)
        time.sleep(0.1)
        msg = mido.Message('note_off', note=note, channel=channel)
        outport.send(msg)
        # Mark this task as done
        midi_queue.task_done()

# Start the MIDI worker thread
midi_thread = threading.Thread(target=midi_worker, daemon=True)
midi_thread.start()

# Configuration parameters
CHANGE_THRESHOLD = 25  # Minimum change in raw sensor value to trigger a new signal

# Store the last raw sensor values and MIDI values for each sensor
last_raw_values = {1: None, 2: None, 3: None, 4: None}

# MIDI values array - exactly 128 elements (0-127)
vals = [
    # 0-15
    31, 38, 43, 50, 55, 62, 67, 74, 79, 86, 91, 98, 103, 110, 115, 122,
    # 16-31
    43, 67, 91, 115, 38, 62, 86, 110, 50, 74, 98, 122, 31, 55, 79, 103,
    # 32-47
    67, 43, 91, 67, 115, 43, 38, 86, 62, 110, 86, 34, 58, 82, 106, 26,
    # 48-63
    50, 74, 98, 122, 43, 67, 91, 115, 38, 62, 86, 110, 29, 53, 77, 101,
    # 64-79
    67, 91, 43, 115, 67, 43, 91, 67, 39, 63, 87, 111, 46, 70, 94, 118,
    # 80-95
    31, 55, 79, 103, 38, 62, 86, 110, 43, 67, 91, 115, 50, 74, 98, 122,
    # 96-111
    67, 43, 67, 91, 43, 67, 115, 91, 22, 46, 70, 94, 118, 31, 55, 79,
    # 112-127
    103, 38, 62, 86, 110, 43, 67, 91, 115, 50, 74, 98, 122, 67, 91, 36
]

vals.sort()

def read_light_sensor(sensor, sensor_id):
    """Read data from a light sensor and process it
    
    Args:
        sensor: The light sensor object
        sensor_id: ID number of the sensor (for MIDI channel)
    """
    if sensor.new_als_data_available:
        if sensor.als_data_invalid:
            sensor.throw_out_reading()
            return
            
        try:
            # Read sensor data
            visible_plus_ir, ir = sensor.light_channels
            
            # Get the last raw value for this sensor
            last_raw_val = last_raw_values[sensor_id]
            
            # Check if this is the first reading or if raw value change exceeds threshold
            if last_raw_val is None or abs(visible_plus_ir - last_raw_val) >= CHANGE_THRESHOLD:
                # Store the new raw value
                last_raw_values[sensor_id] = visible_plus_ir
                
                # Map to MIDI value range (0-127)
                val = int(((visible_plus_ir - 1) * (127) / (4000)))
                val = max(0, min(val, 127))
                
                # Get the MIDI note value
                midi_note = vals[val]
                
                # Send MIDI signal
                midi_queue.put((midi_note, sensor_id))
                
                # Get note name for display
                note_name = midi_to_note_name(midi_note)
                
                print(f"MIDI VAL {sensor_id}: {midi_note} ({note_name}) (raw: {visible_plus_ir}, change: {abs(visible_plus_ir - last_raw_val) if last_raw_val is not None else 'initial'})")
                
            #else:
                # No significant change
            #    print(f"MIDI VAL {sensor_id}: {val} (no change, below threshold)")
                
            time.sleep(0.01)
        except ValueError:
            print(f"Light sensor {sensor_id} data invalid, trying again!")

# Function to convert MIDI note number to note name
def midi_to_note_name(midi_number):
    """Convert a MIDI note number to a note name (e.g., C4, F#3)
    
    Args:
        midi_number: MIDI note number (0-127)
        
    Returns:
        String representation of the note name with octave
    """
    # Note names (C, C#, D, etc.)
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    
    # Calculate octave and note index
    octave = (midi_number // 12) - 1  # MIDI note 0 is C-1
    note_index = midi_number % 12
    
    # Get the note name
    note_name = note_names[note_index]
    
    # Return the full note name with octave
    return f"{note_name}{octave}"

# Function to adjust the threshold dynamically if needed
def set_threshold(new_threshold):
    global CHANGE_THRESHOLD
    CHANGE_THRESHOLD = new_threshold
    print(f"Change threshold set to: {CHANGE_THRESHOLD}")

# Main loop
while True:
    # Read from each sensor
    read_light_sensor(ltr1, 1)
    read_light_sensor(ltr2, 2)
    read_light_sensor(ltr3, 3)
    read_light_sensor(ltr4, 4)

         