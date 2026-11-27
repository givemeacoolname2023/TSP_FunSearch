def destroy_priority(features):
    return 0.0605 * features['gap'] + -0.3211 * features['saving'] + -2.4307 * features['related'] + -1.1602 * features['density'] + 0.0476 * features['pos'] + -0.6344 * features['noise']
