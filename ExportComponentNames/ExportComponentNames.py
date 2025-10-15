from vcCommand import *
import csv
import os

# Get references to the command, application, and simulation
cmd = getCommand()
app = cmd.Application
sim = cmd.Simulation

# This function runs when the addon is loaded
def OnStart():
    global export_path, export_button

    # Create a property to specify the export file path
    export_path = cmd.createProperty(VC_URI, 'Export CSV Path')

    # Create a button to trigger the export
    export_button = cmd.createProperty(VC_BUTTON, 'Export Component Names')
    export_button.OnChanged = export_component_names

    # Show the action panel in the UI
    executeInActionPanel()

# This function runs when simulation starts or stops
def SimulationOnStartStop(sim, IsRunning):
    cmd.Enabled = not IsRunning

sim.OnStartStop = SimulationOnStartStop

# This function exports all component names to a CSV file
def export_component_names(prop):
    # Remove 'file:///' prefix from the URI
    uri = export_path.Value[8:]
    if not uri.lower().endswith('.csv'):
        app.messageBox("Please specify a valid .csv file path.")
        return

    try:
        # Get all components in the layout
        components = app.Components

        # Open the CSV file and write the header and component names
        # Use binary mode 'wb' to avoid extra blank lines in Python 2
        with open(uri, 'wb') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['ComponentName'])  # Header
            for comp in components:
                writer.writerow([comp.Name])     # Each component name
        # Show a summary message
        app.messageBox("Exported {} component names to:\n{}".format(len(components), uri),
                       "Export Summary", VC_MESSAGE_BUTTONS_OK, 1)

    except Exception as e:
        app.messageBox("Error exporting component names:\n" + str(e))
