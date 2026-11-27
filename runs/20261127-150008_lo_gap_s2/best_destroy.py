def destroy_priority(features):
    return -0.2308 * features['saving'] + -0.9658 * features['related'] + 0.3316 * features['density'] + -0.2490 * features['angle'] + -0.8018 * features['pos'] + 2.3517 * features['noise']
