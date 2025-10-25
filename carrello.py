from connessione import connessione
def crea_carrello(utente_id: int, data_creazione, data_ultimo_aggiornamento, items: list[dict] = None) -> dict:
    carrello = {
        "utente_id": utente_id,
        "data_creazione": data_creazione,
        "data_ultimo_aggiornamento": data_ultimo_aggiornamento,
        "items": []
        
    }

    if items:
        for item in items:
           
            if item.get("quantita", 0) > 0 and "prodotti_id" in item:
                carrello["items"].append({
                    "prodotti_id": item["prodotti_id"],
                    "quantita": item["quantita"]
                })
    
    return carrello

def visualizza_carrello(connessione ,utente_id):
    cursor = connessione.cursor()
    sql_select = """
    SELECT  
        prodotti.nome, 
        prodotti.prezzo, 
        carrello.quantita, 
    (prodotti.prezzo * carrello.quantita) AS subtotale
    FROM articoli_carrello carrello
    JOIN prodotti prodotti ON prodotti.id = carrello.prodotto_id
    WHERE carrello.id = 1;
    """
    cursor.execute(sql_select, (utente_id,))
    items = cursor.fetchall()

    if not items:
        return "Il carrello è vuoto"

    totale = sum(item["subtotale"] for item in items)
    data_creazione = items[0]["data_creazione"]
    data_ultimo_agg = items[0]["data_ultimo_aggiornamento"]

   
    risultato = f"Carrello creato il {data_creazione}, aggiornato il {data_ultimo_agg}\n"
    risultato += "\n".join(
        f"{item['nome']} - {item['quantita']} x €{item['prezzo']:.2f} = €{item['subtotale']:.2f}"
        for item in items
    )
    risultato += f"\nTotale: €{totale:.2f}"
    connessione.commit()
    cursor.close()
    return risultato

  


def aggiorna_carrello(connessione, id, id_prodotto, nuova_quantità):
    cursor = connessione.cursor()
    if nuova_quantità == 0:
        sql_delete = "DELETE FROM articole_carrello WHERE id = %s AND id_prodotto = %s"
        cursor.execute(sql_delete, (id, id_prodotto))
    else:
        sql_update = "UPDATE articoli_carrello SET quantita = %s data_ultimo_aggiornamento = TIMESTAMP WHERE id = %s AND id_prodotto = %s"
        cursor.execute(sql_update, (nuova_quantità, id, id_prodotto))
    connessione.commit()
    cursor.close()

def elimina_carrello(connessione, id):
    cursor = connessione.cursor()
    sql_delete = "DELETE FROM carrello WHERE id = %s"
    cursor.execute(sql_delete, (id))
    connessione.commit()
    cursor.close()