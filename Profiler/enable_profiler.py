from vcCommand import *

app = getApplication()

def process():
    if app.Simulation.ProfilingEnabled:
        app.Simulation.ProfilingEnabled = False
        print "Simulation Profiling disabled"
    else:
        app.Simulation.ProfilingEnabled = True
        print "Simulation Profiling enabled"
    

addState( process )
