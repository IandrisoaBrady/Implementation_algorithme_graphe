import random

def CreerGrapheOriente(S, A):
    # Sommets numérotés de 0 à S-1
    sommets = list(range(S))
    aretes = set()
    
    max_aretes = S * (S - 1)  # on ne diviser par 2 car (u,v) et (v,u) sont distincts par rapport à la graphe non-orientée
    if A > max_aretes:
        raise ValueError(f"Trop d'arêtes demandées : max possible = {max_aretes}")
    
    while len(aretes) < A:
        u = random.randint(0, S - 1)
        v = random.randint(0, S - 1)
        if u != v:
            arete = (u, v)  # pas de sorted() car le sens compte
            aretes.add(arete)
    
    # Construction de la liste d'adjacence
    graphe = {s: [] for s in sommets}
    for (u, v) in aretes:
        graphe[u].append(v) # plus besoin d'ajouter vice versa car on a un seul sens
    
    return graphe

# Exemple d'utilisation
g = CreerGrapheOriente(6, 11)
print(g)