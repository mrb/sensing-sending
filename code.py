# Write your code here :-)
# Write your code here :-)
import board
import digitalio
import time
from adafruit_motorkit import MotorKit
from adafruit_motor import stepper
import sys
import supervisor

led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

kit = MotorKit(i2c=board.I2C(), address=0x60)
kit2 = MotorKit(i2c=board.I2C(), address=0x65)

# Buffer to accumulate incoming data
buffer = ""

print("Waiting for MIDI note data...")

while True:
    if supervisor.runtime.serial_bytes_available:
        try:
            # Read one character at a time
            char = sys.stdin.read(1)
            if char:
                buffer += char

                # Process complete lines (ending with newline)
                if '\n' in buffer:
                    line = buffer.strip()
                    buffer = ""  # Clear buffer

                    if line:  # Make sure it's not empty
                        led.value = True
                        print(f"Received: '{line}'")

                        try:
                            note_number = int(line)

                            # Motor control based on note numbers
                            if note_number == 44:  # F#4
                                for i in range(100):
                                    kit2.motor1.throttle = i/100.0
                            elif note_number == 45:  # F#4
                                for i in range(100):
                                    kit2.motor2.throttle = i/100.0
                            elif note_number == 46:  # F#4
                                for i in range(100):
                                    kit.motor1.throttle = i/100.0
                            elif note_number == 47:  # F#4
                                for i in range(100):
                                    kit.motor2.throttle = i/100.0
                            elif note_number == 48:  # F#4
                                for i in range(500):
                                    kit2.motor1.throttle = i/500.0
                            elif note_number == 49:  # F#4
                                for i in range(500):
                                    kit2.motor2.throttle = i/500.0
                            elif note_number == 50:  # F#4
                                for i in range(500):
                                    kit.motor1.throttle = i/500.0
                            elif note_number == 51:  # F#4
                                for i in range(500):
                                    kit.motor2.throttle = i/500.0
                            elif note_number == 52:  # F#4
                                kit2.motor2.throttle = 0.0
                            elif note_number == 53:  # F#4
                                kit2.motor2.throttle = 0.3
                            elif note_number == 54:  # F#4
                                kit2.motor2.throttle = 0.5
                            elif note_number == 55:  # F#4
                                kit2.motor2.throttle = 0.9
                            elif note_number == 56:  # F#4
                                kit2.motor1.throttle = 0.0
                            elif note_number == 57:  # F#4
                                kit2.motor1.throttle = 0.3
                            elif note_number == 58:  # F#4
                                kit2.motor1.throttle = 0.5
                            elif note_number == 59:  # F#4
                                kit2.motor1.throttle = 0.9
                            elif note_number == 60:  # F#4
                                kit.motor1.throttle = 0.0
                            elif note_number == 61:  # F#4
                                kit.motor1.throttle = 0.3
                            elif note_number == 62:  # F#4
                                kit.motor1.throttle = 0.5
                            elif note_number == 63:  # F#4
                                kit.motor1.throttle = 0.9
                            elif note_number == 64:  # F#4
                                kit.motor2.throttle = 0.0
                            elif note_number == 65:  # F#4
                                kit.motor2.throttle = 0.3
                            elif note_number == 66:  # F#4
                                kit.motor2.throttle = 0.5
                            elif note_number == 67:  # F#4
                                kit.motor2.throttle = 0.9
                            elif note_number == 68:
                                for i in range(50):
                                    kit2.stepper2.onestep(direction=stepper.FORWARD, style=stepper.DOUBLE)
                            elif note_number == 69:  # G4
                                for i in range(50):
                                    kit.stepper2.onestep(direction=stepper.FORWARD, style=stepper.DOUBLE)
                            elif note_number == 70:
                                for i in range(50):
                                    kit2.stepper2.onestep(direction=stepper.BACKWARD, style=stepper.DOUBLE)
                            elif note_number == 71:  # G4
                                for i in range(50):
                                    kit.stepper2.onestep(direction=stepper.BACKWARD, style=stepper.DOUBLE)
                            elif note_number == 72:
                                for i in range(100):
                                    kit2.stepper2.onestep(direction=stepper.FORWARD, style=stepper.DOUBLE)
                            elif note_number == 73:  # G4
                                for i in range(100):
                                    kit.stepper2.onestep(direction=stepper.FORWARD, style=stepper.DOUBLE)
                            elif note_number == 74:
                                for i in range(100):
                                    kit2.stepper2.onestep(direction=stepper.BACKWARD, style=stepper.DOUBLE)
                            elif note_number == 75:  # G4
                                for i in range(100):
                                    kit.stepper2.onestep(direction=stepper.BACKWARD, style=stepper.DOUBLE)
                            elif note_number == 76:
                                for i in range(200):
                                    kit2.stepper2.onestep(direction=stepper.FORWARD, style=stepper.SINGLE)
                            elif note_number == 77:  # G4
                                for i in range(200):
                                    kit.stepper2.onestep(direction=stepper.FORWARD, style=stepper.SINGLE)
                            else:
                                print(f"Note {note_number} - no action assigned")

                        except ValueError:
                            print(f"Invalid note number: '{line}'")

                        led.value = False

        except Exception as e:
            print(f"Error reading data: {e}")
            buffer = ""  # Clear buffer on error

    time.sleep(0.01)  # Smaller delay for more responsive reading
