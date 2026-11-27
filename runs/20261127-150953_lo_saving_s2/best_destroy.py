def destroy_priority(features):
    return -2.0833 * features['gap'] + -1.2921 * features['related'] + 0.9316 * features['density'] + -0.4651 * features['angle'] + -1.2403 * features['pos'] + 1.7476 * features['noise']
