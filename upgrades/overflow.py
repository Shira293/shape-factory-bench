"""Retrofit with two converging stock streams and a capacity-constrained finishing bay."""
from upgrades.floorplan import make_floorplan

ORDER = "overflow-contract"
# Letters identify the physical assets on the public work order.
SITES = ((12, 1), (18, 20), (7, 15), (24, 3), (19, 1), (9, 6))


def load_overflow():
    level = make_floorplan("W", "E")
    grid = {(x,y):(k,d) for x,y,k,d in level["saved_layout"]}
    sources = list(level["sources"])

    # A second circle feed joins the upper westbound corridor from the south.
    sources.append([11, 6, "W", "Cu"*4])
    # A spare star die differs from the order in one quadrant. Both star feeds
    # converge directly on a fast finishing machine; its admission rate matters.
    sources.append([24, 5, "N", "SuSuSuRu"])
    sources.append([25, 2, "W", "SuSuSuRu"])
    extra = {
        (10,6):("belt","W"), (9,6):("red","N"), (9,5):("belt","N"),
        (24,4):("belt","N"), (24,3):("red","N"), (24,2):("belt","N"),
        (24,1):("belt","N"), (24,0):("belt","W"), (23,0):("belt","W"),
        (22,0):("belt","S"),
    }
    assert set(extra).isdisjoint(grid)
    grid.update(extra)
    grid[22,1] = ("red_fast","E")
    grid[18,20] = ("blue","W")
    level.update(sources=sources, source_periods=[[25,2,12]],
                 saved_layout=[[x,y,*v] for (x,y),v in sorted(grid.items())],
                 upgrade_sites=SITES, upgrade_count=2, budget=226, minimum=40,
                 warmup=240, save_tick=240)
    return level
