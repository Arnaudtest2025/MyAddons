from vcApplication import * 
  
def OnAppInitialized(): 
  cmduri = getApplicationPath() + 'import_cloud.py'
  cmd = loadCommand('import_cloud', cmduri)
  addMenuItem('VcTabHome/Import', 'Import cloud', -1, cmd.Name) 
