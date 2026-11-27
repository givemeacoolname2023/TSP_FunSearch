def destroy_priority(features):
    return 0.2986 * features['gap'] + -0.9380 * features['saving'] + -1.1107 * features['related'] + 0.9617 * features['density'] + -0.7158 * features['pos'] + 1.3170 * features['noise']
