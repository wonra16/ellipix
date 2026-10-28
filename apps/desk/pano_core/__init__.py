"""Business rules of the desk, shared by the local server (FileStore) and the cloud (PgStore via rota_api).

Rule: every handler is ``handler(store, actor, request) -> answer``; HTTP stays in apps/desk/server.py.
WS-1 owns kimlik (who is asking), kurallar (red lines), defter (change ledger), yetenek (capabilities).
Other work streams add their own modules here (plan, kart, tuval, kuyruk, bildirim ...).
"""
