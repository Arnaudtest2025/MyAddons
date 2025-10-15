from vcCommand import *
from vcHelpers.Application import *
import vcVector
import os


app = getApplication()
sim = app.getSimulation()
snap = app.findCommand('interactiveSnap') 

finalized = False


def MyRender(foobar):
  global diag, attach_eye, lock_view, look_from, look_at, comp
  sel = app.SelectionManager.getSelection(VC_SELECTION_COMPONENT)
  try:
    if comp:
      camera = app.findCamera()
      origin = comp.WorldPositionMatrix
      
      atX = vcVector.new(origin.N) * comp.BoundDiagonal.X * (look_at.Value.X/100.0)
      atY = vcVector.new(origin.O) * comp.BoundDiagonal.Y * (look_at.Value.Y/100.0)
      atZ = vcVector.new(origin.A) * comp.BoundDiagonal.Z * (look_at.Value.Z/100.0)
      if attach_eye.Value:
        camera.Coi = origin.P + atX + atY + atZ
      eye = vcVector.new(camera.Eye)
      camera.Coi = origin.P + atX + atY + atZ
      camera.Eye = eye
      if lock_view.Value == True:
        fromX = vcVector.new(origin.N) * comp.BoundDiagonal.X * (look_from.Value.X/100.0)
        fromY = vcVector.new(origin.O) * comp.BoundDiagonal.Y * (look_from.Value.Y/100.0)
        fromZ = vcVector.new(origin.A) * comp.BoundDiagonal.Z * (look_from.Value.Z/100.0)
        camera.Eye = origin.P + fromX + fromY + fromZ
  except:
    print 'Not able to track component with the given parameters.'

def StartStop(foobar):
  global diag, navi_status, lock_view, start_stop
  if navi_status.Value == 'OFF':
    start_stop.Name = 'Stop'
    navi_status.Value = 'RUNNING'
    lock_view.Value = False
    app.OnRender = MyRender
    print 'Component tracking started.'
  else:
    start_stop.Name = 'Start' 
    navi_status.Value = 'OFF'
    lock_view.Value = False
    app.OnRender = None
    print 'Component tracking stopped.'


def ShowHideProps(hide):
  global diag, look_from
  props = [ look_from]
  for prop in props:
    if hide:
      prop.IsVisible = True
    else:
      prop.IsVisible = False


def OnAttachCameraChanged(arg):
  global look_at, lock_view, attach_eye
  if not finalized:
    return
  if arg.Value:
    lock_view.WritableWhenDisconnected = True
    lock_view.WritableWhenConnected = True
  else:
    lock_view.WritableWhenDisconnected = False
    lock_view.WritableWhenConnected = False
  

def OnLockViewChanged(arg):
  global diag, attach_eye
  if not finalized:
    return
  camera = app.findCamera() 
  eyeV = vcVector.new(5000,5000,2000) 
  coiV = vcVector.new(1500,500,0) 
  if arg.Value:
    ShowHideProps(True)
    attach_eye.WritableWhenDisconnected = False
    attach_eye.WritableWhenConnected = False
  else:
    ShowHideProps(False)
    attach_eye.WritableWhenDisconnected = True
    attach_eye.WritableWhenConnected = True


def ChangeComponent(newcomp):
  global comp, ref_comp, navi_status
  comp = newcomp
  ref_comp.Value = newcomp.Name
  status_warning = ''
  if navi_status.Value == 'OFF':
    status_warning = ' Press Start to start tracking.'
  print 'Component to be tracked: "{}".{}'.format(newcomp.Name,status_warning)


def TargetPicked(arg):
  global snap
  ChangeComponent(snap.TargetNode.Component)


def OnPickComponent(arg):
  global snap 
  snap.clear() 
  snap.OnTargetSet = TargetPicked 
  print 'Pick component in 3D.' 
  snap.execute() 


def OnUseSelectedComponent(arg):
  sel = app.SelectionManager.getSelection(VC_SELECTION_COMPONENT)
  if sel:
    if len(sel) > 1 and finalized:
      print 'Warning: Multiple components selected. Select only one component.'
    ChangeComponent(sel[0])


def first_state():
  global diag, navi_status, attach_eye, lock_view, look_from, look_at, finalized, ref_comp, comp, start_stop
  app.OnRender = None
  diag = getDialog( Caption = 'Component Tracking' )
  ref_comp = diag.addProperty('ComponentToTrack', VC_STRING, None)
  ref_comp.WritableWhenDisconnected = False
  ref_comp.WritableWhenConnected = False

  selected_comp = diag.addProperty('Track selected component', VC_BUTTON, OnUseSelectedComponent)
  pick_comp = diag.addProperty('Pick Component from 3D', VC_BUTTON, OnPickComponent) 

  look_at = diag.addProperty('CenterOfInterestOffset', VC_VECTOR)
  look_at.Quantity = "Distance"
  
  attach_eye = diag.addProperty('AttachCamera', VC_BOOLEAN, OnAttachCameraChanged)
  attach_eye.Value = True
  lock_view = diag.addProperty('LockCameraPosition', VC_BOOLEAN, OnLockViewChanged)
  #look_from_X = diag.addProperty('EYE_X', VC_REAL)
  #look_from_Y = diag.addProperty('EYE_Y', VC_REAL)
  look_from = diag.addProperty('CameraEyeOffset', VC_VECTOR)
  look_from.Quantity = "Distance"
  look_from.Value = vcVector.new(-1000,-1000,1000)
  start_stop = diag.addProperty('Start', VC_BUTTON, StartStop)
  navi_status = diag.addProperty('Status', VC_STRING, None)
  navi_status.Value = 'OFF'
  navi_status.WritableWhenDisconnected = False
  navi_status.WritableWhenConnected = False

  # Set the selected component as default component to track 
  OnUseSelectedComponent('foobar')
  ShowHideProps(False)
  diag.show()
  finalized = True

addState( first_state )
