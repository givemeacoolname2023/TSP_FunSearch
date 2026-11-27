def destroy_priority(features):
    return -0.4921 * features['saving'] + -1.7687 * features['related'] + -1.1893 * features['density'] + -0.7708 * features['angle'] + -1.2722 * features['pos'] + 0.2245 * features['noise']
