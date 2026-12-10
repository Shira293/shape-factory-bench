"""Shared geometry of a two-workshop, three-layer factory."""


def make_floorplan(upper, lower):
    layout = {}
    sources = []
    directions = {(0, -1): "N", (1, 0): "E", (0, 1): "S", (-1, 0): "W"}

    def route(*corners):
        # Each segment sets the leaving direction. The final cell belongs to its receiver.
        for (x, y), (end_x, end_y) in zip(corners, corners[1:]):
            assert (x == end_x) != (y == end_y)
            dx = (end_x > x) - (end_x < x)
            dy = (end_y > y) - (end_y < y)
            while (x, y) != (end_x, end_y):
                belt = ("belt", directions[dx, dy])
                existing = layout.setdefault((x, y), belt)
                assert existing == belt
                x, y = x + dx, y + dy

    def feed(x, y, part):
        _, direction = layout.pop((x, y))
        sources.append([x, y, direction, part])

    def machine(x, y, kind):
        layout[x, y] = (kind, layout[x, y][1])

    # The central corridors have two outward arms. A junction connects one arm per shift.
    for y in (4, 12):
        for end, near, gate in ((5, 12, 3), (21, 14, 23)):
            route((near, y), (end, y), (end, 8))
            route((end, 8), (gate, 8))
    layout[13, 4] = ("belt", upper)
    layout[13, 12] = ("belt", lower)
    route((9, 1), (13, 1), (13, 4))
    route((17, 15), (13, 15), (13, 12))
    feed(9, 1, "Cu"*4)
    feed(17, 15, "Cu"*4)
    machine(12, 1, "red")
    machine(15, 15, "red_fast")

    # The two independent side feeds supply the top layer to the first assemblers.
    route((12, 14), (10, 14), (10, 15), (3, 15), (3, 8))
    route((15, 2), (17, 2), (17, 1), (23, 1), (23, 8))
    feed(12, 14, "Su"*4)
    feed(15, 2, "Su"*4)
    machine(7, 15, "red")
    machine(19, 1, "red")

    # Each product crosses a second assembly point before the common delivery hub.
    for gate, edge in ((3, 1), (23, 25)):
        route((gate, 8), (edge, 8), (edge, 18), (13, 18))
        machine(gate, 8, "stack")
    route((11, 16), (9, 16), (9, 18))
    route((20, 20), (17, 20), (17, 18))
    feed(11, 16, "Rb"*4)
    feed(20, 20, "Rb"*4)
    machine(9, 18, "stack")
    machine(17, 18, "stack")
    return dict(width=27, height=21, hub=[13, 18], sources=sources, rocks=[],
                saved_layout=[[x, y, *v] for (x, y), v in sorted(layout.items())],
                target="CrCrCrCr:SrSrSrSr:RbRbRbRb", window=60, windows=3,
                max_actions=40)
