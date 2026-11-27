def destroy_priority(features):
    return -0.1281 * features['gap'] + -0.3808 * features['saving'] + 0.3179 * features['density'] + -0.5295 * features['angle'] + -0.9165 * features['pos'] + -0.2487 * features['noise']
