from vcApplication import *

def OnStart():
    cmduri = getApplicationPath() + 'RenameComponentsByList.py'
    cmd = loadCommand("RenameComponentsByList", cmduri)
    addMenuItem('VcTabHome/CustomTools', "Rename Components by List", -1, "RenameComponentsByList")