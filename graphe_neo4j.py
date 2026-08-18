from neo4j import GraphDatabase

def importer_graphe(driver, graphe):
    with driver.session() as session:
        # Créer tous les sommets
        for sommet in graphe.keys():
            session.run(
                "MERGE (n:Sommet {id: $id})",
                id=sommet
            )
        
        # Créer toutes les relations
        for u, voisins in graphe.items():
            for v in voisins:
                session.run(
                    """
                    MATCH (a:Sommet {id: $u}), (b:Sommet {id: $v})
                    MERGE (a)-[:RELIE]->(b)
                    """,
                    u=u, v=v
                )

uri = "bolt://localhost:7687"
utilisateur = "neo4j"
mot_de_passe = "neo4j"

driver = GraphDatabase.driver(uri, auth=(utilisateur, mot_de_passe))

# Exemple de graphe
g = {0: [1, 4, 3, 2, 5], 1: [0, 2, 4, 3], 2: [1, 3, 0], 3: [0, 2, 1, 5], 4: [0, 1, 5], 5: [4, 0, 3]}

importer_graphe(driver, g)
driver.close()