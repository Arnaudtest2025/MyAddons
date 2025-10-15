from vcApplication import *

Generic_Python = '''Create a generic python'''

localize = findCommand('netCommand')
localize.execute('SetLocalizationCommand', 'English', 'Python', 'GenericPython', 'Text', 'Generic Python')

def OnStart():
  iconuri = getCommandPath() + 'brand_red_electrification.svg'
  
  cmduri = getApplicationPath() + 'GenericPython.py'
  cmd = loadCommand('GenericPython',cmduri)
  addMenuItem(VC_MENU_MODELING_WIZARDS + '/My Add-On', "Generic Python", -1, "GenericPython", Generic_Python, iconuri)