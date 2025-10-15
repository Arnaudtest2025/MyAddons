from vcApplication import *

def OnStart():
    cmduri = getApplicationPath() + 'ExportComponentNames.py'
    cmd = loadCommand("ExportComponentNames", cmduri)
    addMenuItem('VcTabHome/CustomTools', "Export Component Names", -1, "ExportComponentNames")