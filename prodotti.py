from connessione import connessione

def aggiungi_prodotto(nome, descrizione, prezzo, stock, categoria, disponibilita = True):
        cursor = connessione.cursor(dictionary=True)
        if not all([nome, descrizione, prezzo, stock, categoria, disponibilita]):
         print("Compila i campi per proseguire")
        else:
            sql_insert = """INSERT INTO prodotti(nome, descrizione, prezzo, stock, categoria, disponibilita)
           VALUES(%s, %s, %s, %s, %s, %s)
        """
            cursor.execute(sql_insert, (nome, descrizione, prezzo, stock, categoria, disponibilita))
            connessione.commit()
            cursor.close()
            return "Progetto aggiunto con successo"
       
def visualizzi_prodotti(connessione, categoria=None, disponibili_solo=False):
    cursor = connessione.cursor(dictionary=True)

    query = "SELECT * FROM prodotti WHERE 1=1"
    params = []

    if categoria:
        query += " AND categoria = %s"
        params.append(categoria)
    
    if disponibili_solo:
        query += " AND disponibilita = TRUE"
    
    cursor.execute(query, params)
    prodotti = cursor.fetchall()
    cursor.close()
    return prodotti


def aggiorna_prodotto(connessione, id_prodotto, nome, descrizione, prezzo, stock, categoria, disponibilita = True):
    cursor = connessione.cursor(dictionary = True)
    if not all([nome, descrizione, prezzo, stock, categoria, disponibilita]):
        print("Compila i campi per proseguire" "error")
    else:
        sql_update = """
         UPDATE Prodotto SET 
            nome = %s, 
            descrizione = %s, 
            prezzo = %s, 
            stock = %s, 
            categoria = %s, 
            disponibilita = %s
            WHERE id = %s
        """

        lista_parametri = (nome, descrizione, prezzo, stock, categoria, disponibilita, id_prodotto)
        cursor.execute(sql_update, lista_parametri)
        connessione.commit()
        cursor.close()
        
        
def elimina_prodotto(connessione, id_prodotto):
    cursor = connessione.cursor(dictionary = True)
    if not id_prodotto:
        print("devi inserire l'id del prodotto che desideri eliminare" "error")
    elif id_prodotto.isdigit():
        print("L'id è formato da numeri positivi", "error")
    else:
        sql_delete = "DELETE FROM Prodotto WHERE id = %s"
        cursor.execute(sql_delete, (id_prodotto,))
        connessione.commit()
        cursor.close()
    
    

