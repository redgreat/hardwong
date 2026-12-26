"""Set the tail board outline to 27 x 14.5, keeping the existing routing."""
import pcbnew as p

board = p.LoadBoard('tail_usb.kicad_pcb')
edges = [d for d in board.GetDrawings() if d.GetLayer() == p.Edge_Cuts]
for d in edges:
    board.Remove(d)

outline = [(1.4, 0), (25.6, 0), (27, 1.4), (27, 13.1),
           (25.6, 14.5), (1.4, 14.5), (0, 13.1), (0, 1.4)]
for a, b in zip(outline, outline[1:] + outline[:1]):
    shape = p.PCB_SHAPE(board)
    shape.SetShape(p.SHAPE_T_SEGMENT)
    shape.SetStart(p.VECTOR2I_MM(*a))
    shape.SetEnd(p.VECTOR2I_MM(*b))
    shape.SetLayer(p.Edge_Cuts)
    shape.SetWidth(p.FromMM(0.05))
    board.Add(shape)

p.SaveBoard('tail_usb.kicad_pcb', board)
print('outline set to 27 x 14.5')