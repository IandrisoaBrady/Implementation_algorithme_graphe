import random
from collections import deque
from neo4j import GraphDatabase

# Génération du graphe 
def CreerGrapheNonOriente(S, A):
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

    graphe = {s: [] for s in sommets}
    for (u, v) in aretes:
        graphe[u].append(v)
        graphe[v].append(u)

    return graphe
    
# Import dans Neo4j (adapté de graphe_neo4j.py)

def importer_graphe(driver, graphe):
    aretes_uniques = set()
    for u, voisins in graphe.items():
        for v in voisins:
            aretes_uniques.add(tuple(sorted((u, v))))

    with driver.session() as session:
        # Nettoyage préalable (utile si on relance le script plusieurs fois)
        session.run("MATCH (n:Sommet) DETACH DELETE n")

        # Création des sommets
        for sommet in graphe.keys():
            session.run("MERGE (n:Sommet {id: $id})", id=sommet)

        # Création des relations (non orientées)
        for u, v in aretes_uniques:
            session.run(
                """
                MATCH (a:Sommet {id: $u}), (b:Sommet {id: $v})
                MERGE (a)-[:RELIE]-(b)
                """,
                u=u, v=v
            )

# Parcours en largeur (BFS) interrogeant Neo4j

def tous_les_sommets(driver):
    """Récupère tous les sommets présents dans Neo4j"""
    with driver.session() as session:
        result = session.run("MATCH (n:Sommet) RETURN n.id AS id")
        return [record["id"] for record in result]


def succ_neo4j(driver, sommet):
    """
    renvoie la liste des voisins du sommet donné, en interrogeant directement Neo4j.
    """
    with driver.session() as session:
        result = session.run(
            """
            MATCH (a:Sommet {id: $id})-[:RELIE]-(b:Sommet)
            RETURN b.id AS voisin
            """,
            id=sommet
        )
        return [record["voisin"] for record in result]


def BFS(driver, s0):
    """
    Implémentation fidèle de BFS
    """
    sommets = tous_les_sommets(driver)

    couleur = {s: "blanc" for s in sommets}
    pi = {s: None for s in sommets}

    f = deque()
    f.append(s0)
    couleur[s0] = "gris"

    while f:
        sk = f[0]  # le sommet le plus ancien dans la file (on ne le retire pas encore)

        for si in succ_neo4j(driver, sk):
            if couleur[si] == "blanc":
                f.append(si)
                couleur[si] = "gris"
                pi[si] = sk

        f.popleft()             # on enlève sk de la file
        couleur[sk] = "noir"    # on le colorie en noir

    return pi


def afficher_arborescence(pi, s0):
    print(f"\nArborescence π du parcours BFS à partir de {s0} :")
    print(f"{'Sommet':>8} | {'Père (π)':>8}")
    print("-" * 21)
    for sommet in sorted(pi.keys()):
        pere = pi[sommet] if pi[sommet] is not None else "-"
        marque = " (racine)" if sommet == s0 else ""
        print(f"{sommet:>8} | {str(pere):>8}{marque}")

# Programme principal

if __name__ == "__main__":
    # Connexion à Neo4j (adapte l'URI / les identifiants si besoin)
    uri = "bolt://localhost:7687"
    utilisateur = "neo4j"
    mot_de_passe = "neo4j"
    driver = GraphDatabase.driver(uri, auth=(utilisateur, mot_de_passe))

    # 1. Génération du graphe
    g = CreerGrapheNonOriente(6, 7)
    print("Graphe généré (liste d'adjacence) :", g)

    # 2. Import dans Neo4j
    importer_graphe(driver, g)
    print("Graphe importé dans Neo4j.")

    # 3. Parcours en largeur à partir du sommet 0
    s0 = 0
    pi = BFS(driver, s0)
    afficher_arborescence(pi, s0)

    driver.close()
