from vcApplication import *

def OnStart():
  cmduri = getApplicationPath() + 'enable_profiler.py'
  cmd = loadCommand("enable_profiler",cmduri)
  addMenuItem("VcTabHome/Profile", "Toggle Profiler OnOff", -1, "enable_profiler", "Toggle Simulation Event Profiler OnOff")

  
  cmduri = getApplicationPath() + 'dump_profiler_info.py'
  cmd = loadCommand("dump_profiler_info",cmduri)
  addMenuItem("VcTabHome/Profile", "Dump Profiling info", -1, "dump_profiler_info", "Dump Simulation Profiling info To File")

  cmduri = getApplicationPath() + 'analyze_geometry.py'
  cmd = loadCommand("analyze_all_geometries",cmduri)
  addMenuItem("VcTabHome/Profile", "Analyze Geometries", -1, "analyze_all_geometries", "Analyze all layout geometries")
