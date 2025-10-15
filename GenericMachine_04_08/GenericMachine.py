from __future__ import with_statement
from vcCommand import *
from vcHelpers.Selection import *
import os.path, vcMatrix, vcVector
import sys

app = getApplication()

def first_state():
  global apply_button, context, comp, node, relative_filename, fpy, process_name, process_time, speed_losses, mtbf, mttr, enable_panel, minor, minor_freq, minor_length
  global link_name, joint_name, create_turn, number_positions, controller_name, table_diameter, test_visible, same_drop, relative_dirname, export, choice_export, panel

  context = app.CurrentContext
  comp = context.ActiveComponent
  node = context.ActiveNode

  process_name = createProperty(VC_STRING, 'Process Name')
  process_name.Value = 'DefaultProcess'

  process_time = createProperty(VC_STRING, 'Process Time (s)')
  process_time.Value = '20'

  fpy = createProperty(VC_STRING, 'FPY (%)')
  fpy.Value = '95'

  speed_losses = createProperty(VC_STRING, 'Speed Losses (%)')
  speed_losses.Value = '10'

  mtbf = createProperty(VC_STRING, 'MTBF (min)')
  mtbf.Value = '120'

  mttr = createProperty(VC_STRING, 'MTTR (min)')
  mttr.Value = '10'

  enable_panel = createProperty(VC_BOOLEAN, 'Enable OEE Calculation (resource consuming)')

  minor = createProperty(VC_BOOLEAN, 'Include minor stops')
  minor.Value = False
  minor.OnChanged = OnMinorChanged

  minor_freq = createProperty(VC_STRING, 'Minor stops frequency (min)')
  minor_freq.Value = '10'
  minor_freq.IsVisible = False

  minor_length = createProperty(VC_STRING, 'Minor stops duration (s)')
  minor_length.Value = '30'
  minor_length.IsVisible = False

  export = createProperty(VC_BOOLEAN, 'Export results in CSV file')
  export.Value = False
  export.OnChanged = OnExportChanged

  choice_export = createProperty(VC_STRING, 'Type of data to export in CSV', VC_PROPERTY_STEP)
  choice_export.StepValues = ['OEE calculations', 'Cycle times']
  choice_export.Value = 'OEE calculations'
  choice_export.IsVisible = False

  create_turn = createProperty(VC_BOOLEAN, 'Create turn table')
  create_turn.Value = False
  create_turn.OnChanged = OnCreateChanged

  number_positions = createProperty(VC_STRING, 'Number of positions of turn table')
  number_positions.Value = '2'
  number_positions.IsVisible = False

  link_name = createProperty(VC_STRING, 'Name of the turn table link')
  link_name.Value = 'Link_1'
  link_name.IsVisible = False

  joint_name = createProperty(VC_STRING, 'Name of the turn table joint')
  joint_name.Value = 'J1'
  joint_name.IsVisible = False

  controller_name = createProperty(VC_STRING, 'Name of servo controller')
  controller_name.Value = 'ServoController'
  controller_name.IsVisible = False

  table_diameter = createProperty(VC_STRING, 'Diameter of turn table')
  table_diameter.Value = '500'
  table_diameter.IsVisible = False

  same_drop = createProperty(VC_BOOLEAN, 'Same entry and exit point')
  same_drop.Value = False
  same_drop.IsVisible = False

  apply_button = createProperty(VC_BUTTON,'Apply')
  apply_button.IsVisible = True 
  apply_button.OnChanged = create_generic

  dirname = os.path.dirname(__file__)
  filename = os.path.join(dirname, 'PythonScript.py')
  relative_filename = filename.replace('file:///','')
  relative_dirname = dirname.replace('file:///','') 

  executeInActionPanel()

def OnMinorChanged(arg):
  minor_freq.IsVisible = minor.Value
  minor_length.IsVisible = minor.Value

def OnCreateChanged(arg):
  number_positions.IsVisible = create_turn.Value
  link_name.IsVisible = create_turn.Value
  joint_name.IsVisible = create_turn.Value
  controller_name.IsVisible = create_turn.Value
  table_diameter.IsVisible = create_turn.Value
  same_drop.IsVisible = create_turn.Value

def OnExportChanged(arg):
  choice_export.IsVisible = export.Value

def create_generic(arg):
  out_variable = 360 - (360/int(number_positions.Value))

  #beginning of creating properties
  prop1 = comp.createProperty(VC_STRING,'ResourceApproach',VC_PROPERTY_STEP)
  prop1.StepValues = ['Left','Right','Back','Front']
  prop1.Value = 'Front'
  prop1.ChangeOnRebuild = True

  prop2 = comp.createProperty(VC_MATRIX,'ResourceOffset')
  mtx = vcMatrix.new() 
  mtx.translateAbs(-500,0,0)
  prop2.Value = mtx
  prop2.ChangeOnRebuild = True

  prop3 = comp.createProperty(VC_BOOLEAN, 'ShowResourceLocation')
  prop3.Value = True
  prop3.ChangeOnRebuild = True

  prop_green = comp.createProperty(VC_BOOLEAN, 'GreenLight')
  prop_green.IsVisible = False

  prop_yellow =comp.createProperty(VC_BOOLEAN, 'YellowLight')
  prop_yellow.IsVisible = False

  prop_red = comp.createProperty(VC_BOOLEAN, 'RedLight')
  prop_red.IsVisible = False

  prop4 = comp.createProperty(VC_REAL,'SetUp::ProcessTime')
  prop4.Quantity = 'Time'
  prop4.Value = float(process_time.Value)

  prop5 = comp.createProperty(VC_REAL,'SetUp::FPY')
  prop5.Quantity = 'Percentage'
  prop5.Value = float(fpy.Value)/100

  prop6 = comp.createProperty(VC_REAL,'SetUp::SpeedLosses')
  prop6.Quantity = 'Percentage'
  prop6.Value = float(speed_losses.Value)/100

  prop7 = comp.createProperty(VC_REAL,'SetUp::MTBF')
  prop7.Quantity = 'Time'
  prop7.Magnitude = 100.0
  prop7.Value = float(mtbf.Value)*60

  prop8 = comp.createProperty(VC_REAL,'SetUp::MTTR')
  prop8.Quantity = 'Time'
  prop8.Magnitude = 100.0
  prop8.Value = float(mttr.Value)*60

  prop_minor = comp.createProperty(VC_BOOLEAN, 'SetUp::IncludeMinorStops')
  prop_minor.Value = minor.Value
  prop_minor.WritableWhenSimulating = False

  prop_minorFreq = comp.createProperty(VC_REAL, 'SetUp::MinorStopsFrequency')
  prop_minorFreq.Quantity = 'Time'
  prop_minorFreq.Magnitude = 100.0
  prop_minorFreq.Value = float(minor_freq.Value)*60

  prop_minorLength = comp.createProperty(VC_REAL, 'SetUp::MinorStopsDuration')
  prop_minorLength.Quantity = 'Time'
  prop_minorLength.Value = float(minor_length.Value)

  prop9 =  comp.createProperty(VC_STRING,'Frequencies::FrequenciesNature',VC_PROPERTY_STEP)
  prop9.StepValues = ['None','After number of parts','After quantity of time']

  prop10 = comp.createProperty(VC_INTEGER,'Frequencies::AfterParts')
  prop10.Value = 10

  prop11 = comp.createProperty(VC_REAL,'Frequencies::AfterTime')
  prop11.Quantity = 'Time'
  prop11.Magnitude = 60.0
  prop11.Value = 300

  prop12 = comp.createProperty(VC_REAL,'Frequencies::FrequencyDuration')
  prop12.Quantity = 'Time'
  prop12.Magnitude = 60.0
  prop12.Value = 60

  prop_enable = comp.createProperty(VC_BOOLEAN,'Output::EnableOEECalculation')
  prop_enable.Value = enable_panel.Value

  prop_first = comp.createProperty(VC_BOOLEAN, 'Output::CalculateOEEAfterFirstPart')
  prop_first.WritableWhenSimulating = False
  prop_first.Value = False
  
  prop13 = comp.createProperty(VC_REAL,'Output::Availability')
  prop13.WritableWhenConnected = False
  prop13.WritableWhenDisconnected = False
  prop13.Quantity = 'Percentage'
  
  prop14 = comp.createProperty(VC_REAL,'Output::Performance')
  prop14.WritableWhenConnected = False
  prop14.WritableWhenDisconnected = False
  prop14.Quantity = 'Percentage'

  prop15 = comp.createProperty(VC_REAL,'Output::QualityRate')
  prop15.WritableWhenConnected = False
  prop15.WritableWhenDisconnected = False
  prop15.Quantity = 'Percentage'

  prop16 = comp.createProperty(VC_REAL,'Output::OEE')
  prop16.WritableWhenConnected = False
  prop16.WritableWhenDisconnected = False
  prop16.Quantity = 'Percentage'

  prop17 = comp.createProperty(VC_INTEGER,'Output::PartsProcessed')
  prop17.WritableWhenConnected = False
  prop17.WritableWhenDisconnected = False

  prop18 = comp.createProperty(VC_INTEGER,'Output::PartsDefected')
  prop18.WritableWhenConnected = False
  prop18.WritableWhenDisconnected = False

  prop19 = comp.createProperty(VC_REAL,'Output::TimeBetweenTwoParts')
  prop19.WritableWhenConnected = False
  prop19.WritableWhenDisconnected = False
  prop19.Quantity = 'Time'

  prop20 = comp.createProperty(VC_REAL, 'Output::MinTimeBetweenParts')
  prop20.WritableWhenConnected = False
  prop20.WritableWhenDisconnected = False
  prop20.Quantity = 'Time'

  prop21 = comp.createProperty(VC_REAL, 'Output::MaxTimeBetweenParts')
  prop21.WritableWhenConnected = False
  prop21.WritableWhenDisconnected = False
  prop21.Quantity = 'Time'

  prop22 = comp.createProperty(VC_REAL, 'Output::MeanTimeBetweenTwoParts')
  prop22.WritableWhenConnected = False
  prop22.WritableWhenDisconnected = False
  prop22.Quantity = 'Time'

  prop_export = comp.createProperty(VC_BOOLEAN, 'Export::ExportInCSV')
  prop_export.Value = export.Value

  prop_choice = comp.createProperty(VC_STRING, 'Export::DataType', VC_PROPERTY_STEP)
  prop_choice.StepValues = ['OEE calculations', 'Cycle times']
  prop_choice.Value = choice_export.Value
  prop_choice.WritableWhenConnected = prop_export.Value
  prop_choice.WritableWhenDisconnected = prop_export.Value
  prop_choice.WritableWhenSimulating = False

  name_prop = comp.createProperty(VC_STRING, 'Export::FileName')
  name_prop.Value = 'Report_' + comp.Name
  name_prop.WritableWhenConnected = prop_export.Value
  name_prop.WritableWhenDisconnected = prop_export.Value
  name_prop.WritableWhenSimulating = False

  if create_turn.Value == True:
    prop_mtbf = comp.createProperty(VC_REAL, 'MTBF_next')
    prop_mtbf.IsVisible = False
    prop_mtbf.Quantity = 'Time'

    prop_freqtime = comp.createProperty(VC_REAL, 'FreqTime_next')
    prop_freqtime.IsVisible = False
    prop_freqtime.Quantity = 'Time'
    prop_freqtime.Value = prop11.Value

    prop_freqpart = comp.createProperty(VC_INTEGER, 'FreqPart_next')
    prop_freqpart.IsVisible = False
    prop_freqpart.Value = prop10.Value

    for i in range (1,int(number_positions.Value) + 1):
      transported = comp.createProperty(VC_BOOLEAN, 'Transported' + str(i) + 'Out')
      transported.Value = False
      transported.IsVisible = False

  #end of creating properties

  #beginning of creating behaviours
  if comp.findBehaviour('Statistics') == None:
    stats = comp.createBehaviour(VC_STATISTICS,'Statistics')
    states =  [('Warmup', 1), ('Break', 2), ('Setup', 1), ('Idle', 3), ('Busy', 4), ('Blocked', 5), ('Broken', 6), ('Repair', 7)]
    stats.States = states
  else:
    stats = comp.findBehaviour('Statistics')

  if create_turn.Value == True:
    turn_link = comp.findNode(link_name.Value)
    if turn_link == None:
      print('Please enter a valid link name or create a link for your turn table.')
      sys.exit()
  else:
    number_positions.Value = '1'

  for i in range (1,int(number_positions.Value) + 1):
    if number_positions.Value == '1':
      if comp.findBehaviour('ComponentContainer' + str(i) + '__HIDE__') == None:
        container = comp.createBehaviour(VC_COMPONENTCONTAINER, 'ComponentContainer' + str(i) + '__HIDE__')
      else:
        container = comp.findBehaviour('ComponentContainer' + str(i) + '__HIDE__')

      if comp.findFeature('ConveyorLevel') == None:
        conveyor_level = comp.RootFeature.createFeature(VC_TRANSFORM,'ConveyorLevel')
      else:
        conveyor_level = comp.findFeature('ConveyorLevel')

      if comp.findFeature('MainFrame') == None:
        placement_frame = conveyor_level.createFeature(VC_FRAME,'MainFrame')
        mtx = vcMatrix.new() 
        mtx.translateAbs(0,0,900)
        placement_frame.FramePositionMatrix = mtx
      else:
        placement_frame = comp.findFeature('MainFrame')
    else:
      if comp.findBehaviour('ComponentContainer' + str(i) + '__HIDE__') == None:
        container = turn_link.createBehaviour(VC_COMPONENTCONTAINER, 'ComponentContainer' + str(i) + '__HIDE__')
      else:
        container = turn_link.findBehaviour('ComponentContainer' + str(i) + '__HIDE__')

      if turn_link.findFeature('PlacementFrame' + str(i)) == None:
        placement_frame = turn_link.RootFeature.createFeature(VC_FRAME, 'PlacementFrame' + str(i))
        mtx = vcMatrix.new()
        mtx.rotateAbsZ((360/int(number_positions.Value))*(i-1))
        mtx.translateRel(300,0,0)
        placement_frame.PositionMatrix = mtx
      else:
        placement_frame = turn_link.findFeature('PlacementFrame' + str(i))
      

    container.Statistics = stats

    if comp.findBehaviour('TransportNode' + str(i)) == None:
      transport_node = comp.createBehaviour(VC_TRANSPORTNODE,'TransportNode' + str(i))
      transport_node.ComponentContainer = container

      transport_node.DefaultProductPositionFrame = placement_frame
      transport_node.VisualPositionFrame = placement_frame
    else:
      transport_node = comp.findBehaviour('TransportNode' + str(i))

    if comp.findBehaviour('ProcessExecutor' + str(i) + '__HIDE__') == None:
      proc_executor = comp.createBehaviour(VC_PROCESSEXECUTOR, 'ProcessExecutor' + str(i) + '__HIDE__')
    else:
      proc_executor = comp.findBehaviour('ProcessExecutor' + str(i) + '__HIDE__')

    proc_executor.TransportNode = transport_node

    if len(proc_executor.Processes) == 0:
      default_process = proc_executor.addProcess(process_name.Value)
    else:
      proc_executor.deleteProcess(proc_executor.Processes[0])
      default_process = proc_executor.addProcess(process_name.Value)

  

  #beginning of creating process
    var1 = default_process.createProperty(VC_BOOLEAN,'WarmUpDone')
    var2 = default_process.createProperty(VC_REAL,'MTBF_next')
    var3 = default_process.createProperty(VC_REAL,'ActualProcessTime')
    var4 = default_process.createProperty(VC_REAL,'FreqTime_next')
    var5 = default_process.createProperty(VC_INTEGER,'FreqPart_next')
    var6 = default_process.createProperty(VC_REAL,'LastPartTime')
    var7 = default_process.createProperty(VC_REAL, 'minor_next')

    If1 = default_process.addStatement(VC_STATEMENT_PROCESSIF)
    If1.Condition = 'WarmUpDone == False'

    assign1 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign1.TargetProperty = 'Output::PartsDefected'
    assign1.ValueExpression = 0

    assign2 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign2.TargetProperty = 'Output::PartsProcessed'
    assign2.ValueExpression = 0

    assign3 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign3.TargetProperty = 'Output::Availability'
    assign3.ValueExpression = 0
  
    assign4 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign4.TargetProperty = 'Output::QualityRate'
    assign4.ValueExpression = 0

    assign5 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign5.TargetProperty = 'Output::Performance'
    assign5.ValueExpression = 0

    assign6 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign6.TargetProperty = 'Output::OEE'
    assign6.ValueExpression = 0

    assign7 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign7.TargetProperty = 'Output::TimeBetweenTwoParts'
    assign7.ValueExpression = 0

    if create_turn.Value == True:
      assign_transported = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
      assign_transported.TargetProperty = 'Transported' + str(i) + 'Out'
      assign_transported.ValueExpression = 'True'

    assign8 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign8.TargetProperty = 'MTBF_next'
    assign8.ValueExpression = 'uniform(0,0.5,1.5)*SetUp::MTBF'

    assign_minor = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign_minor.TargetProperty = 'minor_next'
    assign_minor.ValueExpression = 'uniform(0,0.5,1.5)*SetUp::MinorStopsFrequency'

    assign9 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign9.TargetProperty = 'WarmUpDone'
    assign9.ValueExpression = 'True'

    assign10 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign10.TargetProperty = 'FreqTime_next'
    assign10.ValueExpression = 'Frequencies::AfterTime'

    assign11 = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign11.TargetProperty = 'FreqPart_next'
    assign11.ValueExpression = 'Frequencies::AfterParts'

    assign_min = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign_min.TargetProperty = 'Output::MinTimeBetweenParts'
    assign_min.ValueExpression = 0
    
    assign_max = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign_max.TargetProperty = 'Output::MaxTimeBetweenParts'
    assign_max.ValueExpression = 0

    assign_mean = If1.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign_mean.TargetProperty = 'Output::MeanTimeBetweenTwoParts'
    assign_mean.ValueExpression = 0

    assign = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'GreenLight'
    assign.ValueExpression = 'True'

    assign = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'YellowLight'
    assign.ValueExpression = 'False'

    assign = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'RedLight'
    assign.ValueExpression = 'False'

    stats1 =  default_process.addStatement(VC_STATEMENT_SETSTATISTICSSTATE)
    stats1.Statistics = 'Statistics'
    stats1.State = 'Idle'

    if create_turn.Value == True:
      wait1 = default_process.addStatement(VC_STATEMENT_WAITPROPERTYCONDITION)
      wait1.VariableName = joint_name.Value
      if i != 1:
        wait1.Properties[3].Value = str((360/int(number_positions.Value))*(int(number_positions.Value)-(i-1)))  #Not the right way
      else:
        wait1.Properties[3].Value = '0'

    transport_in = default_process.addStatement(VC_STATEMENT_TRANSPORTIN)

    flow1 = default_process.addStatement(VC_STATEMENT_SETSTATISTICSFLOW)
    flow1.Statistics = 'Statistics'
    flow1.ProductVariableName = 'ProductIn'
    flow1.FlowDirection  = 'Enter'

    stats2 =  default_process.addStatement(VC_STATEMENT_SETSTATISTICSSTATE)
    stats2.Statistics = 'Statistics'
    stats2.State = 'Busy'

    assign11 = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign11.TargetProperty = 'ActualProcessTime'
    assign11.ValueExpression = 'uniform(0,1-SetUp::SpeedLosses,1+SetUp::SpeedLosses) * SetUp::ProcessTime'

    delay1 = default_process.addStatement(VC_STATEMENT_PROCESSDELAY)
    delay1.TimeSource = 1
    delay1.Expression = 'ActualProcessTime'

    if create_turn.Value == True:
      wait1 = default_process.addStatement(VC_STATEMENT_WAITPROPERTYCONDITION)
      if i != int(number_positions.Value):
        wait1.VariableName = 'Transported' + str(i+1) + 'Out'
      else:
        wait1.VariableName = 'Transported1Out'

      wait1.Properties[3].Value = 'True' #Not the usual way to do it but there is a bug here

      move_joint = default_process.addStatement(VC_STATEMENT_MOVEJOINT)
      controller = comp.findBehaviour(controller_name.Value)
      if controller == None:
        print('Please enter a valid name for your controller or create a controller for your turn table.')
        sys.exit()
      move_joint.Controller = controller
      try:
        move_joint.Joint = joint_name.Value
      except:
        print('Please enter a valid joint name for your turn table/make sure your joint is linked to your controller.')
        sys.exit()
      move_joint.TargetValue = joint_name.Value + ' + ' + str(360/int(number_positions.Value))
      move_joint.MotionTime = 1
      
      if i == 2:
        move_joint = default_process.addStatement(VC_STATEMENT_MOVEJOINT)
        controller = comp.findBehaviour(controller_name.Value)
        if controller == None:
          print('Please enter a valid name for your controller or create a controller for your turn table.')
          sys.exit()
        move_joint.Controller = controller
        try:
          move_joint.Joint = joint_name.Value
        except:
          print('Please enter a valid joint name for your turn table/make sure your joint is linked to your controller.')
          sys.exit()
        move_joint.TargetValue = '0'
        move_joint.MotionTime = 0

    if_minor = default_process.addStatement(VC_STATEMENT_PROCESSIF)
    if_minor.Condition = 'SetUp::IncludeMinorStops == True'

    if_passed = if_minor.ThenScope.addStatement(VC_STATEMENT_PROCESSIF)
    if_passed.Condition = 'SimTime() > minor_next'

    delay_minor = if_passed.ThenScope.addStatement(VC_STATEMENT_PROCESSDELAY)
    delay_minor.TimeSource = 1
    delay_minor.Expression = 'SetUp::MinorStopsDuration'
 
    assign_minor = if_passed.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign_minor.TargetProperty = 'minor_next'
    assign_minor.ValueExpression = 'SimTime() + uniform(0,0.5,1.5)*SetUp::MinorStopsFrequency'

    If2 = default_process.addStatement(VC_STATEMENT_PROCESSIF)
    If2.Condition = 'uniform(0,0,1) > SetUp::FPY'

    assign12 = If2.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign12.TargetProperty = 'Output::PartsDefected'
    assign12.ValueExpression = 'Output::PartsDefected + 1'

    stats3 =  default_process.addStatement(VC_STATEMENT_SETSTATISTICSSTATE)
    stats3.Statistics = 'Statistics'
    stats3.State = 'Blocked'

    if create_turn.Value == True:
      wait1 = default_process.addStatement(VC_STATEMENT_WAITPROPERTYCONDITION)
      wait1.VariableName = joint_name.Value
      if same_drop.Value == True:
        wait1.Properties[3].Value = str((360/int(number_positions.Value))*(int(number_positions.Value)-(i-1)))
      else:
        wait1.Properties[3].Value = str(360-i*(360/int(number_positions.Value)))   #Not the right way
      #out_variable = out_variable + 360/int(number_positions.Value)  
      #if out_variable == 360:
        #out_variable = 0

    assign13 = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign13.TargetProperty = 'Output::PartsProcessed'
    assign13.ValueExpression = 'Output::PartsProcessed + 1'

    transport_out = default_process.addStatement(VC_STATEMENT_TRANSPORTOUT)

    flow2 = default_process.addStatement(VC_STATEMENT_SETSTATISTICSFLOW)
    flow2.Statistics = 'Statistics'
    flow2.ProductVariableName = 'ProductIn'
    flow2.FlowDirection  = 'Leave'

    assign14 = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign14.TargetProperty = 'Output::TimeBetweenTwoParts'
    assign14.ValueExpression = 'SimTime() - LastPartTime'

    if_max = default_process.addStatement(VC_STATEMENT_PROCESSIF)
    if_max.Condition = 'Output::TimeBetweenTwoParts > Output::MaxTimeBetweenParts'
    
    max = if_max.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    max.TargetProperty = 'Output::MaxTimeBetweenParts'
    max.ValueExpression = 'Output::TimeBetweenTwoParts'

    if_min = if_max.ElseScope.addStatement(VC_STATEMENT_PROCESSIF)
    if_min.Condition = 'Output::TimeBetweenTwoParts < Output::MinTimeBetweenParts'

    min = if_min.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    min.TargetProperty = 'Output::MinTimeBetweenParts'
    min.ValueExpression = 'Output::TimeBetweenTwoParts'

    assign15 = default_process.addStatement(VC_STATEMENT_SETPROPERTY)
    assign15.TargetProperty = 'LastPartTime'
    assign15.ValueExpression = 'SimTime()'

    If3 = default_process.addStatement(VC_STATEMENT_PROCESSIF)
    If3.Condition = 'Frequencies::FrequenciesNature == "After number of parts"'

    If7 = If3.ThenScope.addStatement(VC_STATEMENT_PROCESSIF)
    If7.Condition = 'Output::PartsProcessed >= FreqPart_next'

    stats4 = If7.ThenScope.addStatement(VC_STATEMENT_SETSTATISTICSSTATE)
    stats4.Statistics = 'Statistics'
    stats4.State = 'Repair'

    assign = If7.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'GreenLight'
    assign.ValueExpression = 'False'

    assign = If7.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'YellowLight'
    assign.ValueExpression = 'True'

    assign = If7.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'RedLight'
    assign.ValueExpression = 'False'

    delay2 = If7.ThenScope.addStatement(VC_STATEMENT_PROCESSDELAY)
    delay2.TimeSource = 1
    delay2.Expression = 'Frequencies::FrequencyDuration'

    assign16 = If7.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign16.TargetProperty = 'FreqPart_next'
    assign16.ValueExpression = 'Output::PartsProcessed + Frequencies::AfterParts'

    If4 = If3.ElseScope.addStatement(VC_STATEMENT_PROCESSIF)
    If4.Condition = 'Frequencies::FrequenciesNature == "After quantity of time"'

    If5 = If4.ThenScope.addStatement(VC_STATEMENT_PROCESSIF)
    If5.Condition = 'SimTime() > FreqTime_next'

    stats5 = If5.ThenScope.addStatement(VC_STATEMENT_SETSTATISTICSSTATE)
    stats5.Statistics = 'Statistics'
    stats5.State = 'Repair'

    assign = If5.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'GreenLight'
    assign.ValueExpression = 'False'

    assign = If5.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'YellowLight'
    assign.ValueExpression = 'True'

    assign = If5.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'RedLight'
    assign.ValueExpression = 'False'

    delay3 = If5.ThenScope.addStatement(VC_STATEMENT_PROCESSDELAY)
    delay3.TimeSource = 1
    delay3.Expression = 'Frequencies::FrequencyDuration'

    assign17 = If5.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign17.TargetProperty = 'FreqTime_next'
    assign17.ValueExpression = 'SimTime() + Frequencies::AfterTime'

    If6 = default_process.addStatement(VC_STATEMENT_PROCESSIF)
    If6.Condition = 'SimTime() > MTBF_next'

    assign = If6.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'GreenLight'
    assign.ValueExpression = 'False'

    assign = If6.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'YellowLight'
    assign.ValueExpression = 'False'

    assign = If6.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign.TargetProperty = 'RedLight'
    assign.ValueExpression = 'True'

    stats6 = If6.ThenScope.addStatement(VC_STATEMENT_SETSTATISTICSSTATE)
    stats6.Statistics = 'Statistics'
    stats6.State = 'Broken'

    delay4 = If6.ThenScope.addStatement(VC_STATEMENT_PROCESSDELAY)
    delay4.TimeSource = 1
    delay4.Expression = 'SetUp::MTTR'

    assign18 = If6.ThenScope.addStatement(VC_STATEMENT_SETPROPERTY)
    assign18.TargetProperty = 'MTBF_next'
    assign18.ValueExpression = 'SimTime() + uniform(0,0.5,1.5)*SetUp::MTBF'
    #end of creating process

  if comp.findBehaviour('PythonScript') == None:
    script = comp.createBehaviour(VC_SCRIPT,'PythonScript')
    text_file = open(relative_filename, 'r')
    data = text_file.read()
    text_file.close()

    script.Script = data
  else:
    script = comp.findBehaviour('PythonScript')

  prop9.Value = 'None'
  #end of creating behaviours
  
  #beginning of creating geometry
  resource_location = comp.RootFeature.createFeature(VC_TRANSFORM,'ResourceLocation_Transform')

  res_matrix = resource_location.createFeature(VC_TRANSFORM,'ResMatrixTransform')
  res_matrix.Expression = 'ResourceOffset'
  
  resource_frame = res_matrix.createFeature(VC_FRAME,'ResourceLocation')

  switch = res_matrix.createFeature(VC_SWITCH,'Switch')
  switch.Choice = 'ShowResourceLocation'
  
  wedge = switch.createFeature(VC_WEDGE,'Wedge')
  wedge.Material = 'magenta_matte'
  wedge.BiggerLength =  50
  wedge.SmallerLength =  0
  wedge.BiggerHeight =  50
  wedge.SmallerHeight =  0
  wedge.Width = 5
  wedge.MirrorBack = False
  wedge.MirrorDown = True

  transform_5 = switch.createFeature(VC_TRANSFORM,'Transform_5_1')

  if comp.findFeature('Block_1') == None:
    block = transform_5.createFeature(VC_BLOCK,'Block_1')
    block.Material= 'black_smoke_glass'
    block.Length = 56
    block.Width =  14
    block.Height = 1
    mtx = vcMatrix.new() 
    mtx.rotateAbsZ(-135)
    mtx.translateAbs(32.574,0.005,0) 
    block.PositionMatrix = mtx

    block = transform_5.createFeature(VC_BLOCK,'Block_2')
    block.Material= 'black_smoke_glass'
    block.Length = 70
    block.Width =  14
    block.Height = 1
    mtx = vcMatrix.new() 
    mtx.rotateAbsZ(135)
    mtx.translateAbs(52.373,0.005,0) 
    block.PositionMatrix = mtx

    cylinder = transform_5.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'black_smoke_glass' 
    cylinder.Radius = 10
    cylinder.Height = 1
    cylinder.StartSweep = 0
    cylinder.EndSweep = 360
    cylinder.Sections = 12  

    lights_link = comp.createNode(VC_NODE,'Lights')
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,2388)
    lights_link.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'transp_green' 
    cylinder.Radius = 35
    cylinder.Height = 57
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,113)
    cylinder.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'transp_yellow' 
    cylinder.Radius = 35
    cylinder.Height = 57
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,170)
    cylinder.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'transp_red' 
    cylinder.Radius = 35
    cylinder.Height = 57
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,227)
    cylinder.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'white' 
    cylinder.Radius = 20
    cylinder.Height = 57*3
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,113)
    cylinder.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'aluminium' 
    cylinder.Radius = 35
    cylinder.Height = 10
    cylinder.Sections = 243

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'aluminium' 
    cylinder.Radius = 12
    cylinder.Height = 100
    cylinder.Sections = 243

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'aluminium' 
    cylinder.Radius = 32
    cylinder.Height = 20
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,89.146)
    cylinder.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'aluminium' 
    cylinder.Radius = 36
    cylinder.Height = 5
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,109.146)
    cylinder.PositionMatrix = mtx

    cylinder = lights_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder_1')
    cylinder.Material = 'aluminium' 
    cylinder.Radius = 35
    cylinder.Height = 10
    cylinder.Sections = 243
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,284.5)
    cylinder.PositionMatrix = mtx

    cone = lights_link.RootFeature.createFeature(VC_CONE,'Cone')
    cone.Material = 'aluminium' 
    cone.BottomRadius = 35
    cone.TopRadius = 6
    cone.Height = 15
    cone.Sections = 24
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,10)
    cone.PositionMatrix = mtx

    cone = lights_link.RootFeature.createFeature(VC_CONE,'Cone')
    cone.Material = 'aluminium' 
    cone.BottomRadius = 32
    cone.TopRadius = 6
    cone.Height = 8
    cone.Sections = 24
    mtx = vcMatrix.new() 
    mtx.rotateAbsX(-180)
    mtx.rotateAbsZ(180)
    mtx.translateAbs(0,0,89.146)
    cone.PositionMatrix = mtx

    cone = lights_link.RootFeature.createFeature(VC_CONE,'Cone')
    cone.Material = 'aluminium' 
    cone.BottomRadius = 35
    cone.TopRadius = 6
    cone.Height = 15
    cone.Sections = 24
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,294.5)
    cone.PositionMatrix = mtx
    cone.Visible = False
    cone.Visible = True

    green_link = lights_link.createNode(VC_NODE,'Green')
    green_link.JointType = VC_JOINTTYPE_CUSTOM
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,113)
    green_link.PositionMatrix = mtx
    green_link.JointExpression = 'GreenLight?Tx(0):Sx(0).Sy(0).Sz(0)'

    cylinder = green_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder')
    cylinder.Material = 'green' 
    cylinder.Radius = 36
    cylinder.Height = 57
    cylinder.Sections = 24

    yellow_link = lights_link.createNode(VC_NODE,'Yellow')
    yellow_link.JointType = VC_JOINTTYPE_CUSTOM
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,170)
    yellow_link.PositionMatrix = mtx
    yellow_link.JointExpression = 'YellowLight?Tx(0):Sx(0).Sy(0).Sz(0)'

    cylinder = yellow_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder')
    cylinder.Material = 'yellow' 
    cylinder.Radius = 36
    cylinder.Height = 57
    cylinder.Sections = 24

    red_link = lights_link.createNode(VC_NODE,'Red')
    red_link.JointType = VC_JOINTTYPE_CUSTOM
    mtx = vcMatrix.new() 
    mtx.translateAbs(0,0,227)
    red_link.PositionMatrix = mtx
    red_link.JointExpression = 'RedLight?Tx(0):Sx(0).Sy(0).Sz(0)'

    cylinder = red_link.RootFeature.createFeature(VC_CYLINDER,'Cylinder')
    cylinder.Material = 'red' 
    cylinder.Radius = 36
    cylinder.Height = 57
    cylinder.Sections = 24
  #end of creating geometry

    transport_in.ResourcePositionFrame = resource_frame
    transport_out.ResourcePositionFrame = resource_frame

  #we must rebuild and render or the geometry will not show as expected
  comp.rebuild()
  app.render()

  print('Your generic machine was created with success!')

addState(first_state)

