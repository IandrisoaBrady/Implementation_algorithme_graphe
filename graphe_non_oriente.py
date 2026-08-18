import random

def CreerGrapheNonOriente(S, A):
    # Sommets numérotés de 0 à S-1
    sommets = list(range(S))
    aretes = set()
    
    max_aretes = S * (S - 1) // 2
    if A > max_aretes:
        raise ValueError(f"Trop d'arêtes demandées : max possible = {max_aretes}")
    
    while len(aretes) < A:
        u = random.randint(0, S - 1)
        v = random.randint(0, S - 1)
        if u != v:
            arete = tuple(sorted((u, v)))  # évite (1,2) et (2,1) en double
            aretes.add(arete)
    
    # Construction de la liste d'adjacence
    graphe = {s: [] for s in sommets}
    for (u, v) in aretes:
        graphe[u].append(v)
        graphe[v].append(u)
    
    return graphe

# Ceci est une exemple d'utilisation de la graphe
g = CreerGrapheNonOriente(6, 11)
print(g)