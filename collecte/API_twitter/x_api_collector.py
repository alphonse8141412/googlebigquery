# import os
# import sys
# import tweepy
# import json
# import time # NOUVEAU
# import random # NOUVEAU
# from dotenv import load_dotenv
# from typing import List, Dict

# # --- Configuration des tentatives ---
# MAX_RETRIES = 5  # Nombre maximal de tentatives
# BACKOFF_BASE = 2 # Base du délai d'attente (2 secondes)

# # --- Ajout du dossier parent au PATH (inchangé) ---
# current_dir = os.path.dirname(os.path.abspath(__file__))
# parent_dir = os.path.dirname(os.path.dirname(current_dir))
# sys.path.append(parent_dir)

# try:
#     from kafka_producer import send_message, flush_producer 
# except ImportError:
#     print("FATAL: Impossible d'importer kafka_producer.py. Vérifiez le chemin sys.path.")
#     sys.exit(1)

# load_dotenv()
# MAX_TWEETS_PER_RUN = 10
# RAW_X_TOPIC = os.getenv("KAFKA_TOPIC_RAW_X", "raw_x_data")

# def get_x_client() -> tweepy.Client:
#     """Initialise le client Tweepy v2."""
#     bearer_token = os.getenv("X_BEARER_TOKEN")
#     if not bearer_token:
#         print("WARNING: X_BEARER_TOKEN non trouvé. La collecte échouera sans token.")
#         return None
#     return tweepy.Client(bearer_token)

# def fetch_x_data() -> List[Dict]:
#     """Récupère des tweets avec une gestion des erreurs 429."""
#     client = get_x_client()
#     if not client:
#         return []
        
#     query = "intelligence artificielle OR machine learning OR data science lang:fr -is:retweet" 
    
#     print(f"🔍 Lancement de la requête X pour {MAX_TWEETS_PER_RUN} tweets...")
    
#     for attempt in range(MAX_RETRIES):
#         try:
#             response = client.search_recent_tweets(
#                 query=query,
#                 max_results=MAX_TWEETS_PER_RUN,
#                 tweet_fields=["created_at", "public_metrics"],
#                 expansions=["author_id"],
#                 user_fields=["username", "public_metrics"]
#             )

#             tweets_collected = []
#             if response.data:
#                 users = {user.id: user for user in response.includes.get('users', [])}
                
#                 for tweet in response.data:
#                     user_info = users.get(tweet.author_id)
                    
#                     tweets_collected.append({
#                         "id": str(tweet.id),
#                         "text": tweet.text,
#                         "created_at": tweet.created_at.isoformat() if tweet.created_at else None,
#                         "likes": tweet.public_metrics.get('like_count', 0),
#                         "retweets": tweet.public_metrics.get('retweet_count', 0),
#                         "author_username": user_info.username if user_info else None,
#                         "source": "X_API_POC"
#                     })

#                 print(f"✅ {len(tweets_collected)} tweets récupérés.")
#                 return tweets_collected
            
#             # Si aucune donnée n'est renvoyée mais pas d'erreur, on sort (possible que la requête soit trop spécifique)
#             return []

#         except tweepy.TooManyRequests as e:
#             # Erreur 429 : Gérer l'attente
#             if attempt < MAX_RETRIES - 1:
#                 # Calculer le temps d'attente exponentiel (ex: 2, 4, 8, 16 secondes...)
#                 wait_time = (BACKOFF_BASE ** attempt) + random.uniform(0, 1)
#                 print(f"❌ Erreur 429: Limite de débit atteinte. Tentative {attempt + 1}/{MAX_RETRIES}. Attente de {wait_time:.2f} secondes avant de réessayer...")
#                 time.sleep(wait_time)
#             else:
#                 # Dernière tentative échouée
#                 print(f"❌ Erreur 429: Limite de débit atteinte après {MAX_RETRIES} tentatives. Abandon.")
#                 return []
        
#         except tweepy.TweepyException as e:
#             # Gérer toute autre erreur API (401, 404, etc.)
#             print(f"❌ Erreur API X (Tweepy): {e}")
#             return []
            
#     return [] # Si toutes les tentatives ont échoué

# def run_ingestion_poc():
#     """Fonction principale appelée par Airflow ou par l'exécution directe."""
#     print("--- Début du RUN PoC X API (Streaming) ---")
#     tweets_to_stream = fetch_x_data()

#     if not tweets_to_stream:
#         print("Aucune donnée collectée. Arrêt.")
#         return

#     print(f"⚡ Envoi de {len(tweets_to_stream)} messages vers Kafka Topic '{RAW_X_TOPIC}'...")
    
#     for tweet in tweets_to_stream:
#         send_message(RAW_X_TOPIC, tweet)

#     flush_producer()
#     print("--- FIN du RUN PoC X API ---")


# if __name__ == "__main__":
#     run_ingestion_poc()
