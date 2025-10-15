from vcCommand import *
import os
import csv

cmd = getCommand()

def first_state():
    """
    Initializes the addon by creating a CSV file path property and an execute button.
    """
    global prop_csv, exx

    # Create a string property for CSV file path
    prop_csv = createProperty(VC_STRING, "CSVFilePath")
    prop_csv.Value = ""

    # Create a button to execute renaming
    exx = createProperty(VC_BUTTON, "Execute")
    exx.OnChanged = doexx

    # Show properties in the action panel
    executeInActionPanel()

def doexx(arg):
    """
    Reads the CSV file and renames components in the layout based on the mapping.
    Searches each component by its old name using app.findComponent().
    Displays only a final summary message after renaming.
    """
    global prop_csv
    app = getApplication()

    csv_path = prop_csv.Value

    # Validate CSV file path
    if not os.path.isfile(csv_path):
        app.messageBox("CSV file not found:\n" + csv_path)
        return

    # Read CSV mapping: old_name,new_name
    name_map = {}
    try:
        with open(csv_path, 'r') as f:  # Python 2 compatible
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 2:
                    old_name = row[0].strip()
                    new_name = row[1].strip()
                    if old_name and new_name:
                        name_map[old_name] = new_name
    except Exception as e:
        app.messageBox("Error reading CSV file:\n" + str(e))
        return

    # Rename components by searching each one by old name
    renamed_count = 0
    for old_name, new_name in name_map.items():
        comp = app.findComponent(old_name)
        if comp:
            comp.Name = new_name
            renamed_count += 1

    # Show final summary message
    app.messageBox("Renaming completed.\n{} components renamed.".format(renamed_count),
                   "Rename Summary", VC_MESSAGE_BUTTONS_OK, 1)


# Register the state
addState(first_state)
