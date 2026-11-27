def destroy_priority(features):
    import numpy as np
    saving = features["saving"]
    related = features["related"]
    density = features["density"]
    angle = features["angle"]
    gap = features["gap"]
    pos = features["pos"]
    noise = features["noise"]

    # Balance spatial focus with savings: too much clustering can trap the
    # repair, so blend relatedness with detour cost and turn sharpness.
    score = (0.60 * saving
             - 0.55 * related
             + 0.15 * density
             - 0.30 * angle
             + 0.12 * gap
             - 0.08 * np.abs(pos)
             + 0.05 * noise)
    return score
