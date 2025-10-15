from vcCommand import *
from vcHelpers.Selection import *
app = getApplication()


# feature types that may include triangles
triangled_features = [VC_BLOCK,
                      VC_CONE,
                      VC_CYLINDER,
                      VC_GEOMETRY,
                      VC_SPHERE,
                      VC_WEDGE]


def get_geo_count(f):
  if f.Type == VC_GEOMETRY:
    return sum(x.PolygonCount for x in f.Geometry.GeometrySets if x.Type == VC_TRIANGLESET)
  elif f.Type == VC_BLOCK:
    return 12
  elif f.Type in [VC_CYLINDER, VC_CONE]:
    count = 0
    if f.Caps:
      count += int(evl(f,'Sections'))*2
    count += int(evl(f,'Sections'))*2
    return count
  elif f.Type == VC_SPHERE:
    count = 0
    if evl(f,'EndSweep') - evl(f,'StartSweep') < 360 and f.Caps:
      count = evl(f,'Spans')*2
    count += (int(evl(f,'Spans'))*2-2)*int(evl(f,'Sections'))
    return count
  elif f.Type == VC_WEDGE:
    if f.MirrorBack and f.MirrorDown:
      count = 28
    elif f.MirrorBack or f.MirrorDown:
      count = 20
    else:
      count = 16
    return count


def evl(feature,prop_name):
  return feature.getProperty(prop_name).CalculatedValue


def count_clones( f, comp ):
  '''
  Counts how many times the given geometry is cloned in the feature tree.
  Also checks if the geometry is extruded, revolved and mirrored as that increases the total amount of triangles.
  '''
  clone_count = 1
  safety_runner = 0
  extruded, revolved, mirrored = False, False, False
  if f.Type == 'Root':
    clone_count = -1
  while f.Parent.Type != 'Root' or safety_runner>400:
    safety_runner += 1
    f = f.Parent
    if f.Type in [VC_LINEARCLONE, VC_ANGULARCLONE]:
      try:
        clone_count *= evl(f,'Count')
      except:
        clone_count = -1
    elif f.Type == VC_EXTRUDE:
      extruded = True
    elif f.Type == VC_MIRROR:
      mirrored = True
    elif f.Type == VC_REVOLVE:
      revolved = True
  return [clone_count, extruded, revolved, mirrored]


def first_state():
  global props_dict
  comp = app.CurrentContext.ActiveComponent
  if not comp:
    print 'Error: Set a component active by selecting it or one of its features.'
    return
  nodes = [x for x in getGivenComponentsNodes(comp) if x.Component == comp]
  props_dict = dict( (x.Name, x.Value) for x in comp.Properties )
  print '-'*99
  print 'Triangle Count: "%s"' % comp.Name
  poly_count = 0
  for node in nodes:
    for geoset in node.Geometry.GeometrySets:
      if geoset.Type in [VC_TRIANGLESET]:
        poly_count += geoset.PolygonCount
  features = [x for n in nodes for x in getGivenNodesFeatures(n)]
  features = [x for x in features if x.Type in triangled_features]
  feas_and_datas = [ (x.Name, get_geo_count(x), count_clones( x, comp ) ) for x in features ]
  feas_and_datas.sort( key = lambda x: x[1], reverse = True )
  for i, (name, data_count, clones) in enumerate(feas_and_datas):
    # data count per feature (index; feature name; triangle count)
    line_string = '  %4i. %s: %i ' % (i+1, name, data_count)
    clone_count, extruded, revolved, mirrored = clones
    # Additional data per line if the geometry is cloned, extruded, revolved or mirrored. 
    # The triangle count per feature excludes the additional triangles that these operations adds
    additional_data = ''
    if clone_count == -1:
      additional_data += '(Clones x N/A) '
    elif clone_count > 1:
      additional_data += '(Clones x %i) ' % clone_count
    if extruded:
      additional_data += '(Extruded)'
    if revolved:
      additional_data += '(Revolved)'
    if mirrored:
      additional_data += '(Mirrored)'
    print line_string + additional_data
  if poly_count > 99999:
    print 'Total triangle count ("%s"): %i (%.3fM)' % (comp.Name, poly_count, poly_count/1000000.0) #large numbers add the info in Millions for easy reading
  else:
    print 'Total triangle count ("%s"): %i ' % (comp.Name, poly_count)


addState(first_state)

