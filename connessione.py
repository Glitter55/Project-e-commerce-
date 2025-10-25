from mysql import connector

connessione = connector.connect(
    host='localhost',
    user='root',
    password='rooter',
    database='webapp'
)