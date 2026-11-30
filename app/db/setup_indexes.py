from app.config import settings
from app.db.collections import ensure_indexes
from app.db.mongo import close_mongo_client, get_database


def main() -> None:
    try:
        database = get_database()
        ensure_indexes(database)
        print(f"Database: {database.name}")
        for collection_name in (
            settings.devices_collection,
            settings.alerts_collection,
        ):
            index_names = [
                index["name"]
                for index in database[collection_name].list_indexes()
            ]
            print(f"{collection_name} indexes: {', '.join(index_names)}")
    finally:
        close_mongo_client()


if __name__ == "__main__":
    main()