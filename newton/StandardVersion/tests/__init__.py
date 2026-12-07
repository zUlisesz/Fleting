import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AQUI.parent))  # analysis.py, optimizer.py, plotting.py
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo
