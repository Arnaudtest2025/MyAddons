from vcCommand import *

app = getApplication()

def give_geo_count(c):
  nodes = [c]
  data_count = 0
  while nodes:
    node = nodes.pop(0)
    own_kids = [x for x in node.Children if x.Component == c]
    nodes.extend( own_kids )
    data_count += sum(x.PolygonCount for x in node.Geometry.GeometrySets if x.Type == VC_TRIANGLESET)
  return data_count
  
def first_state():
  comps_and_datas = [ (x.Name, give_geo_count(x) ) for x in app.Components ]
  comps_and_datas.sort( key = lambda x: x[1], reverse = True )
  total = sum( x[1] for x in comps_and_datas )
  print '-'*99
  print 'Layout triangle count:'
  for i, (name, data_count) in enumerate(comps_and_datas):
    percentage = float(data_count)/total
    print "  %i. %s: %i  (%.1f%s)" % ( i+1, name, data_count, percentage*100, "%" )
    #print i+1,".", name, ", PolygonCount:", data_count, "  %.2f %" % cumulative
  if total > 99999:
    print 'Total triangle count (<Layout>): %i (%.3fM)' % (total, total/1000000.0)
  else:
    print 'Total triangle count in (<Layout>): %i' % (total)
addState(first_state)
