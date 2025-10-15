from vcApplication import *

def OnStart():
  cmduri = getApplicationPath() + 'RenameRunning.py'
  cmd = loadCommand("RenameRunning",cmduri)
  addMenuItem('VcTabHome/CustomTools', "Rename Running Number", -1, "RenameRunning") 

  #addMenuItem('VcTabHome/My group', 'ProductManager', -1, 'ProductManager')
  #addMenuItem('VcTabAuthor/My group', 'ProductManager', -1, 'ProductManager')
  #addMenuItem('VcTabHome/VcRibbonShow', 'say hello', -1, 'cmdHello')
  #addMenuItem('VcProgramStatements/ProgramStatements', 'say hello', -1, 'cmdHello')
  #addMenuItem('VcTabDrawing' + '/My group', "say hello", -1, "cmdHello")
  #addMenuItem('VcTabTeach' + '/My group', "say hello", -1, "cmdHello")
  #addMenuItem('VcTabAuthor' + '/My group', "say hello", -1, "cmdHello")
  #addMenuItem('VcConfigureQuickmenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthor3DContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcTeach3DContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcConfigure3DContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcDrawing3DContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewBehaviorsContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewPropertiesContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewRobotFramesContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewFeaturesContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewNodesContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewToolContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem('VcAuthorTreeViewBasesContextMenu', "say hello", -1, "cmdHello")
  #addMenuItem(VC_MENU_MODELING_WIZARDS + '/My Category', 'say hello', -1, 'cmdHello')