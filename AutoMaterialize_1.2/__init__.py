from vcApplication import *

Auto_Materialize = '''Help to reduce geometry size'''

localize = findCommand('netCommand')
localize.execute('SetLocalizationCommand', 'English', 'Python', 'auto_materialize', 'Text', 'Auto Materialize')

def OnStart():
  cmduri = getApplicationPath() + 'auto_materialize.py'
  cmd = loadCommand("auto_materialize",cmduri)
  addMenuItem(VC_MENU_MODELING_WIZARDS + '/My Add-On', "Auto Materialize", -1, "auto_materialize", Auto_Materialize)  
  
