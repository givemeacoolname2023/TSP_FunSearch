def destroy_priority(features):
    return -0.1239 * features['gap'] + -0.7653 * features['saving'] + -1.3686 * features['related'] + -1.1619 * features['angle'] + 0.6770 * features['pos'] + 0.1127 * features['noise']
