from vcCommand import *
import vcMatrix, vcVector
from vcHelpers.Selection import *

cmd = getCommand()

def first_state(): 
  global exx, prop1, prop2, prop3, prop4, sel, app
  app = cmd.Application 
  sel = app.SelectionManager
  prop1 = createProperty(VC_STRING, "Name")
  prop2 = createProperty(VC_INTEGER, "StartingNumber")
  prop3 = createProperty(VC_INTEGER, "NumberDigits")


  exx = createProperty(VC_BUTTON, "Execute")
  exx.OnChanged = doexx
  executeInActionPanel()

def doexx(arg):  
  global exx, prop1, prop2, prop3, prop4, sel, app
  currentselection = sel.getSelection(VC_SELECTION_COMPONENT)

  number = prop2.Value
  name = prop1.Value
  for comp in currentselection:
    numberstri = str(number)
    zerotimes = prop3.Value - len(numberstri)
    namefull = name + zerotimes*"0" + numberstri 
    comp.Name = namefull
    number+=1

addState( first_state )