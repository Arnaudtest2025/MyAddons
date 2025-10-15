#-----
#By Tang
#
#-----
#Version 1.0
#-----
from vcApplication import *

def OnStart():
  cmduri = getApplicationPath() + 'CreatePropertiesToComps.py'
  cmd = loadCommand('CreatePropertiesToComps',cmduri)
  addMenuItem('VcTabAuthor/Modeling Toolbox', "Create Properties By List", -1, "CreatePropertiesToComps")