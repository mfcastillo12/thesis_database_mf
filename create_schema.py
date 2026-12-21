"""
Creates the Thesis database schema in XAMPP (MySQL/MariaDB).
Requires: pip install mysql-connector-python
"""
import mysql.connector
from mysql.connector import Error

DB_NAME = "thesis_db"

# Default XAMPP credentials: user root, empty password, port 3306
CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
}

# Order matters: parent tables first, so foreign keys can resolve.
TABLES = [
    ("supplier", """
        CREATE TABLE IF NOT EXISTS supplier (
            supplier_id INT AUTO_INCREMENT PRIMARY KEY,
            name        VARCHAR(100) NOT NULL,
            country     VARCHAR(100)
        ) ENGINE=InnoDB
    """),
    ("manufacturer", """
        CREATE TABLE IF NOT EXISTS manufacturer (
            manufacturer_id INT AUTO_INCREMENT PRIMARY KEY,
            name            VARCHAR(100) NOT NULL,
            country         VARCHAR(100)
        ) ENGINE=InnoDB
    """),
    ("location", """
        CREATE TABLE IF NOT EXISTS location (
            location_id INT AUTO_INCREMENT PRIMARY KEY,
            department  VARCHAR(100) NOT NULL,
            room        INT
        ) ENGINE=InnoDB
    """),
    ("certification", """
        CREATE TABLE IF NOT EXISTS certification (
            certification_id INT AUTO_INCREMENT PRIMARY KEY,
            cert_type        VARCHAR(100) NOT NULL,
            issue_date       DATE,
            expiration_date  DATE
        ) ENGINE=InnoDB
    """),
    ("operator_information", """
        CREATE TABLE IF NOT EXISTS operator_information (
            operator_id INT AUTO_INCREMENT PRIMARY KEY,
            name        VARCHAR(100) NOT NULL,
            role        VARCHAR(100)
        ) ENGINE=InnoDB
    """),
    ("instrument", """
        CREATE TABLE IF NOT EXISTS instrument (
            instrument_id    INT AUTO_INCREMENT PRIMARY KEY,
            serial_number    INT NOT NULL UNIQUE,
            instrument_name  VARCHAR(100) NOT NULL,
            purchase_date    DATE,
            manufacturer_id  INT,
            supplier_id      INT,
            location_id      INT,
            certification_id INT,
            FOREIGN KEY (manufacturer_id)  REFERENCES manufacturer(manufacturer_id),
            FOREIGN KEY (supplier_id)      REFERENCES supplier(supplier_id),
            FOREIGN KEY (location_id)      REFERENCES location(location_id),
            FOREIGN KEY (certification_id) REFERENCES certification(certification_id)
        ) ENGINE=InnoDB
    """),
    ("consumable", """
        CREATE TABLE IF NOT EXISTS consumable (
            asset_id         INT AUTO_INCREMENT PRIMARY KEY,
            lot_number       INT NOT NULL,
            quantity_in_stock INT DEFAULT 0,
            consumable_name  VARCHAR(100) NOT NULL,
            expiration_date  DATE,
            manufacturer_id  INT,
            supplier_id      INT,
            location_id      INT,
            certification_id INT,
            FOREIGN KEY (manufacturer_id)  REFERENCES manufacturer(manufacturer_id),
            FOREIGN KEY (supplier_id)      REFERENCES supplier(supplier_id),
            FOREIGN KEY (location_id)      REFERENCES location(location_id),
            FOREIGN KEY (certification_id) REFERENCES certification(certification_id)
        ) ENGINE=InnoDB
    """),
    ("calibration_record", """
        CREATE TABLE IF NOT EXISTS calibration_record (
            calibration_id INT AUTO_INCREMENT PRIMARY KEY,
            serial_number  INT NOT NULL,
            performed      BOOLEAN DEFAULT FALSE,
            due_date       DATE,
            FOREIGN KEY (serial_number) REFERENCES instrument(serial_number)
                ON DELETE CASCADE
        ) ENGINE=InnoDB
    """),
    ("usage_log", """
        CREATE TABLE IF NOT EXISTS usage_log (
            usage_log_id  INT AUTO_INCREMENT PRIMARY KEY,
            start_time    DATETIME NOT NULL,
            end_time      DATETIME,
            serial_number INT NOT NULL,
            patient_id    INT,
            operator_id   INT NOT NULL,
            FOREIGN KEY (serial_number) REFERENCES instrument(serial_number),
            FOREIGN KEY (operator_id)   REFERENCES operator_information(operator_id)
        ) ENGINE=InnoDB
    """),
    ("stock", """
        CREATE TABLE IF NOT EXISTS stock (
            stock_id            INT AUTO_INCREMENT PRIMARY KEY,
            asset_id            INT NOT NULL,
            stock_type          VARCHAR(50),
            unit_of_measurement VARCHAR(20),
            cost                DECIMAL(10,2),
            storage_conditions  VARCHAR(255),
            sterile             BOOLEAN DEFAULT FALSE,
            critical_item       BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (asset_id) REFERENCES consumable(asset_id)
                ON DELETE CASCADE
        ) ENGINE=InnoDB
    """),
    ("usage_log_consumable", """
        CREATE TABLE IF NOT EXISTS usage_log_consumable (
            usage_log_consumable_id INT AUTO_INCREMENT PRIMARY KEY,
            operator_id INT NOT NULL,
            asset_id    INT NOT NULL,
            quantity    INT NOT NULL,
            FOREIGN KEY (operator_id) REFERENCES operator_information(operator_id),
            FOREIGN KEY (asset_id)    REFERENCES consumable(asset_id)
        ) ENGINE=InnoDB
    """),
]

# Optional: the Asset table recreated as a view, as the teacher suggested.
ASSET_VIEW = """
    CREATE OR REPLACE VIEW asset AS
    SELECT instrument_id AS asset_id, 'instrument' AS asset_type,
           instrument_name AS name, manufacturer_id, supplier_id,
           location_id, certification_id
    FROM instrument
    UNION ALL
    SELECT asset_id, 'consumable', consumable_name,
           manufacturer_id, supplier_id, location_id, certification_id
    FROM consumable
"""


def main():
    conn = None
    try:
        conn = mysql.connector.connect(**CONFIG)
        cursor = conn.cursor()

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        print(f"Database '{DB_NAME}' ready.")

        for name, ddl in TABLES:
            cursor.execute(ddl)
            print(f"  table '{name}' created")

        cursor.execute(ASSET_VIEW)
        print("  view 'asset' created")

        conn.commit()
        print("Schema created successfully.")
    except Error as e:
        print(f"MySQL error: {e}")
    finally:
        if conn is not None and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    main()