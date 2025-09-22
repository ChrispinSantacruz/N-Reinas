import random
import time
import csv
import argparse
try:
    import tkinter as tk
except Exception:
    tk = None
from typing import List, Tuple

random.seed(0)

def create_individual(n: int) -> List[int]:
    # permutation representation: one queen per column, row positions are permutation values
    ind = list(range(n))
    random.shuffle(ind)
    return ind

def fitness(ind: List[int]) -> int:
    # number of conflicting pairs (lower is better). 0 means solution
    n = len(ind)
    conflicts = 0
    for i in range(n):
        for j in range(i+1, n):
            if ind[i] == ind[j]:
                conflicts += 1
            # same diagonal
            if abs(ind[i] - ind[j]) == abs(i - j):
                conflicts += 1
    return conflicts

def tournament_selection(pop: List[List[int]], k: int) -> List[int]:
    # select best from k random individuals
    selected = random.sample(pop, k)
    selected.sort(key=fitness)
    return selected[0]

def order_crossover(parent1: List[int], parent2: List[int]) -> Tuple[List[int], List[int]]:
    # OX crossover for permutations
    n = len(parent1)
    a, b = sorted(random.sample(range(n), 2))
    def ox(p1, p2):
        child = [-1]*n
        child[a:b+1] = p1[a:b+1]
        fill_pos = (b+1) % n
        p2_pos = (b+1) % n
        while -1 in child:
            if p2[p2_pos] not in child:
                child[fill_pos] = p2[p2_pos]
                fill_pos = (fill_pos + 1) % n
            p2_pos = (p2_pos + 1) % n
        return child
    return ox(parent1, parent2), ox(parent2, parent1)

def swap_mutation(ind: List[int], mutation_rate: float) -> None:
    n = len(ind)
    if random.random() < mutation_rate:
        i, j = random.sample(range(n), 2)
        ind[i], ind[j] = ind[j], ind[i]

def evolve(n: int, pop_size: int, generations: int, tournament_k: int, mutation_rate: float) -> Tuple[List[int], int]:
    population = [create_individual(n) for _ in range(pop_size)]
    best = min(population, key=fitness)
    best_fit = fitness(best)
    if best_fit == 0:
        return best, 0
    for gen in range(1, generations+1):
        new_pop = []
        while len(new_pop) < pop_size:
            parent1 = tournament_selection(population, tournament_k)
            parent2 = tournament_selection(population, tournament_k)
            child1, child2 = order_crossover(parent1, parent2)
            swap_mutation(child1, mutation_rate)
            swap_mutation(child2, mutation_rate)
            new_pop.append(child1)
            if len(new_pop) < pop_size:
                new_pop.append(child2)
        population = new_pop
        current_best = min(population, key=fitness)
        current_best_fit = fitness(current_best)
        if current_best_fit < best_fit:
            best = current_best
            best_fit = current_best_fit
        if best_fit == 0:
            return best, gen
    return best, generations


def visualize_evolution(n: int, pop_size: int, generations: int, tournament_k: int, mutation_rate: float, delay_ms: int = 200):
    if tk is None:
        print('tkinter no disponible en este entorno.')
        return
    # Create initial population
    population = [create_individual(n) for _ in range(pop_size)]
    best = min(population, key=fitness)

    cell = 40
    root = tk.Tk()
    root.title(f'N-Queens EA visual (N={n})')
    canvas = tk.Canvas(root, width=cell*n, height=cell*n)
    canvas.pack()

    def draw_board(solution, gen: int = None):
        canvas.delete('all')
        for r in range(n):
            for c in range(n):
                x0, y0 = c*cell, r*cell
                color = '#EEE' if (r+c) % 2 == 0 else '#999'
                canvas.create_rectangle(x0, y0, x0+cell, y0+cell, fill=color)
        # draw queens
        for c, r in enumerate(solution):
            x, y = c*cell+cell*0.1, r*cell+cell*0.1
            canvas.create_oval(x, y, x+cell*0.8, y+cell*0.8, fill='red')
        # mostrar aptitud del individuo mostrado
        if gen is None:
            gen_text = 'generación=N/A'
        else:
            gen_text = f'generación={gen}'
        canvas.create_text(10, 10, anchor='nw', text=f'{gen_text}  aptitud={fitness(solution)}', fill='white')

    def step(gen=0):
        nonlocal population, best
        if gen >= generations or fitness(best) == 0:
            print('Visualización terminada.')
            return
        # one generation
        new_pop = []
        while len(new_pop) < pop_size:
            parent1 = tournament_selection(population, tournament_k)
            parent2 = tournament_selection(population, tournament_k)
            child1, child2 = order_crossover(parent1, parent2)
            swap_mutation(child1, mutation_rate)
            swap_mutation(child2, mutation_rate)
            new_pop.append(child1)
            if len(new_pop) < pop_size:
                new_pop.append(child2)
        population = new_pop
        current_best = min(population, key=fitness)
        if fitness(current_best) < fitness(best):
            best = current_best
        # log por consola para seguimiento
        print(f"generacion={gen+1} poblacion={pop_size} tasa_mutacion={mutation_rate} -> aptitud_mejor={fitness(best)} solucion={best}")
        draw_board(best, gen+1)
        root.after(delay_ms, lambda: step(gen+1))

    draw_board(best, 0)
    root.after(delay_ms, lambda: step(0))
    root.mainloop()

def run_experiment():
    Ns = [6, 8]
    pop_sizes = [20, 50, 100]
    mutation_rates = [0.05, 0.1, 0.2]
    tournament_k = 3
    max_generations = 2000
    repeats = 5

    rows = []
    print('Ejecutando experimentos:')
    for n in Ns:
        for pop in pop_sizes:
            for mu in mutation_rates:
                gens_list = []
                times = []
                found_count = 0
                for rep in range(repeats):
                    start = time.time()
                    solution, gens = evolve(n, pop, max_generations, tournament_k, mu)
                    elapsed = time.time() - start
                    fval = fitness(solution)
                    gens_list.append(gens)
                    times.append(elapsed)
                    if fval == 0:
                        found_count += 1
                    rows.append((n, pop, tournament_k, mu, rep+1, gens, fval, solution, round(elapsed,6)))
                    print(f"N={n} poblacion={pop} tasa_mutacion={mu} repeticion={rep+1} -> generaciones={gens} aptitud={fval} tiempo_s={round(elapsed,6)}s solucion={solution}")
                avg_gens = sum(gens_list)/len(gens_list)
                avg_time = sum(times)/len(times)
                print(f"Resumen N={n} poblacion={pop} tasa_mutacion={mu} -> encontrado {found_count}/{repeats}, promedio_generaciones={avg_gens:.2f}, tiempo_promedio_s={avg_time:.4f}s")

    # write detailed CSV
    with open('results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['N','poblacion','torneo_k','tasa_mutacion','repeticion','generaciones','aptitud','solucion','tiempo_s'])
        for r in rows:
            writer.writerow(r)


def prompt_visual_params(defaults=None):
    if tk is None:
        print('tkinter no disponible.')
        return None
    if defaults is None:
        defaults = {'n':8, 'poblacion':50, 'tasa_mutacion':0.1, 'generaciones':200, 'delay_ms':200}

    root = tk.Tk()
    root.title('Parámetros visualización - N-Queens')

    entries = {}
    def add_field(label_text, key, row):
        tk.Label(root, text=label_text).grid(row=row, column=0, sticky='w', padx=6, pady=4)
        var = tk.StringVar(value=str(defaults.get(key)))
        e = tk.Entry(root, textvariable=var)
        e.grid(row=row, column=1, padx=6, pady=4)
        entries[key] = var

    add_field('N (tamaño tablero):', 'n', 0)
    add_field('Población:', 'poblacion', 1)
    add_field('Tasa de mutación:', 'tasa_mutacion', 2)
    add_field('Generaciones máximas:', 'generaciones', 3)
    add_field('Delay GUI (ms):', 'delay_ms', 4)

    result = {}

    def on_start():
        try:
            n = int(entries['n'].get())
            poblacion = int(entries['poblacion'].get())
            tasa = float(entries['tasa_mutacion'].get())
            generaciones = int(entries['generaciones'].get())
            delay_ms = int(entries['delay_ms'].get())
            result.update({'n':n, 'poblacion':poblacion, 'tasa_mutacion':tasa, 'generaciones':generaciones, 'delay_ms':delay_ms})
            root.destroy()
        except Exception as e:
            try:
                from tkinter import messagebox
                messagebox.showerror('Error', f'Entrada inválida: {e}')
            except Exception:
                print('Entrada inválida:', e)

    def on_cancel():
        root.destroy()

    btn_start = tk.Button(root, text='Iniciar', command=on_start)
    btn_start.grid(row=5, column=0, padx=6, pady=8)
    btn_cancel = tk.Button(root, text='Cancelar', command=on_cancel)
    btn_cancel.grid(row=5, column=1, padx=6, pady=8)

    root.mainloop()
    return result if result else None

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='N-Queens EA')
    parser.add_argument('--visual', action='store_true', help='Lanzar interfaz visual para un ejemplo')
    parser.add_argument('--n', type=int, default=8, help='Tamaño N del tablero para la visualización')
    parser.add_argument('--poblacion', type=int, default=50, help='Tamaño de la población para la visualización')
    parser.add_argument('--tasa_mutacion', type=float, default=0.1, help='Tasa de mutación para la visualización')
    parser.add_argument('--generaciones', type=int, default=200, help='Número máximo de generaciones para la visualización')
    parser.add_argument('--delay_ms', type=int, default=200, help='Delay en ms entre actualizaciones de la GUI')
    parser.add_argument('--grid', action='store_true', help='Ejecutar rejilla ampliada de experimentos (más lenta)')
    args = parser.parse_args()
    if args.visual:
        # pedir parámetros por formulario y luego lanzar visualización
        params = prompt_visual_params({'n':args.n, 'poblacion':args.poblacion, 'tasa_mutacion':args.tasa_mutacion, 'generaciones':args.generaciones, 'delay_ms':args.delay_ms})
        if params:
            visualize_evolution(n=params['n'], pop_size=params['poblacion'], generations=params['generaciones'], tournament_k=3, mutation_rate=params['tasa_mutacion'], delay_ms=params['delay_ms'])
    elif args.grid:
        # rejilla ampliada: Ns y tasas extendidas
        Ns = [2, 4, 6, 8, 10]
        pop_sizes = [20, 50, 100]
        mutation_rates = [0.05, 0.1, 0.2, 0.5, 0.7, 1.0]
        tournament_k = 3
        max_generations = 2000
        repeats = 5
        rows = []
        print('Ejecutando rejilla ampliada (esto puede tardar)...')
        for n in Ns:
            for pop in pop_sizes:
                for mu in mutation_rates:
                    for rep in range(repeats):
                        start = time.time()
                        solution, gens = evolve(n, pop, max_generations, tournament_k, mu)
                        elapsed = time.time() - start
                        fval = fitness(solution)
                        rows.append((n, pop, tournament_k, mu, rep+1, gens, fval, solution, round(elapsed,6)))
                        print(f"N={n} poblacion={pop} tasa_mutacion={mu} repeticion={rep+1} -> generaciones={gens} aptitud={fval} tiempo_s={round(elapsed,6)}s solucion={solution}")
        with open('results_extended.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['N','poblacion','torneo_k','tasa_mutacion','repeticion','generaciones','aptitud','solucion','tiempo_s'])
            for r in rows:
                writer.writerow(r)
        print('Rejilla finalizada. Resultados en results_extended.csv')
    else:
        run_experiment()
