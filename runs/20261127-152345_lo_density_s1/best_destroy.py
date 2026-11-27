def destroy_priority(features):
    return 0.8681 * features['gap'] + -0.0033 * features['saving'] + -1.3193 * features['related'] + 0.3984 * features['angle'] + 0.5740 * features['pos'] + 0.0066 * features['noise']
