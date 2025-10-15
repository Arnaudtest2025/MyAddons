from vcCommand import *
import csv
import os

# Get references to the command, application, and simulation
cmd = getCommand()
app = cmd.Application
sim = cmd.Simulation

# Called when the addon is loaded
def OnStart():
    global path, btn_click

    # Create a property to select the CSV file
    path = cmd.createProperty(VC_URI, 'Select CSV')

    # Create a button to apply properties from the CSV
    btn_click = cmd.createProperty(VC_BUTTON, 'Apply Properties')
    btn_click.OnChanged = apply_properties_from_csv

    # Show the action panel in the UI
    executeInActionPanel()

# Called when simulation starts or stops
def SimulationOnStartStop(sim, IsRunning):
    cmd.Enabled = not IsRunning

sim.OnStartStop = SimulationOnStartStop

# Main function to read CSV and apply properties
def apply_properties_from_csv(prop):
    uri = path.Value[8:]  # Remove 'file:///' prefix

    if not os.path.isfile(uri):
        return  # Exit if file not found

    try:
        with open(uri, 'r') as csvfile:
            reader = csv.reader(csvfile)
            next(reader)  # Skip header row
            updated_components = 0

            for row in reader:
                if len(row) < 6:
                    continue  # Skip incomplete rows

                # Read and clean values from CSV
                comp_name = row[0].strip()
                prop_name = row[1].strip()
                prop_type = row[2].strip()
                prop_value = row[3].strip()
                rebuild = row[4].strip().lower() == 'true'
                update_sim = row[5].strip().lower() == 'true'
                step_values = row[6].strip() if len(row) > 6 else ''

                # Find the component in the layout
                comp = app.findComponent(comp_name)
                if not comp:
                    continue

                # Determine property type and convert value
                try:
                    if prop_type == 'Boolean':
                        vc_type = VC_BOOLEAN
                        value = prop_value.lower() == 'true'
                    elif prop_type == 'String':
                        vc_type = VC_STRING
                        value = prop_value
                    elif prop_type == 'Integer':
                        vc_type = VC_INTEGER
                        value = int(prop_value)
                    elif prop_type == 'Real':
                        vc_type = VC_REAL
                        value = float(prop_value)
                    else:
                        continue
                except:
                    continue

                # Parse dropdown values if provided
                use_step = False
                parsed_values = []
                if vc_type == VC_STRING and step_values:
                    try:
                        cleaned_values = step_values.strip()
                        if (cleaned_values.startswith('"') and cleaned_values.endswith('"')) or \
                           (cleaned_values.startswith("'") and cleaned_values.endswith("'")):
                            cleaned_values = cleaned_values[1:-1]
                        parsed_values = [v.strip() for v in cleaned_values.split(',') if v.strip()]
                        if parsed_values and all(isinstance(v, str) for v in parsed_values):
                            use_step = True
                    except:
                        pass

                # Create or update the property
                try:
                    prop_obj = comp.getProperty(prop_name)
                    if not prop_obj:
                        if vc_type == VC_STRING and use_step:
                            prop_obj = comp.createProperty(vc_type, prop_name, VC_PROPERTY_STEP)
                        else:
                            prop_obj = comp.createProperty(vc_type, prop_name)

                    prop_obj.Value = value
                    prop_obj.ChangeOnRebuild = rebuild
                    prop_obj.ChangeOnUpdate = update_sim

                    if vc_type == VC_STRING and use_step:
                        prop_obj.StepValues = parsed_values

                    updated_components += 1
                except:
                    continue

            # Show summary message
            app.messageBox("Properties applied to {} components.".format(updated_components),
                           "Property Import Summary", VC_MESSAGE_BUTTONS_OK, 1)

    except Exception as e:
        app.messageBox("Error processing CSV file:\n" + str(e))
