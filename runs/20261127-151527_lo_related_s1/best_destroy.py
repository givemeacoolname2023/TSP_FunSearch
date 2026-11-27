def destroy_priority(features):
    return 0.6407 * features['gap'] + 0.0758 * features['saving'] + 0.1582 * features['density'] + 0.9338 * features['angle'] + -2.0641 * features['pos'] + 1.3052 * features['noise']
