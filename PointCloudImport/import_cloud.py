from vcCommand import *

app = getApplication()

def OnStart():
  open_dialog = app.findCommand('dialogOpen')
  open_dialog.OnPostExecute = read_file
  open_dialog.Param_3 = 'ASCII Point Cloud (*.pts)|*.pts'
  open_dialog.execute()


def read_file(open_dialog):
  open_dialog.OnPostExecute = None
  if not open_dialog.Param_2:
    return
  path = open_dialog.Param_1[8:]
  
  comp = app.findComponent('cloud')
  if comp:
    app.deleteComponent(comp)
  comp = app.createComponent()
  comp.Name = 'cloud'
  feat = comp.RootFeature.createFeature(VC_GEOMETRY, 'cloud')
  point_set = feat.Geometry.createGeometrySet(VC_POINTSET)
  point_set.ColorConfiguration = VC_COLOR_CONFIGURATION_RGBA
  point_set.PointSize = 3.0
  
  with open(path, 'r') as file:
    for line in file:
      line = line.replace('\n','')
      args = line.split(' ')
      try:
        x = float(args[0]) * 1000.0
        y = float(args[1]) * 1000.0
        z = float(args[2]) * 1000.0
        
        r = float(args[4]) / 255.0
        g = float(args[5]) / 255.0
        b = float(args[6]) / 255.0
        
        point_set.addPoint(x, y, z, r, g, b)
      except:
        continue
  #endwith
  
  point_set.update()
  comp.rebuild()
  app.render()