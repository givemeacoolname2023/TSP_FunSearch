def destroy_priority(features):
    return -0.5999 * features['gap'] + -0.3505 * features['saving'] + -1.0039 * features['related'] + 0.2906 * features['density'] + -1.5641 * features['angle'] + -0.9618 * features['noise']
