from db_singleton_log import LogDB
import logging

def main():
    # Activamos logs de depuración (opcional)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    print("=== Leyendo registros de la tabla CorporateLog ===")

    # Obtenemos la instancia singleton
    log_db = LogDB.instance()

    # Recuperamos todos los registros
    logs = log_db.get_all_logs()

    # Mostramos resultados
    if not logs:
        print("No se encontraron registros en CorporateLog.")
    else:
        print(f"Se encontraron {len(logs)} registros:\n")
        for i, log in enumerate(logs, 1):
            print(f"{i}. {log}")

if __name__ == "__main__":
    main()
