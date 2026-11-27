def destroy_priority(features):
    return -1.3428 * features['gap'] + 1.0042 * features['saving'] + -1.0623 * features['related'] + 0.1933 * features['density'] + -0.0797 * features['angle'] + -0.2779 * features['noise']
