import matplotlib.pyplot as plt
import numpy as np
from typing import List, Tuple, Dict

class InvestmentOptimizer:
    def __init__(self):
        self.dp_table = None
        
    def max_profit_1d(self, stocks: List[Tuple[int, int]], budget: int) -> Tuple[int, List[int]]:
        n = len(stocks)
        dp = [0] * (budget + 1)
        selected = [[] for _ in range(budget + 1)]
        for i in range(n):
            cost, profit = stocks[i]
            for b in range(budget, cost - 1, -1):
                if dp[b - cost] + profit > dp[b]:
                    dp[b] = dp[b - cost] + profit
                    selected[b] = selected[b - cost] + [i]
        self.dp_table = dp
        return dp[budget], selected[budget]
    
    def max_profit_2d(self, stocks: List[Tuple[int, int]], bonds_return: float, 
                     total_budget: int, risk_limit: float) -> Tuple[float, int, int]:
        max_stocks_budget = int(total_budget * risk_limit)
        n = len(stocks)
        dp = [[0] * (max_stocks_budget + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            cost, profit = stocks[i - 1]
            for j in range(max_stocks_budget + 1):
                if j >= cost:
                    dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - cost] + profit)
                else:
                    dp[i][j] = dp[i - 1][j]
        best_profit = 0
        best_stocks = 0
        for stocks_amount in range(max_stocks_budget + 1):
            stocks_profit = dp[n][stocks_amount]
            bonds_amount = total_budget - stocks_amount
            if bonds_amount >= 0:
                bonds_profit = bonds_amount * bonds_return
                total = stocks_profit + bonds_profit
                if total > best_profit:
                    best_profit = total
                    best_stocks = stocks_amount
        return best_profit, best_stocks, total_budget - best_stocks
    
    def add_time_horizon(self, stocks: List[Tuple[int, int, int]], 
                        budget: int, years: int) -> Tuple[float, List[int]]:
        n = len(stocks)
        dp = [[0] * (years + 1) for _ in range(budget + 1)]
        selected = [[[] for _ in range(years + 1)] for _ in range(budget + 1)]
        for i in range(n):
            cost, profit, term = stocks[i]
            if term > years:
                continue
            for b in range(budget, cost - 1, -1):
                for y in range(years, term - 1, -1):
                    if dp[b - cost][y - term] + profit > dp[b][y]:
                        dp[b][y] = dp[b - cost][y - term] + profit
                        selected[b][y] = selected[b - cost][y - term] + [i]
        return dp[budget][years], selected[budget][years]
    
    def greedy_algorithm(self, stocks: List[Tuple[int, int]], budget: int) -> Tuple[int, List[int]]:
        sorted_stocks = sorted(enumerate(stocks), 
                              key=lambda x: x[1][1] / x[1][0], 
                              reverse=True)
        
        total_profit = 0
        total_cost = 0
        selected = []
        for idx, (cost, profit) in sorted_stocks:
            if total_cost + cost <= budget:
                total_cost += cost
                total_profit += profit
                selected.append(idx)
        return total_profit, sorted(selected)
    
    def visualize(self, budget: int):
        if self.dp_table is None:
            print("Сначала выполните одномерную оптимизацию")
            return
        plt.figure(figsize=(10, 6))
        plt.plot(range(budget + 1), self.dp_table, 'b-', linewidth=2)
        plt.fill_between(range(budget + 1), self.dp_table, alpha=0.3)
        plt.xlabel('Бюджет')
        plt.ylabel('Максимальная прибыль')
        plt.title('Зависимость прибыли от бюджета')
        plt.grid(True, alpha=0.3)
        plt.show()

def main():
    optimizer = InvestmentOptimizer()
    stocks = [(100, 10), (200, 30), (150, 20)]
    budget = 300
    bonds_return = 0.05
    risk_limit = 0.5
    print("Инвестиционный оптимизатор")
    print("-" * 50)
    print("\n1. Одномерная оптимизация")
    profit_1d, selected = optimizer.max_profit_1d(stocks, budget)
    print(f"Бюджет: {budget}")
    print(f"Акции: {stocks}")
    print(f"Максимальная прибыль: {profit_1d}")
    print(f"Выбранные акции (индексы): {selected}")
    print(f"Состав портфеля: {[stocks[i] for i in selected]}")
    optimizer.visualize(budget)
    print("\n2. Двумерная оптимизация")
    profit_2d, stocks_amount, bonds_amount = optimizer.max_profit_2d(
        stocks, bonds_return, budget, risk_limit
    )
    print(f"Общий бюджет: {budget}")
    print(f"Ограничение на риск: не более {risk_limit*100}% в акции")
    print(f"Доходность облигаций: {bonds_return*100}%")
    print(f"\nОптимальный портфель:")
    print(f"  Акции: {stocks_amount} д.е.")
    print(f"  Облигации: {bonds_amount} д.е.")
    print(f"  Ожидаемая прибыль: {profit_2d:.2f} д.е.")
    print("\n3. Временной горизонт")
    stocks_with_time = [(100, 10, 1), (200, 30, 2), (150, 20, 1)]
    years = 2
    time_profit, time_selected = optimizer.add_time_horizon(stocks_with_time, budget, years)
    print(f"Горизонт инвестиций: {years} года")
    print(f"Акции с учетом срока: {stocks_with_time}")
    print(f"Максимальная прибыль: {time_profit}")
    print(f"Выбранные акции: {time_selected}")
    print("\n4. Сравнение с жадным алгоритмом")
    greedy_profit, greedy_selected = optimizer.greedy_algorithm(stocks, budget)
    print(f"Жадный алгоритм:")
    print(f"  Прибыль: {greedy_profit}")
    print(f"  Выбранные акции: {greedy_selected}")
    print(f"\nДП алгоритм:")
    print(f"  Прибыль: {profit_1d}")
    print(f"  Выбранные акции: {selected}")
    if profit_1d > greedy_profit:
        print(f"\nДП алгоритм лучше на {profit_1d - greedy_profit} д.е.")
    elif profit_1d < greedy_profit:
        print(f"\nЖадный алгоритм лучше на {greedy_profit - profit_1d} д.е.")
    else:
        print(f"\nАлгоритмы дали одинаковый результат")
    print("Анализ чувствительности")
    budgets = [100, 200, 300, 400, 500]
    profits = []
    for b in budgets:
        p, _ = optimizer.max_profit_1d(stocks, b)
        profits.append(p)
        print(f"Бюджет {b}: прибыль {p}")
    plt.figure(figsize=(10, 6))
    plt.plot(budgets, profits, 'ro-', linewidth=2, markersize=8)
    plt.xlabel('Бюджет')
    plt.ylabel('Максимальная прибыль')
    plt.title('Анализ чувствительности: прибыль vs бюджет')
    plt.grid(True, alpha=0.3)
    plt.show()

if __name__ == "__main__":
    main()