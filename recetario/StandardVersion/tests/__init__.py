import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AQUI.parent))  # database, domain, repositories, services
sys.path.insert(1, str(AQUI))  # ui/ de esta versión, antes que cualquier otro
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo
