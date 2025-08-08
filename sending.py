import serial
import time
import mido

# Configure the serial connection
PORT = '/dev/cu.usbmodem21101'  # Change this to your actual port
BAUDRATE = 9600

# MIDI configuration
MIDI_CHANNEL = None  # Set to specific channel (1-16) or None for all channels
MIDI_DEVICE_NAME = None  # Set to specific device name or None for auto-selection

def find_available_ports():
    """Helper function to find available serial ports"""
    import serial.tools.list_ports
    
    ports = serial.tools.list_ports.comports()
    available_ports = []
    
    print("Available serial ports:")
    for port, desc, hwid in sorted(ports):
        print(f"  {port}: {desc}")
        available_ports.append(port)
    
    return available_ports

def find_available_midi_devices():
    """Helper function to find available MIDI input devices"""
    input_names = mido.get_input_names()
    
    print("Available MIDI input devices:")
    if not input_names:
        print("  No MIDI input devices found!")
        return []
    
    for i, name in enumerate(input_names):
        print(f"  {i}: {name}")
    
    return input_names

def select_midi_device():
    """Let user select MIDI device"""
    devices = find_available_midi_devices()
    
    if not devices:
        return None
    
    if len(devices) == 1:
        print(f"Auto-selecting: {devices[0]}")
        return devices[0]
    
    while True:
        try:
            choice = input(f"Select MIDI device (0-{len(devices)-1}): ")
            index = int(choice)
            if 0 <= index < len(devices):
                return devices[index]
            else:
                print("Invalid selection. Try again.")
        except ValueError:
            print("Please enter a number.")

def process_midi_message(msg):
    """Process MIDI message and return note number if it's a note_on"""
    # Filter by channel if specified
    if MIDI_CHANNEL is not None and hasattr(msg, 'channel'):
        if msg.channel + 1 != MIDI_CHANNEL:  # MIDI channels are 0-15, display as 1-16
            return None
    
    # Only process note_on messages with velocity > 0
    if msg.type == 'note_on' and msg.velocity > 0:
        return str(msg.note)
    
    return None

def midi_to_serial():
    """Main function to read MIDI and send to Feather M4"""
    ser = None
    inport = None
    
    try:
        # Open serial connection with proper settings
        ser = serial.Serial(
            PORT, 
            BAUDRATE, 
            timeout=1,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE
        )
        ser.reset_input_buffer()  # Clear any existing data
        ser.reset_output_buffer()
        time.sleep(2)  # Wait for connection to establish
        print(f"Connected to {PORT} at {BAUDRATE} baud")
        
        # Select and open MIDI device
        if MIDI_DEVICE_NAME:
            device_name = MIDI_DEVICE_NAME
        else:
            device_name = select_midi_device()
        
        if not device_name:
            print("No MIDI device available. Exiting.")
            return
        
        inport = mido.open_input(device_name)
        print(f"Opened MIDI input: {device_name}")
        
        if MIDI_CHANNEL:
            print(f"Listening for notes on MIDI channel {MIDI_CHANNEL}")
        else:
            print("Listening for notes on all MIDI channels")
        
        print("Play some notes on your MIDI device! Press Ctrl+C to exit.")
        
        # Main loop - listen for MIDI messages
        while True:
            msg = inport.receive()  # This blocks until a message is received
            
            note_number = process_midi_message(msg)
            if note_number:
                # Send note number to Feather M4
                message = f"{note_number}\n"
                bytes_written = ser.write(message.encode('utf-8'))
                ser.flush()  # Ensure data is sent immediately
                print(f"Sent note: {note_number} ({bytes_written} bytes)")
                
                # Small delay to prevent overwhelming the Feather
                time.sleep(0.01)
    
    except serial.SerialException as e:
        print(f"Serial error: {e}")
        print("Make sure the correct port is specified and the device is connected")
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Cleanup
        if inport:
            inport.close()
            print("MIDI input closed")
        if ser and ser.is_open:
            ser.close()
            print("Serial connection closed")

if __name__ == "__main__":
    print("=== MIDI to Feather M4 Bridge ===")
    
    # Show available ports for reference
    print("Scanning for available ports...")
    find_available_ports()
    print()
    
    midi_to_serial()