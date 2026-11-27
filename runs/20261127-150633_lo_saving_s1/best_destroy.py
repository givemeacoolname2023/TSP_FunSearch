def destroy_priority(features):
    return -0.7484 * features['gap'] + -1.1313 * features['related'] + 0.3587 * features['density'] + -1.4181 * features['angle'] + -2.0796 * features['pos'] + -0.3867 * features['noise']
