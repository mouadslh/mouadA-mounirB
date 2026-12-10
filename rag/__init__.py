"""Paquet rag : charge .env quand python-dotenv est installé (mode RAG local)."""
try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    # L'image API légère expose aussi les routes RAG, mais peut démarrer avec le RAG désactivé.
    pass
else:
    load_dotenv()
