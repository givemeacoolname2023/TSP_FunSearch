def destroy_priority(features):
    return -0.5040 * features['gap'] + -0.7454 * features['saving'] + -1.4030 * features['related'] + 0.9581 * features['density'] + -1.4021 * features['angle'] + 0.6248 * features['pos'] + 0.9277 * features['noise']
