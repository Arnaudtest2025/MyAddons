from vcApplication import *

Generic_Machine = '''Create a generic machine'''

localize = findCommand('netCommand')
localize.execute('SetLocalizationCommand', 'English', 'Python', 'GenericMachine', 'Text', 'Generic Machine')

def OnStart():
  iconuri = getCommandPath() + 'brand_red_electrification.svg'
  
  cmduri = getApplicationPath() + 'GenericMachine.py'
  cmd = loadCommand('GenericMachine',cmduri)
  addMenuItem(VC_MENU_MODELING_WIZARDS + '/My Add-On', "Generic Machine", -1, "GenericMachine", Generic_Machine, iconuri)