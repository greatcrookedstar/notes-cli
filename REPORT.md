## 5. Результаты профилирования

### 5.1. Профилирование через cProfile

Команда запуска:
```bash
python -m cProfile -s cumulative main.py -i data/values.txt -m process --min-value 10 --max-value 20 --normalize minmax
топ-функций по cumulative time
1. {built-in method builtins.exec} -0.067
2. main.py:1(<module>) - 0.067
3. importlib._bootstrap:1360(_find_and_load) - 0.057
4. importlib._bootstrap:1308(_find_and_load_unlocked) - 0.056
5. importlib._bootstrap:914(_load_unlocked) - 0.054

### 5.2. Профилирование через timeit

Команда:
```bash
python examples/profile_timeit.py

функция                 время 10000 вызовов     на 1 вызов
range_filter(10, 20)    0.0203                  0.002026
outlier_filter(20)      0.0144                  0.001438
normalizer(minmax)      0.0117                  0.001166
compute_statistics      0.0185                  0.001850
StatsPipeline.process   0.0304                  0.003043