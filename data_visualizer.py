#!/usr/bin/env python3
"""
Water Quality Monitoring System - Data Visualizer

This script reads JSON data from the Arduino serial port and creates
real-time visualizations of temperature, turbidity, and pH values.

Requirements:
- Python 3.6+
- pyserial
- matplotlib
- numpy

Install dependencies: pip install pyserial matplotlib numpy
"""

import json
import time
import serial
import argparse
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque

# Default settings
DEFAULT_PORT = 'COM3'  # Change to your Arduino port
DEFAULT_BAUD = 9600
MAX_POINTS = 100  # Maximum number of points to display

# Initialize data structures
time_data = deque(maxlen=MAX_POINTS)
temp_data = deque(maxlen=MAX_POINTS)
turbidity_data = deque(maxlen=MAX_POINTS)
ph_data = deque(maxlen=MAX_POINTS)
alarm_data = deque(maxlen=MAX_POINTS)

# Setup the figure and subplots
def setup_plot():
    fig = plt.figure(figsize=(12, 8))
    fig.suptitle('Water Quality Monitoring System - Real-time Data', fontsize=16)
    
    # Temperature subplot
    ax1 = fig.add_subplot(311)
    ax1.set_ylabel('Temperature (°C)')
    ax1.set_ylim(0, 50)
    temp_line, = ax1.plot([], [], 'r-', label='Temperature')
    ax1.axhline(y=40, color='r', linestyle='--', alpha=0.3, label='Threshold')
    ax1.legend(loc='upper left')
    ax1.grid(True)
    
    # Turbidity subplot
    ax2 = fig.add_subplot(312)
    ax2.set_ylabel('Turbidity (NTU)')
    ax2.set_ylim(0, 1200)
    turbidity_line, = ax2.plot([], [], 'g-', label='Turbidity')
    ax2.axhline(y=1000, color='g', linestyle='--', alpha=0.3, label='Threshold')
    ax2.legend(loc='upper left')
    ax2.grid(True)
    
    # pH subplot
    ax3 = fig.add_subplot(313)
    ax3.set_ylabel('pH Level')
    ax3.set_xlabel('Time (s)')
    ax3.set_ylim(0, 14)
    ph_line, = ax3.plot([], [], 'b-', label='pH')
    ax3.axhline(y=6.5, color='b', linestyle='--', alpha=0.3, label='Min Threshold')
    ax3.axhline(y=8.5, color='b', linestyle='--', alpha=0.3, label='Max Threshold')
    ax3.legend(loc='upper left')
    ax3.grid(True)
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    
    return fig, (temp_line, turbidity_line, ph_line)

# Update function for animation
def update_plot(frame, ser, lines):
    temp_line, turbidity_line, ph_line = lines
    
    try:
        # Read data from serial port
        if ser.in_waiting:
            line = ser.readline().decode('utf-8').strip()
            try:
                # Parse JSON data
                data = json.loads(line)
                
                # Update data collections
                current_time = time.time()
                if not time_data:  # If empty, use current time as reference
                    reference_time = current_time
                else:
                    reference_time = time_data[0] - (len(time_data) * 2)  # Assuming 2s interval
                
                time_data.append(current_time - reference_time)
                temp_data.append(data['temperature'])
                turbidity_data.append(data['ntu'])
                ph_data.append(data['ph'])
                alarm_data.append(data['alarm'])
                
                # Update plot data
                temp_line.set_data(time_data, temp_data)
                turbidity_line.set_data(time_data, turbidity_data)
                ph_line.set_data(time_data, ph_data)
                
                # Adjust x-axis limits
                for ax in plt.gcf().get_axes():
                    ax.relim()
                    ax.autoscale_view(scalex=True, scaley=False)
                
                # Change background color if alarm is triggered
                for ax in plt.gcf().get_axes():
                    if data['alarm']:
                        ax.set_facecolor((1, 0.9, 0.9))  # Light red
                    else:
                        ax.set_facecolor((0.95, 0.95, 0.95))  # Light gray
                
                # Print data to console
                print(f"Time: {time_data[-1]:.1f}s | Temp: {data['temperature']}°C | "
                      f"Turbidity: {data['ntu']} NTU | pH: {data['ph']} | "
                      f"Alarm: {data['alarm']}")
                
            except json.JSONDecodeError:
                print(f"Invalid JSON data: {line}")
            except KeyError as e:
                print(f"Missing key in data: {e}")
    except serial.SerialException as e:
        print(f"Serial error: {e}")
        plt.close()
    
    return lines

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Water Quality Monitoring Data Visualizer')
    parser.add_argument('-p', '--port', default=DEFAULT_PORT, help='Serial port')
    parser.add_argument('-b', '--baud', type=int, default=DEFAULT_BAUD, help='Baud rate')
    args = parser.parse_args()
    
    try:
        # Open serial port
        ser = serial.Serial(args.port, args.baud)
        print(f"Connected to {args.port} at {args.baud} baud")
        
        # Allow time for serial connection to establish
        time.sleep(2)
        
        # Clear any initial data
        ser.flushInput()
        
        # Setup plot and animation
        fig, lines = setup_plot()
        ani = FuncAnimation(fig, update_plot, fargs=(ser, lines), interval=500)
        
        plt.show()
        
    except serial.SerialException as e:
        print(f"Error opening serial port: {e}")
    finally:
        # Close serial port if it was opened
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Serial port closed")

if __name__ == "__main__":
    main()