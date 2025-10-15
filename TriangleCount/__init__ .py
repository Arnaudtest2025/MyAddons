from vcApplication import *

def OnStart():
  iconuri = getCommandPath() + 'tri_count.svg'

  cmduri = getApplicationPath() + 'TriangleCountLayout.py'
  cmd = loadCommand('cmdTriangleCountLayout',cmduri)
  addMenuItem('VcAuthor3DContextMenu', "Triangle Count Layout", -1, "cmdTriangleCountLayout", iconuri)

  cmduri = getApplicationPath() + 'TriangleCountComponent.py'
  cmd = loadCommand('cmdTriangleCountComponent',cmduri) 
  addMenuItem('VcAuthor3DContextMenu', "Triangle Count Component", -1, "cmdTriangleCountComponent", iconuri)