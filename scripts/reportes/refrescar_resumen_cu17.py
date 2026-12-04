import argparse
import os

from dotenv import load_dotenv
from pymongo import MongoClient

from data.reporte_cu17_repository import ReporteCU17Repository


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Materializa el resumen diario usado por el reporte CU-17."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Ejecuta la agregación y reemplaza atómicamente el resumen CU-17.",
    )
    args = parser.parse_args()
    if not args.apply:
        print(
            "No se modificó MongoDB. Vuelve a ejecutar con "
            "--apply para recalcular y publicar resumen_cu17."
        )
        return 0

    load_dotenv()
    with MongoClient(
        os.getenv("MONGO_URI", "mongodb://localhost:27017"),
        serverSelectionTimeoutMS=int(
            os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "5000")
        ),
        socketTimeoutMS=int(os.getenv("MONGO_SOCKET_TIMEOUT_MS", "10000")),
        tz_aware=True,
    ) as client:
        repository = ReporteCU17Repository(client=client)
        document_count = repository.refrescar_resumen()
    print(f"Resumen CU-17 actualizado correctamente: {document_count} filas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
