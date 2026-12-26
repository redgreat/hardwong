"""Shrink the tail board to fit the enclosure pocket: move J2 forward, drop the
old routing, and resize the outline. Re-route afterwards.

J2's courtyard reaches 3 mm toward J1 (the actuator sweep), so its origin cannot
come closer than 11.2 mm without overlapping J1's shell stakes.
"""
import pcbnew as p

board = p.LoadBoard('tail_usb.kicad_pcb')

edges = [d for d in board.GetDrawings() if d.GetLayer() == p.Edge_Cuts]
tracks = list(board.GetTracks())

j2 = board.FindFootprintByReference('J2')
j2.SetPosition(p.VECTOR2I_MM(13.5, 11.2))

for t in tracks:
    board.Remove(t)
for d in edges:
    board.Remove(d)

outline = [(1.4, 0), (25.6, 0), (27, 1.4), (27, 12.6),
           (25.6, 14), (1.4, 14), (0, 12.6), (0, 1.4)]
for a, b in zip(outline, outline[1:] + outline[:1]):
    shape = p.PCB_SHAPE(board)
    shape.SetShape(p.SHAPE_T_SEGMENT)
    shape.SetStart(p.VECTOR2I_MM(*a))
    shape.SetEnd(p.VECTOR2I_MM(*b))
    shape.SetLayer(p.Edge_Cuts)
    shape.SetWidth(p.FromMM(0.05))
    board.Add(shape)

p.SaveBoard('tail_usb.kicad_pcb', board)
print('J2 at', j2.GetPosition().x / 1e6, j2.GetPosition().y / 1e6)
print('tracks left', len(list(board.GetTracks())))