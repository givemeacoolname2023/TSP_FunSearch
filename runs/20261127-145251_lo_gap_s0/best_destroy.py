def destroy_priority(features):
    return 0.6380 * features['saving'] + -0.9631 * features['related'] + -0.0935 * features['density'] + 0.1177 * features['angle'] + -1.4500 * features['pos'] + -0.2043 * features['noise']
