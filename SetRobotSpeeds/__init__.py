from vcApplication import *

def OnStart():
  cmd = loadCommand('SetRobotSpeeds', getApplicationPath() + 'SetRobotSpeeds.py')
  addMenuItem('VcTabTeach/Optimization', 'Set Robot Speeds', -1, 'SetRobotSpeeds')