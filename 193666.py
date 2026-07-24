import numpy as np
from scipy.linalg import lu_factor, lu_solve, inv

# Dane wejściowe
Qa = 200.0    # [m³/h]
ca = 2.0      # [mg/m³]
Ws_old = 1500.0  # [mg/h] - pierwotna emisja z papierosów
Ws_new = 800.0   # [mg/h] - ograniczona emisja z papierosów

Qb = 300.0    # [m³/h]
cb = 2.0      # [mg/m³]

Qc = 150.0    # [m³/h] - pokój dziecięcy
Qd = 350.0    # [m³/h] - pomieszczenie z grillem
Wg_old = 2500.0  # [mg/h] - pierwotna emisja z grilla
Wg_new = 1200.0  # [mg/h] - ograniczona emisja z grilla

E12 = 25.0    # [m³/h] - wymiana między pomieszczeniami
E23 = 50.0
E34 = 50.0
E35 = 25.0

# Macierz układu równań
A = np.array([
    [-E12, E12, 0, 0, 0],
    [E12, -E12-E23, E23, 0, 0],
    [0, E23, -E23-E34-E35, E34, E35],
    [0, 0, E34, -E34-Qc, 0],
    [0, 0, E35, 0, -E35-Qd]
])

# Rozkład LU
lu, piv = lu_factor(A)

# Funkcja obliczająca stężenia
def calculate_concentrations(Ws, Wg):
    b = np.array([-Qa*ca - Ws, -Qb*cb, 0, 0, -Wg])
    return lu_solve((lu, piv), b)

# 1. Obliczenia stężeń przed ograniczeniem emisji
c_old = calculate_concentrations(Ws_old, Wg_old)

# 2. Obliczenia stężeń po ograniczeniu emisji
c_new = calculate_concentrations(Ws_new, Wg_new)

# 3. Obliczenie zmian stężeń
delta = c_new - c_old
percent_change = (delta / c_old) * 100

# 4. Analiza udziałów w pokoju dziecięcym (c4)
def contribution_analysis(source_vector):
    return lu_solve((lu, piv), source_vector)[3]  # Zwraca tylko c4

contributions = {
    "Ulica": np.array([-Qa*ca, -Qb*cb, 0, 0, 0]),
    "Papierosy": np.array([-Ws_new, 0, 0, 0, 0]),
    "Grill": np.array([0, 0, 0, 0, -Wg_new])
}

total_c4 = c_new[3]

# 5. Wyniki
print("="*50)
print("ANALIZA STĘŻEŃ CO W POMIESZCZENIACH")
print("="*50)

print("\nSTĘŻENIA PRZED OGRANICZENIEM EMISJI:")
print(f"c1 (pom. z palaczami): {c_old[0]:.2f} mg/m³")
print(f"c2: {c_old[1]:.2f} mg/m³")
print(f"c3: {c_old[2]:.2f} mg/m³")
print(f"c4 (pokój dziecięcy): {c_old[3]:.2f} mg/m³")
print(f"c5 (pom. z grillem): {c_old[4]:.2f} mg/m³")

print("\nSTĘŻENIA PO OGRANICZENIU EMISJI:")
print(f"c1 (pom. z palaczami): {c_new[0]:.2f} mg/m³")
print(f"c2: {c_new[1]:.2f} mg/m³")
print(f"c3: {c_new[2]:.2f} mg/m³")
print(f"c4 (pokój dziecięcy): {c_new[3]:.2f} mg/m³")
print(f"c5 (pom. z grillem): {c_new[4]:.2f} mg/m³")

print("\nZMIANY STĘŻEŃ:")
print(f"Δc1: {delta[0]:.2f} mg/m³ ({percent_change[0]:.1f}%)")
print(f"Δc2: {delta[1]:.2f} mg/m³ ({percent_change[1]:.1f}%)")
print(f"Δc3: {delta[2]:.2f} mg/m³ ({percent_change[2]:.1f}%)")
print(f"Δc4: {delta[3]:.2f} mg/m³ ({percent_change[3]:.1f}%)")
print(f"Δc5: {delta[4]:.2f} mg/m³ ({percent_change[4]:.1f}%)")

print("\nUDZIAŁY ŹRÓDEŁ CO W POKOJU DZIECIĘCYM (c4):")
for name, vec in contributions.items():
    percent = contribution_analysis(vec) / total_c4 * 100
    print(f"{name}: {percent:.1f}%")

print("\nWRAŻLIWOŚĆ c4 NA ZMIANY ŹRÓDEŁ:")
print(f"Zmiana c4 na 100 mg/h wzrost emisji z papierosów: {contribution_analysis(np.array([-100, 0, 0, 0, 0])):.4f} mg/m³")
print(f"Zmiana c4 na 100 mg/h wzrost emisji z grilla: {contribution_analysis(np.array([0, 0, 0, 0, -100])):.4f} mg/m³")

# 6. Analiza macierzy (dodatkowe informacje)
print("\n" + "="*50)
print("DODATKOWE INFORMACJE O MODELU")
print("="*50)
print("\nMACIERZ WSPÓŁCZYNNIKÓW A:")
print(np.round(A, 2))

A_inv = inv(A)
print("\nMACIERZ ODWROTNA A⁻¹:")
print(np.round(A_inv[:5,:5], 5))  # Wyświetlamy fragment dla czytelności
