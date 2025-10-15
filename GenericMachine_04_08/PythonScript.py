from vcScript import *
import math

app = getApplication()
sim = getSimulation()
sm = app.SelectionManager
comp = getComponent()
stats = comp.findBehaviour("Statistics")

import csv


export_prop = comp.getProperty('Export::ExportInCSV')
choice_prop = comp.getProperty('Export::DataType')
name_prop = comp.getProperty('Export::FileName')

uri = app.LayoutPath.rsplit('\\',1)[0] + '\\' + name_prop.Value + '.csv'

if export_prop.Value == True:
  csv_file =  open(uri, 'wb')

ref_time = sim.SimTime

###  LOCATION HANDLING ###
DIR_MAP = {
  'Front': 180.0,
  'Left': 90.0,
  'Back': 0.0,
  'Right': 270.0
}

def OnStart():
  global path, uri

  global choice_prop

  global export_prop
  
  global csv_file, csv_writer

  export_prop = comp.getProperty('Export::ExportInCSV')
  choice_prop = comp.getProperty('Export::DataType')
  name_prop = comp.getProperty('Export::FileName')

  uri = app.LayoutPath.rsplit('\\',1)[0] + '\\' + name_prop.Value + '.csv'

  if export_prop.Value == True:
    csv_file =  open(uri, 'wb')
    csv_writer = csv.writer(csv_file, delimiter = ',')
    
    if choice_prop.Value == 'OEE calculations':
      csv_writer.writerow(['Simulation Time (s)', 'Availability (%)', 'Performance (%)', 'Quality Rate (%)', 'OEE (%)'])
    else:
      csv_writer.writerow(['PartNumber','Simulation Time (s)','Last Part Time (s)'])

def OnReset():
  if export_prop.Value == True:
    csv_file.close()  

def OnRun():
  global time_between, processed_prop
  
  oee_calculation = comp.getProperty('Output::EnableOEECalculation')
  
  processed_prop = comp.getProperty('Output::PartsProcessed')
  processed_prop.OnChanged = CalculateOEEFirstPart
  
  calculate_after = comp.getProperty('Output::CalculateOEEAfterFirstPart')
  
  defected_prop = comp.getProperty('Output::PartsDefected')
  quality_prop = comp.getProperty('Output::QualityRate')
  performance_prop = comp.getProperty('Output::Performance')
  availability_prop = comp.getProperty('Output::Availability')
  process_time = comp.getProperty('SetUp::ProcessTime')
  total_parts = comp.getProperty('Output::PartsProcessed')
  ooe_prop = comp.getProperty('Output::OEE')
  time_between = comp.getProperty('Output::TimeBetweenTwoParts')
  time_between.OnChanged = CalculateMeanTime
  while True:
    delay(sim.Statistics.SamplingInterval + 0.000000000001)
    if oee_calculation.Value == True:
      if processed_prop.Value > 0:
        if calculate_after.Value == True:
          quality_prop.Value = 1.0 - float(defected_prop.Value) / float(processed_prop.Value)
          availability_prop.Value = 1.0 - ((stats.getSystemTime(VC_STATISTICS_BROKEN)/(sim.SimTime - ref_time)) / 100.0) - ((stats.getSystemTime(VC_STATISTICS_REPAIR)/(sim.SimTime - ref_time)) / 100.0)
          performance_prop.Value = process_time.Value*total_parts.Value / (stats.TotalStateTime - ref_time*availability_prop.Value)
          ooe_prop.Value = quality_prop.Value*performance_prop.Value*availability_prop.Value
        else:
          quality_prop.Value = 1.0 - float(defected_prop.Value) / float(processed_prop.Value)
          availability_prop.Value = 1.0 - (stats.FailedPercentage / 100.0) - (stats.RepairPercentage / 100.0)
          performance_prop.Value = process_time.Value*total_parts.Value / (stats.TotalStateTime*availability_prop.Value)
          ooe_prop.Value = quality_prop.Value*performance_prop.Value*availability_prop.Value
      if export_prop.Value == True:
        if choice_prop.Value == 'OEE calculations':
          csv_writer.writerow([sim.SimTime, availability_prop.Value*100, performance_prop.Value*100, quality_prop.Value*100, ooe_prop.Value*100])

def CalculateMeanTime(arg):
  mean_time = comp.getProperty('Output::MeanTimeBetweenTwoParts')
  total_parts = comp.getProperty('Output::PartsProcessed')
  if total_parts.Value >= 2:
    mean_time.Value = (mean_time.Value*(total_parts.Value - 2) + time_between.Value)/(total_parts.Value - 1)
  if export_prop.Value == True:
    if choice_prop.Value == 'Cycle times':
      csv_writer.writerow([total_parts.Value, sim.SimTime, time_between.Value])
  
def CalculateOEEFirstPart(arg):
  global ref_time
  if processed_prop.Value == 1: 
    ref_time = sim.SimTime
  
 
def direction_changed(dir_p):
  orig_mtx = offset_p.Value # type: vcMatrix
  a = math.degrees(math.atan2(orig_mtx.P.Y, orig_mtx.P.X))
  if a < 0:
    a += 360

  min_diff = 400.0
  for i in (0.0, 90.0, 180.0, 270.0, 360.0):
    d = abs(i - a)
    if d < min_diff:
      min_diff = d
      side_a = i
  diff = DIR_MAP[dir_p.Value] - side_a
  orig_mtx.rotateAbsZ(diff)
  offset_p.Value = orig_mtx

offset_p = comp.getProperty('ResourceOffset')
approach_p = comp.getProperty('ResourceApproach')
approach_p.OnChanged = direction_changed

def update_frequencies_type(prop):
  after_part_prop = comp.getProperty('Frequencies::AfterParts')
  after_time_prop = comp.getProperty('Frequencies::AfterTime')
  if prop.Value == 'After number of parts':
    after_part_prop.WritableWhenConnected = True
    after_part_prop.WritableWhenDisconnected = True
    after_time_prop.WritableWhenConnected = False
    after_time_prop.WritableWhenDisconnected = False
  elif prop.Value == 'After quantity of time':
    after_part_prop.WritableWhenConnected = False
    after_part_prop.WritableWhenDisconnected = False
    after_time_prop.WritableWhenConnected = True
    after_time_prop.WritableWhenDisconnected = True
  else:
    after_part_prop.WritableWhenConnected = False
    after_part_prop.WritableWhenDisconnected = False
    after_time_prop.WritableWhenConnected = False
    after_time_prop.WritableWhenDisconnected = False

frequencies_nature_prop = comp.getProperty('Frequencies::FrequenciesNature')
frequencies_nature_prop.OnChanged = update_frequencies_type
  
def update_export(prop):
  global choice_prop
  choice_prop = comp.getProperty('Export::DataType')

  path_prop = comp.getProperty('Export::FileName')
  if prop.Value == True:
    choice_prop.WritableWhenConnected = True
    choice_prop.WritableWhenDisconnected = True
    path_prop.WritableWhenConnected = True
    path_prop.WritableWhenDisconnected = True
  else:
    choice_prop.WritableWhenConnected = False
    choice_prop.WritableWhenDisconnected = False
    path_prop.WritableWhenConnected = False
    path_prop.WritableWhenDisconnected = False
  


export_prop = comp.getProperty('Export::ExportInCSV')
export_prop.OnChanged = update_export

