"""Localizacao da pasta de cache, onde fica o codigo de terceiros (fora do repositorio)."""
import os

CACHE = os.environ.get("ECLESIASIM_CACHE", os.path.expanduser("~/eclesiasim-outros-simuladores"))


def parar():
    return os.path.exists(os.path.join(CACHE, "PARAR"))
