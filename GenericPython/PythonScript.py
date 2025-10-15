from vcScript import *
app = getApplication()
comp = getComponent()
process = comp.findBehavioursByType(VC_PROCESSEXECUTOR)[0]
tnode = process.TransportNode

def OnReset():
  comp.ComponentCount = 0
  
def product_in(product, link, event_data):
  comp.ComponentCount = 1
  
def product_out(product, link):
  comp.ComponentCount = 0
  
tnode.OnProductArriving = product_in
tnode.OnProductLeaving = product_out