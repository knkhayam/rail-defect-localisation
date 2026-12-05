# Defect decision twin

The graph now holds a located defect. A twin here means the live state of those edges, used to choose an action.

Give each edge a state: clear, suspect, or confirmed. A rule reads the fused signal and the vision score and updates that state. The output is a decision: inspect, monitor, or ignore, with the reason stored on the edge.

This reuses the UR10e idea (a model of the real asset that drives a decision). It is not a 3D game and it is not a railway control system.
