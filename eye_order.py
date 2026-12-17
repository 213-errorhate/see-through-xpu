"""See-through exports layers from the back of the canvas to the front."""

def eye_order(names):
    ranks = {"eyewhite": 0, "眼白": 0, "眼底": 0, "sclera": 0,
             "irides": 1, "iris": 1, "虹膜": 1, "眼珠": 1,
             "pupil": 2, "瞳孔": 2, "eyelash": 3, "睫毛": 3}
    order = list(range(len(names)))
    slots = []
    priorities = {}
    for index, name in enumerate(names):
        key = name.strip().lower().replace("_", "-")
        if key.endswith(("-l", "-r")):
            key = key[:-2]
        if key in ranks:
            slots.append(index)
            priorities[index] = ranks[key]
    for slot, index in zip(slots, sorted(slots, key=priorities.get)):
        order[slot] = index
    return order
