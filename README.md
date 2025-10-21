# Visual Components Python API — Guide for MyAddons (Python 2.7, English)

This guide documents the Visual Components Python API calls used in the public repository `Arnaudtest2025/MyAddons`, restricted to the API usages actually present in the repo. All examples are written to be compatible with Python 2.7 and include inline comments explaining each line or block. Where repository extracts are included, they are annotated (comments only) and preserved in Python 2.7 style.

Notes about Python 2.7 compatibility used in this guide
- print statements use Python 2 syntax: `print 'text'`.
- file I/O with the `csv` module uses binary modes `'rb'` and `'wb'` to avoid extra blank lines on Windows when using Python 2.
- exception handling uses `except Exception, e:` or `except Exception as e:` (both acceptable in many Python 2.7 builds; this guide uses `except Exception, e:` for strict Py2 style where appropriate).
- Unicode and encoding: Visual Components in the 4.x era typically runs with Python 2.7. If your data contains non-ASCII text, ensure proper `.encode()`/`.decode()` usage as needed.

Permitted assumptions about Visual Components API
- Visual Components exposes helper modules like `vcApplication`, `vcCommand`, `vcHelpers.*`, `vcVector`, constants `VC_*`, and methods such as `getApplication()`, `getCommand()`, `loadCommand()`, `addMenuItem()`, `createProperty()` etc. These are used below exactly as in the repository.

Contents
1. Loading commands and adding menu items
2. Command lifecycle, states and properties (vcCommand)
3. Application, Simulation and UI Context
4. Component & Geometry traversal and profiling
5. Property types and control flags (VC_URI, VC_BUTTON, VC_VECTOR, etc.)
6. Vector & camera utilities (vcVector, WorldPositionMatrix)
7. File I/O and CSV handling (Python 2.7 considerations)
8. Example: Component tracking (annotated)
9. Best practices and Python 2.7 notes
10. Quick reference (most used APIs in the repo)

---

1) Loading commands and adding menu items

Purpose: register and load command scripts, and add menu entries in the Visual Components UI.

Repository-style annotated example (Python 2.7):
```python
# CreatePropertiesToComps/__init__.py - annotated for Python 2.7
from vcApplication import *    # import application-level helper functions and constants

def OnStart():
  # getApplicationPath() returns the user's "My Commands" folder path
  cmduri = getApplicationPath() + 'CreatePropertiesToComps.py'
  # loadCommand registers and loads a command module by name and file URI
  cmd = loadCommand('CreatePropertiesToComps', cmduri)
  # addMenuItem(menuPath, label, position, commandName)
  # - menuPath: where to place the menu item in VC UI
  # - position: -1 appends
  # - commandName: name of registered command to execute
  addMenuItem('VcTabAuthor/Modeling Toolbox', "Create Properties By List", -1, "CreatePropertiesToComps")
```

Minimal reusable pattern (Python 2.7):
```python
from vcApplication import *

def OnStart():
    cmduri = getApplicationPath() + 'MyAddon.py'  # build path to addon file
    cmd = loadCommand('MyAddon', cmduri)          # load/register command
    addMenuItem('VcTabHome/CustomTools', "My Addon", -1, "MyAddon")  # add menu entry
```

Notes:
- Keep paths correct: `getApplicationPath()` typically ends with a trailing slash depending on VC version; check concatenation in your environment.
- `getCommandPath()` is useful to reference resources (icons) relative to current file.

---

2) Command lifecycle, states and properties (vcCommand)

Purpose: create UI properties, register initialization states, control action panel display.

Key functions used in repository:
- getCommand() — returns the current `vcCommand` object
- addState(state_fn) — registers an initialization state function
- createProperty(type, name) or cmd.createProperty(type, name)
- deleteProperty(prop)
- executeInActionPanel()

Annotated extract (ExportComponentNames) in Python 2.7 style:
```python
# ExportComponentNames/ExportComponentNames.py - annotated (Python 2.7)
from vcCommand import *
import csv, os

# get a reference to the current command
cmd = getCommand()
app = cmd.Application   # application reference from command
sim = cmd.Simulation    # simulation reference from command

def OnStart():
    global export_path, export_button

    # create a URI property so the user can pick a file path
    export_path = cmd.createProperty(VC_URI, 'Export CSV Path')
    # create a button property and set the handler function
    export_button = cmd.createProperty(VC_BUTTON, 'Export Component Names')
    export_button.OnChanged = export_component_names

    # show this command in the Action Panel
    executeInActionPanel()
```

State registration pattern:
```python
cmd = getCommand()

def first_state():
    # create properties and UI elements here
    prop_csv = createProperty(VC_STRING, "CSVFilePath")
    prop_csv.Value = ""
    # button to execute action
    exx = createProperty(VC_BUTTON, "Execute")
    exx.OnChanged = doexx
    # show action panel if needed
    executeInActionPanel()

# register the initial state when command is loaded
addState(first_state)
```

Notes:
- `createProperty` can be used as module-level function or method on `cmd` depending on context; both patterns appear in the repo.
- If you re-create properties dynamically, call `deleteProperty(p)` on existing ones to avoid duplicates (see `auto_materialize.py`).

---

3) Application, Simulation and UI Context

Purpose: access the layout (components), find commands/components, present messages and check current context (Authoring vs Simulation).

Common API usage:
- getApplication() → returns `app`
- app.Components → iterable of all components in layout
- app.findComponent(name) → find component by name
- app.findCommand(name) → find an existing command (like 'interactiveSnap')
- app.messageBox(text, title, flags, modal) → show a dialog to user
- app.CurrentContext → object with `.Id`, `.ActiveComponent`, `.ActiveNode`
- sim = app.getSimulation(); sim.OnStartStop = handler

Annotated examples (Python 2.7):
```python
# get application and simulation objects
app = getApplication()
sim = app.getSimulation()

# find a built-in command for interactive snapping
snap = app.findCommand('interactiveSnap')
```

Authoring context check (AutoMaterialize style):
```python
context = app.CurrentContext
# VC_CONTEXT_AUTHOR is provided by VC API to indicate modeling/editor context
if context.Id != VC_CONTEXT_AUTHOR:
  # this command should only run in authoring context
  'This command can be called from modeling context only'
  return

comp = context.ActiveComponent  # component under user's cursor or selection
node = context.ActiveNode       # active node if any
if not comp:
  warning('Please select 1 Node and 1 Node only.')
  return
```

Disable command during simulation (ExportComponentNames pattern):
```python
def SimulationOnStartStop(sim, IsRunning):
    # disable the command object while simulation runs
    cmd.Enabled = not IsRunning

sim.OnStartStop = SimulationOnStartStop  # register handler
```

---

4) Component & Geometry traversal and profiling

Purpose: iterate component nodes and geometry sets to compute polygon/triangle/line/frame counts, detect expensive geometry and warn.

Key properties & constants:
- node.Geometry.GeometrySets — list of geometry sets for a node
- set.Type — type constant like VC_TRIANGLESET, VC_COMPACTLINESET, VC_FRAMESET
- set.TriangleCount, set.PointCount, set.LineCount, set.getLinePointCount(idx)
- comp.BoundDiagonal, comp.Name, comp.SharedFromNode

Annotated snippet from Profiler (Python 2.7):
```python
# Profiler/analyze_geometry.py - annotated (Python 2.7)
from vcCommand import *

app = getApplication()

# global counters to accumulate layout statistics
global total_components, total_nodes, total_sets, total_triangles, total_lines, total_triangle_points, total_line_points, total_frames
global sharing_map

LARGE_SET_TRIANGLE_AMOUNT = 100000  # threshold for warnings

def ProcessNodeGeometry(node):
    global total_nodes, total_sets, total_triangles, total_lines, total_triangle_points, total_line_points, total_frames

    container = node.Geometry
    node_triangles = 0
    node_triangle_points = 0
    node_lines = 0
    node_line_points = 0
    node_frames = 0

    for set in container.GeometrySets:
        try:
            if set.Type == VC_TRIANGLESET:
                node_triangles += set.TriangleCount
                node_triangle_points += set.PointCount
                if set.TriangleCount > LARGE_SET_TRIANGLE_AMOUNT:
                    print "WARNING: ", node.Component.Name, " set triangle amount exceeds recommended limit ", set.TriangleCount
            if set.Type == VC_COMPACTLINESET:
                node_lines += set.LineCount
                points = 0
                for ii in range(0, set.LineCount):
                    points += set.getLinePointCount(ii)
                node_line_points += points
            if set.Type == VC_FRAMESET:
                node_frames += set.FrameCount
        except:
            # guard against unexpected geometry data errors
            pass

    total_nodes += 1
    total_sets += container.GeometrySetCount
    total_triangles += node_triangles
    total_triangle_points += node_triangle_points
    total_lines += node_lines
    total_line_points += node_line_points
    total_frames += node_frames
```

Triangle count per component (TriangleCount example):
```python
# TriangleCount/TriangleCountLayout.py - compute triangles per component
from vcCommand import *
app = getApplication()

def give_geo_count(c):
  nodes = [c]
  data_count = 0
  while nodes:
    node = nodes.pop(0)
    # take only children that belong to the same component
    own_kids = [x for x in node.Children if x.Component == c]
    nodes.extend(own_kids)
    # sum polygon counts for VC_TRIANGLESET geometry sets
    data_count += sum(x.PolygonCount for x in node.Geometry.GeometrySets if x.Type == VC_TRIANGLESET)
  return data_count
```

---

5) Property types and control flags

Property types commonly used in the repo (Python 2.7 style comments):
- VC_URI — file selection (Value typically contains `file:///C:/path...`)
- VC_BUTTON — clickable action, use `.OnChanged` to set handler
- VC_STRING — plain text
- VC_VECTOR — 3D vector (has `.Value` which is a `vcVector`)
- VC_BOOLEAN, VC_REAL, VC_FRAME, `Ref<Material>` and other reference types

Control flags:
- prop.IsVisible = True / False
- prop.WritableWhenConnected / WritableWhenDisconnected — control when user can edit during simulation connections
- prop.Group — numeric ordering/grouping in panel

Annotated snippet (ComponentTracking creation):
```python
# create a dialog and add several properties
diag = getDialog(Caption = 'Component Tracking')

# show which component is being tracked (read-only)
ref_comp = diag.addProperty('ComponentToTrack', VC_STRING, None)
ref_comp.WritableWhenDisconnected = False
ref_comp.WritableWhenConnected = False

# action buttons
selected_comp = diag.addProperty('Track selected component', VC_BUTTON, OnUseSelectedComponent)
pick_comp = diag.addProperty('Pick Component from 3D', VC_BUTTON, OnPickComponent)

# vector properties for offsets
look_at = diag.addProperty('CenterOfInterestOffset', VC_VECTOR)
look_at.Quantity = "Distance"  # unit label
```

Note: for button handlers, handler function signature should accept one argument (the property object or placeholder) — e.g. `def OnPickComponent(arg):`

---

6) Vector & camera utilities (vcVector, WorldPositionMatrix)

Common patterns:
- `vcVector.new(x,y,z)` or `vcVector.new(existing_vector)` to ensure correct vector wrapper
- component.WorldPositionMatrix contains local basis vectors `N`, `O`, `A` and position `P`
- Camera manipulation: `camera.Eye` (eye position) and `camera.Coi` (center of interest / look-at)

Annotated calculation (ComponentTracking) for Python 2.7:
```python
# compute camera Eye and COI from component transform and offsets (Py2 style)
camera = app.findCamera()
origin = comp.WorldPositionMatrix   # matrix-like object with N, O, A, P
# scale component local axes by bounding box diagonal and user percentages
atX = vcVector.new(origin.N) * comp.BoundDiagonal.X * (look_at.Value.X / 100.0)
atY = vcVector.new(origin.O) * comp.BoundDiagonal.Y * (look_at.Value.Y / 100.0)
atZ = vcVector.new(origin.A) * comp.BoundDiagonal.Z * (look_at.Value.Z / 100.0)
# set center of interest
camera.Coi = origin.P + atX + atY + atZ
# optionally compute Eye from look_from offsets similarly
```

Notes:
- Arithmetic operations on `vcVector` are supported by the VC API wrappers (scalar multiplication, addition).
- Always guard camera updates within try/except in case camera or comp is not available.

---

7) File I/O & CSV handling (Python 2.7 considerations)

Repository patterns:
- For reading CSV mapping for renaming (RenameByList), open file in text mode `'r'` and use `csv.reader`.
- For writing CSV on Python 2.7, use binary mode `'wb'` with `csv.writer` to avoid blank lines on Windows.

Annotated reading example (RenameByList, Py2 style):
```python
import csv, os
from vcCommand import *

cmd = getCommand()
app = getApplication()

def doexx(arg):
    global prop_csv
    csv_path = prop_csv.Value  # expecting a normal file path in this addon
    if not os.path.isfile(csv_path):
        # show a message box if not found
        app.messageBox("CSV file not found:\n" + csv_path)
        return

    name_map = {}
    try:
        # Python 2: 'r' is sufficient for reading CSV text
        f = open(csv_path, 'r')
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 2:
                old_name = row[0].strip()
                new_name = row[1].strip()
                if old_name and new_name:
                    name_map[old_name] = new_name
        f.close()
    except Exception, e:
        app.messageBox("Error reading CSV file:\n" + str(e))
        return

    # apply rename mapping
    renamed_count = 0
    for old_name, new_name in name_map.items():
        comp = app.findComponent(old_name)
        if comp:
            comp.Name = new_name
            renamed_count += 1

    app.messageBox("Renaming completed.\n%d components renamed." % renamed_count, "Rename Summary", VC_MESSAGE_BUTTONS_OK, 1)
```

Annotated writing example (ExportComponentNames, Py2 style):
```python
def export_component_names(prop):
    # property export_path.Value often returns a VC_URI like 'file:///C:/path/file.csv'
    uri = export_path.Value
    # remove file:/// prefix if present (repo uses slicing Value[8:])
    if uri.startswith('file:///'):
        path = uri[8:]
    else:
        path = uri

    if not path.lower().endswith('.csv'):
        app.messageBox("Please specify a valid .csv file path.")
        return

    try:
        components = app.Components
        # Python 2: open in binary mode to avoid extra blank lines on Windows
        csvfile = open(path, 'wb')
        writer = csv.writer(csvfile)
        writer.writerow(['ComponentName'])
        for comp in components:
            # write component name (Py2 str). If unicode required, encode as needed.
            writer.writerow([comp.Name])
        csvfile.close()
        app.messageBox("Exported %d component names to:\n%s" % (len(components), path), "Export Summary", VC_MESSAGE_BUTTONS_OK, 1)
    except Exception, e:
        app.messageBox("Error exporting component names:\n" + str(e))
```

Caveats:
- The repository commonly uses slicing `Value[8:]` to remove `'file:///'` prefix. That works if the prefix is always present — for robustness consider `if uri.startswith('file:///'):`. 
- For non-ASCII filenames or component names, in Python 2 you may need to `.encode('utf-8')` before writing to CSV if VC returns unicode objects.

---

8) Example: Component tracking (annotated full-flow, Python 2.7)

This example demonstrates how the ComponentTracking addon initializes UI, sets handlers and uses `app.OnRender` to update camera each frame. Comments explain behavior and ensure Python 2.7 syntax.

```python
# ComponentTracking/ComponentTracking.py - annotated for Python 2.7
from vcCommand import *
from vcHelpers.Application import *
import vcVector

app = getApplication()
sim = app.getSimulation()
snap = app.findCommand('interactiveSnap')  # built-in snapping helper

finalized = False  # will be set True after dialog show()

def MyRender(foobar):
  # render callback assigned to app.OnRender to update camera continuously
  global diag, attach_eye, lock_view, look_from, look_at, comp
  try:
    if comp:
      camera = app.findCamera()                # retrieve current camera object
      origin = comp.WorldPositionMatrix        # component world transform matrix

      # compute center-of-interest offsets along component axes
      atX = vcVector.new(origin.N) * comp.BoundDiagonal.X * (look_at.Value.X / 100.0)
      atY = vcVector.new(origin.O) * comp.BoundDiagonal.Y * (look_at.Value.Y / 100.0)
      atZ = vcVector.new(origin.A) * comp.BoundDiagonal.Z * (look_at.Value.Z / 100.0)

      if attach_eye.Value:
        # set the point the camera looks at
        camera.Coi = origin.P + atX + atY + atZ

      # compute eye position optionally using look_from offsets
      eye = vcVector.new(camera.Eye)
      camera.Coi = origin.P + atX + atY + atZ
      camera.Eye = eye

      if lock_view.Value == True:
        # lock camera position by computing Eye from look_from vector
        fromX = vcVector.new(origin.N) * comp.BoundDiagonal.X * (look_from.Value.X / 100.0)
        fromY = vcVector.new(origin.O) * comp.BoundDiagonal.Y * (look_from.Value.Y / 100.0)
        fromZ = vcVector.new(origin.A) * comp.BoundDiagonal.Z * (look_from.Value.Z / 100.0)
        camera.Eye = origin.P + fromX + fromY + fromZ
  except:
    # safe fallback - do not break the render loop on errors
    print 'Not able to track component with the given parameters.'

def StartStop(foobar):
  # toggle tracking: register/unregister render callback
  global diag, navi_status, lock_view, start_stop
  if navi_status.Value == 'OFF':
    start_stop.Name = 'Stop'
    navi_status.Value = 'RUNNING'
    lock_view.Value = False
    app.OnRender = MyRender  # start render callback
    print 'Component tracking started.'
  else:
    start_stop.Name = 'Start'
    navi_status.Value = 'OFF'
    lock_view.Value = False
    app.OnRender = None      # stop render callback
    print 'Component tracking stopped.'

def OnPickComponent(arg):
  # use the interactive snap command to pick a component from 3D view
  global snap
  snap.clear()
  snap.OnTargetSet = TargetPicked  # set handler which will call ChangeComponent
  print 'Pick component in 3D.'
  snap.execute()

def OnUseSelectedComponent(arg):
  # use currently selected component from selection manager
  sel = app.SelectionManager.getSelection(VC_SELECTION_COMPONENT)
  if sel:
    if len(sel) > 1 and finalized:
      print 'Warning: Multiple components selected. Select only one component.'
    ChangeComponent(sel[0])

def ChangeComponent(newcomp):
  # update UI & internal reference to the component to track
  global comp, ref_comp, navi_status
  comp = newcomp
  ref_comp.Value = newcomp.Name
  status_warning = ''
  if navi_status.Value == 'OFF':
    status_warning = ' Press Start to start tracking.'
  print 'Component to be tracked: "%s".%s' % (newcomp.Name, status_warning)

def first_state():
  # initial UI construction: dialog, properties, default values
  global diag, navi_status, attach_eye, lock_view, look_from, look_at, finalized, ref_comp, comp, start_stop
  app.OnRender = None
  diag = getDialog(Caption = 'Component Tracking')

  # read-only string for chosen component
  ref_comp = diag.addProperty('ComponentToTrack', VC_STRING, None)
  ref_comp.WritableWhenDisconnected = False
  ref_comp.WritableWhenConnected = False

  # buttons for picking or using selected component
  selected_comp = diag.addProperty('Track selected component', VC_BUTTON, OnUseSelectedComponent)
  pick_comp = diag.addProperty('Pick Component from 3D', VC_BUTTON, OnPickComponent)

  # vector properties for offsets (Distance units)
  look_at = diag.addProperty('CenterOfInterestOffset', VC_VECTOR)
  look_at.Quantity = "Distance"

  attach_eye = diag.addProperty('AttachCamera', VC_BOOLEAN, OnAttachCameraChanged)
  attach_eye.Value = True

  lock_view = diag.addProperty('LockCameraPosition', VC_BOOLEAN, OnLockViewChanged)

  look_from = diag.addProperty('CameraEyeOffset', VC_VECTOR)
  look_from.Quantity = "Distance"
  look_from.Value = vcVector.new(-1000, -1000, 1000)

  start_stop = diag.addProperty('Start', VC_BUTTON, StartStop)
  navi_status = diag.addProperty('Status', VC_STRING, None)
  navi_status.Value = 'OFF'
  navi_status.WritableWhenDisconnected = False
  navi_status.WritableWhenConnected = False

  # set the selected component as default
  OnUseSelectedComponent('foobar')
  ShowHideProps(False)
  diag.show()        # display dialog
  finalized = True   # mark initialization finished

# register state function
addState(first_state)
```

---

9) Best practices & Python 2.7 notes (applied to this repository)

- File I/O with CSV:
  - Use `open(path, 'wb')` for `csv.writer` and `open(path, 'rb')` for `csv.reader` in Python 2.7 to avoid blank line issues on Windows.
  - If file paths are returned as `VC_URI` like `'file:///C:/path/file.csv'` use robust detection:
    ```python
    uri = export_path.Value
    if uri.startswith('file:///'):
        path = uri[8:]
    else:
        path = uri
    ```
  - For non-ASCII names, call `.encode('utf-8')` before writing strings to a file if `comp.Name` or similar return unicode.

- Print statements:
  - Use Python 2 style `print 'text'`. If you must support both Py2 and Py3, bring `from __future__ import print_function` at top and adapt I/O accordingly — but for this repo the target is Py2.7.

- Exception handling:
  - Use `except Exception, e:` or `except Exception as e:`. Both are accepted in Py2.7; `except Exception, e:` is the classic Py2 form.

- Property cleanup:
  - If your command re-registers properties dynamically during `addState` or similar, call `deleteProperty(p)` on old properties to avoid duplicates. The repo's `auto_materialize.py` demonstrates this pattern:
    ```python
    cmd = getCommand()
    for p in cmd.Properties:
        deleteProperty(p)   # remove previously created properties before re-creating UI
    ```

- Simulation vs Authoring:
  - Always check `app.CurrentContext.Id` and guard code that manipulates authoring-only features (geometry editing, createProperty on modeling context) from running during simulation.

- Vector & matrix arithmetic:
  - The VC `vcVector` wrapper supports arithmetic; use `vcVector.new(...)` to create vectors. Arithmetic is expected to work as in the repo:
    ```python
    fromX = vcVector.new(origin.N) * comp.BoundDiagonal.X * (look_from.Value.X / 100.0)
camera.Eye = origin.P + fromX + fromY + fromZ
    ```

---

10) Quick reference (API identifiers used in the repository)

- Helper functions:
  - getApplication(), getCommand(), getApplicationPath(), getCommandPath()
  - loadCommand(name, uri), addMenuItem(menuPath, label, position, commandName[, iconUri])
  - addState(fn), createProperty(type, name) / cmd.createProperty(...)
  - executeInActionPanel(), deleteProperty(prop)
- Application / Simulation:
  - app = getApplication()
  - app.Components (list of components)
  - app.findComponent(name)
  - app.findCommand(name)
  - app.messageBox(text, title, flags, modal)
  - sim = app.getSimulation(); sim.OnStartStop = handler
  - app.OnRender = callback  (frame-based render callback)
- Geometry & feature:
  - node.Geometry.GeometrySets, set.Type, set.TriangleCount, set.PointCount, set.LineCount
  - VC_TRIANGLESET, VC_COMPACTLINESET, VC_FRAMESET
  - VC_BLOCK, VC_CONE, VC_CYLINDER, VC_GEOMETRY, VC_SPHERE, VC_WEDGE
- Vectors and transforms:
  - import vcVector
  - vcVector.new(...)
  - comp.WorldPositionMatrix (origin.P, origin.N, origin.O, origin.A)
  - comp.BoundDiagonal
- Property types:
  - VC_URI, VC_BUTTON, VC_STRING, VC_VECTOR, VC_BOOLEAN, VC_REAL, VC_FRAME
  - WritableWhenConnected, WritableWhenDisconnected, IsVisible, Group
- Dialog helpers:
  - diag = getDialog(Caption='Title')
  - diag.addProperty(name, type[, onchange])
  - diag.show()

---

Repository extracts included in this guide were annotated for clarity and adjusted only for comments and Python 2.7 syntax. The logic and API calls remain the same as the originals present in `Arnaudtest2025/MyAddons`.