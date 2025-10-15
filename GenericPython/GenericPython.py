# AddComponentCountScriptFromCSV_Debug.py
# Visual Components Addon: Adds a PythonScript behavior named "ComponentCount" to each component listed in a CSV file.
# Loads the script from PythonScript.py in the same directory.
# Prints debug info about file locations.
# Compatible with Python 2.7 (VC 4.x).

from __future__ import with_statement
from vcCommand import *
import os
import csv

cmd = getCommand()
app = cmd.Application
sim = cmd.Simulation

def OnStart():
    global csv_path, apply_button
    csv_path = cmd.createProperty(VC_URI, 'Select CSV File')
    apply_button = cmd.createProperty(VC_BUTTON, 'Add PythonScript')
    apply_button.OnChanged = add_python_script_to_components
    executeInActionPanel()

def SimulationOnStartStop(sim, isRunning):
    cmd.Enabled = not isRunning

sim.OnStartStop = SimulationOnStartStop

def add_python_script_to_components(prop):
    uri = csv_path.Value[8:]  # Remove 'file:///' prefix
    csv_dir = os.path.dirname(uri)

    if not os.path.isfile(uri):
        app.messageBox("CSV file not found.", "Error", VC_MESSAGE_BUTTONS_OK, 1)
        return

    addon_dir = os.path.dirname(__file__)
    # Remove 'file:///' prefix if present (Windows compatibility)
    if addon_dir.startswith('file:///'):
        addon_dir = addon_dir[8:]

    script_path = os.path.join(addon_dir, "PythonScript.py")
    if script_path.startswith('file:///'):
        script_path = script_path[8:]
  
    if not os.path.isfile(script_path):
        app.messageBox("PythonScript.py not found in addon directory.", "Error", VC_MESSAGE_BUTTONS_OK, 1)
        return
    try:
        with open(script_path, 'r') as f:
            script_code = f.read()
    except Exception as e:
        app.messageBox("Error reading PythonScript.py:\n" + str(e), "Error", VC_MESSAGE_BUTTONS_OK, 1)
        return

    try:
        with open(uri, 'r') as csvfile:
            reader = csv.reader(csvfile)
            try:
                next(reader)  # Skip header
            except:
                pass
            added_count = 0

            for row in reader:
                if not row or len(row) < 1:
                    continue
                comp_name = row[0].strip()
                comp = app.findComponent(comp_name)
                if not comp:
                    continue

                behavior_name = "ComponentCount"

                if comp.findBehaviour(behavior_name):
                    continue

                try:
                    script = comp.createBehaviour(VC_SCRIPT, behavior_name)
                    script.Script = script_code
                    added_count += 1

                except Exception as e:
                    print("Failed to add script to {}: {}".format(comp_name, e))
                    continue

        app.messageBox("PythonScript added to {} components.".format(added_count), "Success", VC_MESSAGE_BUTTONS_OK, 1)

    except Exception as e:
        app.messageBox("Error processing CSV file:\n" + str(e), "Error", VC_MESSAGE_BUTTONS_OK, 1)

addState(OnStart)
