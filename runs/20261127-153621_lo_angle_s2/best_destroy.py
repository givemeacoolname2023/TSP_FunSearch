def destroy_priority(features):
    return -0.4950 * features['gap'] + -0.1336 * features['saving'] + -1.5172 * features['related'] + -0.5043 * features['density'] + -0.5820 * features['pos'] + 0.8002 * features['noise']
