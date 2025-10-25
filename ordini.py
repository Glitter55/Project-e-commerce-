from connessione import connessione
from datetime import datetime
from typing import Optional
connessione = connessione.cursor()
RATE = 0.22

def crea_ordine(connessione, id_utente: int, costo_spedizione: float, data_spedizione: str, coupon: Optional[str] = None):
    cursor = connessione.cursor(dictionary = True) 
    nuovo_ordine_id = None
    sql_select = """
        SELECT 
            articoli_carrello.prodotto_id, 
            articolicarrello.quantita, 
            prodotti.prezzo,
            prodotti.stock
        FROM ArticoloCarrello ac
        JOIN Prodotto prodotti ON articolicarrello.prodotto_id = prodotti.id
         WHERE artcilocarrello.user_id = %s
        """
    cursor.execute(sql_select, (id_utente))
    articoli_carrello = cursor.fetchall()
    if not articoli_carrello:
        return None
    
    subtotale = sum(item['quantita'] * item['prezzo'] for item in articoli_carrello)
    sconto_valore = 0.00 
        
    if coupon == "SCONTO10": 
             sconto_valore = subtotale * 0.10
        
    totale_netto = subtotale - sconto_valore
    tasse_valore = totale_netto * RATE
    totale_finale = round(totale_netto + tasse_valore + costo_spedizione, 2)
    sql_ordine = """
            INSERT INTO ordini (
                id_utente, stato, totale, costo_spedizione, 
                data_spedizione, sconto, tasse, coupon
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
    cursor.execute(sql_ordine, (id_utente, 'In Lavorazione', totale_finale, costo_spedizione, 
            data_spedizione, sconto_valore, tasse_valore, coupon
        ))
    nuovo_ordine_id = cursor.lastrowid
    for item in articoli_carrello:
            
            if item['quantita'] > item['stock']:
                raise ValueError(f"Stock insufficiente per il prodotto ID {item['prodotto_id']}")
                 
            sql_dettaglio = """
                INSERT INTO DettagliOrdine (
                    ordine_id, prodotto_id, quantita, prezzo_unitario
                ) VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql_dettaglio, (
                nuovo_ordine_id, 
                item['prodotto_id'], 
                item['quantita'], 
                item['prezzo']
            ))
    sql_update_stock = "UPDATE Prodotto SET stock = stock - %s WHERE id = %s"
    cursor.execute(sql_update_stock, (item['quantita'], item['prodotto_id']))
    sql_clear_cart = "DELETE FROM ArticoloCarrello WHERE user_id = %s"
    cursor.execute(sql_clear_cart, (id_utente,))

       
    connessione.commit()
    return nuovo_ordine_id

def visualizza_ordini_utente(connessione, id_utente):
     cursor = connessione.cursor(dictionary = True) 
     sql_select = "SELECT * FROM ordini WHERE id_utente = %s"     
     cursor.execute(sql_select, (id_utente,))
     ordini = cursor.fetchall()
     cursor.close()
     return ordini

def aggiorna_ordine(connessione, id_ordine, tracking_number, sconto, coupon):
    cursor = connessione.cursor(dictionary=True)

    sql_check = "SELECT * FROM ordini WHERE id = %s"
    cursor.execute(sql_check, (id_ordine,))
    ordine = cursor.fetchone()

    if not ordine:
        print("Ordine non trovato", "error")
        return False

    
    sql_update = """
        UPDATE ordini
        SET tracking_number = %s,
            sconto = %s,
            coupon = %s,
            stato = 'Spedito'
        WHERE id = %s
    """
    cursor.execute(sql_update, (tracking_number, sconto, coupon, id_ordine))
    connessione.commit()
    cursor.close()
    return True

def elimina_ordine(connessione, id_ordine):
    cursor = connessione.cursor(dictionary=True)

    
    sql_check = "SELECT * FROM ordini WHERE id = %s"
    cursor.execute(sql_check, (id_ordine,))
    ordine = cursor.fetchone()

    if not ordine:
        print("Ordine non trovato", "error")
        cursor.close()
        return False

   
    sql_delete_dettagli = "DELETE FROM DettagliOrdine WHERE ordine_id = %s"
    cursor.execute(sql_delete_dettagli, (id_ordine,))

    
    sql_delete_ordine = "DELETE FROM ordini WHERE id = %s"
    cursor.execute(sql_delete_ordine, (id_ordine,))

    connessione.commit()
    cursor.close()
    print(f"Ordine #{id_ordine} eliminato con successo.")
    return True


      
      