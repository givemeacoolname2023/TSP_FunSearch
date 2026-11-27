def destroy_priority(features):
    return -1.6753 * features['gap'] + 0.7580 * features['saving'] + 0.6855 * features['density'] + 0.3722 * features['angle'] + -1.1994 * features['pos'] + 2.1882 * features['noise']
