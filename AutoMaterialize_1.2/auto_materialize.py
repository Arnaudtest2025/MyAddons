from __future__ import with_statement
from vcCommand import *
from vcHelpers.Selection import *
import os.path, vcMatrix, vcVector

app = getApplication()

def first_state():
  global comp, node, prop1,prop2, prop3, prop4, prop5, prop6, prop7, prop8, prop9, prop10, prop11, del_prop1, del_prop2, del_prop3, del_prop4, del_prop5, frozenmaterialsprop, decimateprop
  cmd = getCommand()
  for p in cmd.Properties:
    deleteProperty(p)
  context = app.CurrentContext
  if context.Id != VC_CONTEXT_AUTHOR:
    'This command can be called from modeling context only'
    return
  comp = context.ActiveComponent
  node = context.ActiveNode
  #print comp, node
  if not comp:
    warning('Please select 1 Node and 1 Node only.')
    return
  group = 0
  if not node:
    node = comp
  title = createProperty(VC_STRING, 'Title')
  title.IsVisible = True
  title.Value = "My command title"

  i = 10
  materials = dict( [(x.Name, x) for x in app.Materials] )

  prop1 = createProperty('Ref<Material>','Material 1')
  prop1.Value = materials['red']
  prop1.IsVisible = True
  prop1.WritableWhenConnected = True
  prop1.WritableWhenDisconnected = True
  prop1.WritableWhenSimulating = True
  prop1.Group = i
  i += 10
  prop6 = createProperty(VC_STRING,'Size Limit 1')
  prop6.Value = '100'
  prop6.IsVisible = True
  prop6.Group = i
  i += 10
  prop2 = createProperty('Ref<Material>','Material 2')
  prop2.Value = materials['glass1']
  prop2.IsVisible = True
  prop2.WritableWhenConnected = True
  prop2.WritableWhenDisconnected = True
  prop2.WritableWhenSimulating = True
  prop2.Group = i
  i += 10
  prop7 = createProperty(VC_STRING,'Size Limit 2')
  prop7.Value = '200'
  prop7.IsVisible = True
  prop7.Group = i
  i += 10
  prop3 = createProperty('Ref<Material>','Material 3')
  prop3.Value = materials['glass1']
  prop3.IsVisible = True
  prop3.WritableWhenConnected = True
  prop3.WritableWhenDisconnected = True
  prop3.WritableWhenSimulating = True
  prop3.Group = i
  i += 10
  prop8 = createProperty(VC_STRING,'Size Limit 3')
  prop8.Value = '500'
  prop8.IsVisible = True
  prop8.Group = i
  i += 10
  prop4 = createProperty('Ref<Material>','Material 4')
  prop4.Value = materials['glass1']
  prop4.IsVisible = True
  prop4.WritableWhenConnected = True
  prop4.WritableWhenDisconnected = True
  prop4.WritableWhenSimulating = True
  prop4.Group = i
  i += 10
  prop9 = createProperty(VC_STRING,'Size Limit 4')
  prop9.Value = '1000'
  prop9.IsVisible = True
  prop9.Group = i
  i += 10
  prop5 = createProperty('Ref<Material>','Material 5')
  prop5.Value = materials['glass1']
  prop5.IsVisible = True
  prop5.WritableWhenConnected = True
  prop5.WritableWhenDisconnected = True
  prop5.WritableWhenSimulating = True
  prop5.Group = i
  i += 10
  prop10 = createProperty(VC_BUTTON,'Apply')
  prop10.IsVisible = True
  prop10.OnChanged = call_them_materials
  prop10.Group = i
  i += 10
  prop11 = createProperty(VC_BUTTON,'Reset Materials')
  prop11.IsVisible = True
  prop11.OnChanged = reset_them_materials
  prop11.Group = i
  i += 10
  del_prop1 = createProperty(VC_BUTTON,'Delete level 1')
  del_prop1.IsVisible = True
  del_prop1.OnChanged = delete_them_materials
  del_prop1.Group = i
  i += 10
  del_prop2 = createProperty(VC_BUTTON,'Delete level 2')
  del_prop2.IsVisible = True
  del_prop2.OnChanged = delete_them_materials
  del_prop2.Group = i
  i += 10
  del_prop3 = createProperty(VC_BUTTON,'Delete level 3')
  del_prop3.IsVisible = True
  del_prop3.OnChanged = delete_them_materials
  del_prop3.Group = i
  i += 10
  del_prop4 = createProperty(VC_BUTTON,'Delete level 4')
  del_prop4.IsVisible = True
  del_prop4.OnChanged = delete_them_materials
  del_prop4.Group = i
  i += 10
  del_prop5 = createProperty(VC_BUTTON,'Delete level 5')
  del_prop5.IsVisible = True
  del_prop5.OnChanged = delete_them_materials
  del_prop5.Group = i
  i += 10
  frozenmaterialsprop = createProperty(VC_STRING,'Frozen Materials')
  frozenmaterialsprop.Value = ''
  frozenmaterialsprop.IsVisible = True
  frozenmaterialsprop.Group = i
  i += 10
  decimateprop = createProperty(VC_REAL,'DecimateFactor')
  decimateprop.Value = -1
  decimateprop.IsVisible = True
  decimateprop.Group = i
  i += 10
  
  executeInActionPanel()


def reset_them_materials(arg):
  dematerialize(comp) 

def call_them_materials(arg):
  materialize(comp)   

def delete_them_materials(arg):
  if '1' in arg.Name: level = '1'
  elif '2' in arg.Name: level = '2'
  elif '3' in arg.Name: level = '3'
  elif '4' in arg.Name: level = '4'
  elif '5' in arg.Name: level = '5'
  materialProp = getProperty('Material %s' % level)
  #sel = app.getSelection(VC_SELECTION_COMPONENT)
  #for comp in sel.Objects:
  root = comp.RootFeature
  feas = root.Children
  # traverse whole feature tree
  while feas:
    fea = feas.pop(0) # take the first item from the list
    if fea.Type == VC_GEOMETRY:
      for g in fea.Geometry.GeometrySets:
        if g.Material and materialProp.Value and g.Material.Name == materialProp.Value.Name:
          fea.Geometry.deleteGeometrySet( g )
    feas.extend(fea.Children)
  comp.rebuild()
  app.render()

def dematerialize(comp):
  root = comp.RootFeature
  feas = root.Children
  a = 0
  # traverse whole feature tree and find hidden geometry features
  while feas:
    fea = feas.pop(0) #take the first item from the list
    if fea.Type == VC_GEOMETRY:
      #fea.collapse()
      for g in fea.Geometry.GeometrySets:
        if 'MaTeRiaL' in g.Name:
          mat_name_list = g.Name.split('MaTeRiaL')
          name, matname = mat_name_list[0:2]
          matrl = app.findMaterial(matname)
          g.Material = matrl
    feas.extend(fea.Children)
  comp.rebuild()
  app.render()


def materialize(comp):
  root = comp.RootFeature
  feas = root.Children
  a = 0
  # traverse whole feature tree and find hidden geometry features
  while feas:
    fea = feas.pop(0) #take the first item from the list
    if fea.Type == VC_GEOMETRY:
      #fea.collapse()
      for g in fea.Geometry.GeometrySets:
        #if g.Material and g.Material.Name in ['white','light_orange','clear_glass','dark_grey']:
        #  continue
        if compare_size('Size Limit 1', g):
          setMaterial( g, getProperty('Material 1').Value )
          if decimateprop.Value >= 0:
            g.decimate(decimateprop.Value, 5 )
        elif compare_size('Size Limit 2', g):
          setMaterial( g, getProperty('Material 2').Value )
          #g.decimate(0.75, 3 )
        elif compare_size('Size Limit 3', g):
          setMaterial( g, getProperty('Material 3').Value )
          #g.decimate(0.85, 3 )
        elif compare_size('Size Limit 4', g):
          setMaterial( g, getProperty('Material 4').Value )
          #g.decimate(0.95, 3 )
        else:
          setMaterial( g, getProperty('Material 5').Value )
          #g.decimate(0.95, 3 )
    feas.extend(fea.Children)
  comp.rebuild()
  app.render()


def compare_size(prop_name, g_set):
  ref_sizes = [float(x) for x in getProperty(prop_name).Value.split(',')]
  x = g_set.BoundDiagonal.X*2
  y = g_set.BoundDiagonal.Y*2
  z = g_set.BoundDiagonal.Z*2
  if len(ref_sizes) == 1:
    ref_size = ref_sizes[0]
    size = (x**2 + y**2 + z**2) ** 0.5
    return size < ref_size
  elif len(ref_sizes) == 3:
    ref_sizes.sort()
    compare_sizes = [x,y,z]
    compare_sizes.sort()
    return all( [ x<y for x,y in zip(compare_sizes,ref_sizes) ] )
  else:
    print 'Check the value for %s: the value must be three comma-separeted values or a single numeric value' % prop_name


def setMaterial(g,material):
  #global diag
  frozenmaterials = getProperty('Frozen Materials').Value
  frozenmaterials = [x.strip() for x in frozenmaterials.split(',')]
  if g.Material and g.Material.Name in frozenmaterials:
      return
  if not 'MaTeRiaL' in g.Name:
    if g.Material:
      matName = g.Material.Name
    else:
      matName = 'NONENONE'
  else:
    matName = 'NONENONE'
  g.Name += 'MaTeRiaL'+matName
  mm = app.findMaterial(material.Name)
  g.Material = mm

def warning(s):
  print 'Wizard error: %s' % s

addState( first_state )
