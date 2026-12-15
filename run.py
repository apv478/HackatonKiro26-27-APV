"""Arranque local.

    python run.py           → http://127.0.0.1:5000
    python run.py --seed    → borra la base de datos y carga los datos sintéticos de data/
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from umbral import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    if "--seed" in sys.argv:
        from umbral import seed

        with app.app_context():
            result = seed.load(ROOT / "data" / seed.DATA_FILE)
        print(f"Datos sintéticos cargados: {result['donors']} donantes, "
              f"{result['donations']} donaciones, {result['certificates']} certificados, "
              f"{result['recurring']} donaciones periódicas.")
        sys.exit(0)
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
