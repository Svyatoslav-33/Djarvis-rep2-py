class ResultAggregator:
    def __init__(self):
        self.results = []

    def add_result(self, result):
        self.results.append(result)

    def get_results(self):
        return self.results

    def clear_results(self):
        self.results = []

    def aggregate(self):
        # Агрегация результатов
        return "\n".join(self.results)