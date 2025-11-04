import pandas as pd
import psycopg2 # type: ignore
from psycopg2.extras import execute_values # type: ignore
from datetime import datetime

# ============================================
# CONFIGURATION
# ============================================

# Paramètres de connexion PostgreSQL
DB_CONFIG = {
    'host': 'localhost',
    'port': 5433,
    'database': 'sentiment_db',
    'user': 'postgres',
    'password': '964Cfxgr@'
}

# Chemin du fichier CSV
CSV_PATH = '/home/alphonse/data_science360/Datascientistflow360/avis_senegal_consistent_emojis.csv'

# Listes de prénoms et noms sénégalais
PRENOMS = [
    "Alphonse", "Aïssatou", "Cheikh", "Fatou", "Mamadou",
    "Khady", "Serigne", "Mariama", "Pape", "Sokhna",
    "Babacar", "Aminata", "Ousmane", "Adama", "Astou",
    "Modou", "Bineta", "Ibrahima", "Dieynaba", "Mame"
]

NOMS = [
    "Ndiaye", "Diop", "Fall", "Ba", "Faye",
    "Sow", "Sarr", "Kane", "Diagne", "Ndour",
    "Gaye", "Niang", "Cissé", "Seck", "Sy",
    "Thiam", "Diallo", "Mbaye", "Camara", "Ndiour"
]


# ============================================
# FONCTIONS UTILITAIRES
# ============================================

def generer_nom_deterministe(user_id):
    """
    Génère un prénom et nom de manière déterministe basé sur le User ID.
    Exemple: user1585 aura toujours le même nom/prénom
    
    ⚠️ Suppose que les données sont déjà nettoyées (User ID valide)
    """
    # Extraire le numéro du user_id (ex: "user1585" -> 1585)
    numero = int(user_id.replace('user', ''))
    
    # Utiliser le modulo pour avoir des indices cohérents
    prenom_index = numero % len(PRENOMS)
    nom_index = (numero // len(PRENOMS)) % len(NOMS)
    
    return PRENOMS[prenom_index], NOMS[nom_index]


def extraire_clients_uniques(csv_path):
    """
    Lit le CSV et extrait les clients uniques avec leurs informations.
    """
    print(f"📖 Lecture du fichier CSV: {csv_path}")
    df = pd.read_csv(csv_path)
    
    print(f"✅ {len(df)} lignes chargées")
    print(f"🔍 Colonnes disponibles: {df.columns.tolist()}")
    
    # Nettoyer les User ID (supprimer les NaN et valeurs invalides)
    df_clean = df.dropna(subset=['User ID'])
    print(f"🧹 {len(df_clean)} lignes après nettoyage des User ID vides")
    
    # Garder seulement la première occurrence de chaque User ID
    df_unique = df_clean.drop_duplicates(subset=['User ID'], keep='first')
    
    print(f"👥 {len(df_unique)} clients uniques identifiés")
    
    # Préparer les données pour insertion
    clients = []
    erreurs = 0
    
    for _, row in df_unique.iterrows():
        try:
            user_id = row['User ID']
            prenom, nom = generer_nom_deterministe(user_id)
            localisation = row['Location']
            
            # Vérifier que la localisation n'est pas NaN
            if pd.isna(localisation):
                localisation = "Non spécifié"
            
            clients.append({
                'user_id': str(user_id).strip(),
                'prenom': prenom,
                'nom': nom,
                'localisation': str(localisation).strip()
            })
        except Exception as e:
            erreurs += 1
            print(f"⚠️  Erreur pour User ID '{row['User ID']}': {e}")
    
    if erreurs > 0:
        print(f"⚠️  {erreurs} clients ignorés en raison d'erreurs")
    
    return clients


def creer_table_clients(conn):
    """
    Crée la table clients dans PostgreSQL si elle n'existe pas.
    """
    create_table_query = """
    CREATE TABLE IF NOT EXISTS clients (
        user_id VARCHAR(20) PRIMARY KEY,
        prenom VARCHAR(50) NOT NULL,
        nom VARCHAR(50) NOT NULL,
        localisation VARCHAR(100) NOT NULL,
        date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    with conn.cursor() as cur:
        cur.execute(create_table_query)
        conn.commit()
    
    print("✅ Table 'clients' créée ou déjà existante")


def inserer_clients(conn, clients):
    """
    Insère les clients dans PostgreSQL avec gestion des doublons.
    """
    insert_query = """
    INSERT INTO clients (user_id, prenom, nom, localisation)
    VALUES %s
    ON CONFLICT (user_id) DO NOTHING;
    """
    
    # Préparer les données pour l'insertion en masse
    values = [
        (c['user_id'], c['prenom'], c['nom'], c['localisation'])
        for c in clients
    ]
    
    with conn.cursor() as cur:
        execute_values(cur, insert_query, values)
        conn.commit()
        inserted = cur.rowcount
    
    print(f"✅ {inserted} clients insérés dans PostgreSQL")


def verifier_insertion(conn):
    """
    Vérifie l'insertion en affichant quelques exemples.
    """
    query = """
    SELECT user_id, prenom, nom, localisation, date_creation
    FROM clients
    ORDER BY user_id
    LIMIT 10;
    """
    
    with conn.cursor() as cur:
        cur.execute(query)
        results = cur.fetchall()
    
    print("\n📊 Aperçu des 10 premiers clients:")
    print("-" * 80)
    for row in results:
        print(f"{row[0]} | {row[1]} {row[2]} | {row[3]} | {row[4]}")
    
    # Compter le total
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM clients;")
        total = cur.fetchone()[0]
    
    print("-" * 80)
    print(f"📈 Total clients dans la base: {total}")


# ============================================
# PROGRAMME PRINCIPAL
# ============================================

def main():
    print("=" * 80)
    print("🚀 INGESTION DES CLIENTS DANS POSTGRESQL")
    print("=" * 80)
    print()
    
    try:
        # Étape 1: Extraire les clients uniques du CSV
        clients = extraire_clients_uniques(CSV_PATH)
        
        print()
        print("=" * 80)
        print("🔌 Connexion à PostgreSQL...")
        
        # Étape 2: Connexion à PostgreSQL
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Connexion établie")
        
        # Étape 3: Créer la table
        creer_table_clients(conn)
        
        # Étape 4: Insérer les clients
        print()
        print("💾 Insertion des clients...")
        inserer_clients(conn, clients)
        
        # Étape 5: Vérification
        print()
        verifier_insertion(conn)
        
        # Fermeture
        conn.close()
        print()
        print("=" * 80)
        print("✅ INGESTION TERMINÉE AVEC SUCCÈS!")
        print("=" * 80)
        
    except FileNotFoundError:
        print(f"❌ ERREUR: Fichier CSV introuvable: {CSV_PATH}")
    except psycopg2.OperationalError as e:
        print(f"❌ ERREUR DE CONNEXION PostgreSQL: {e}")
        print("\n💡 Vérifiez que:")
        print("   - Le conteneur Docker est bien démarré")
        print("   - Le port 5433 est accessible")
        print("   - Les credentials sont corrects")
    except Exception as e:
        print(f"❌ ERREUR INATTENDUE: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()