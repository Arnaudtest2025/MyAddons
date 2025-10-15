from vcApplication import *

  
def OnStart():
  cmduri = getApplicationPath() + 'ComponentTracking.py'
  cmd = loadCommand("ComponentTracking",cmduri)
  addMenuItem("VcTabHome/CameraView", "Tracking", -1, cmd.Name, 'Component Tracking', 'rCameraEditor')