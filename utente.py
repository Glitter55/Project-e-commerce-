from flask import Flask, render_template, request, url_for, session, redirect
from connessione import connessione
from prodotti import aggiungi_prodotto, visualizzi_prodotti,  aggiorna_prodotto, elimina_prodotto
from ordini import crea_ordine, visualizza_ordini_utente, aggiorna_ordine, elimina_ordine
from carrello import crea_carrello, visualizza_carrello, aggiorna_carrello, elimina_carrello
app = Flask(__name__)
app.secret_key = "non puoi entrare"

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/registrazione", methods = ["POST", "GET"])
def registrati():
    if request.method == "POST":
        cursor = connessione.cursor()
        if connessione is None:
            print("Errore di connessione al database.", 'error')
            return render_template("registrazione.html") 
        nome = request.form['nome']
        cognome = request.form['cognome']
        email = request.form['email']
        nickname = request.form['nickname']
        eta = request.form['eta']
        genere = request.form['genere']
        data_di_nascita = request.form['data_di_nascita']
        numero_di_cellulare = request.form['numero_di_cellulare']
        password = request.form['password']
        if not all([nome, cognome, email, nickname, eta, genere, data_di_nascita, password, numero_di_cellulare]):
            print("Errore: devi compila tutti i campi indicati")
            return render_template("registrazione.html")
        sql_select = "SELECT * FROM utenti WHERE nickname OR email = %s %s"
        cursor.execute(sql_select, (nickname, email))
        nickname_registrato = cursor.fetchone()
        email_registrata = cursor.fetchone()
        if nickname_registrato and email_registrata:
            cursor.close()
            return render_template("registrazione.html", errore = "Utente già registrato o credenziali già registrate, vai alla login")
        sql_insert = """INSERT INTO utenti (nome, cognome, email, nickname, eta, genere, data_di_nascita, passw, numero_di_cellulare)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
        cursor.execute(sql_insert, (nome, cognome, email, nickname, eta, genere, data_di_nascita, password, numero_di_cellulare,))
        connessione.commit()
        cursor.close()
        session['nome_registrato'] = nome
        session['cognome_registrato'] = cognome
        session['email_registrata'] = email
        session['nickname_registrato'] = nickname
        session['eta'] = eta
        session['genere'] = genere
        session['data_di_nascita'] = data_di_nascita
        session['numero_di_cellulare'] = numero_di_cellulare
    
    return render_template("registrazione.html")

@app.route("/login", methods = ["POST", "GET"])
def login():
    if request.method == "POST":
        cursor = connessione.cursor()
        nickname = request.form['nickname']
        password = request.form['password']
        sql_select = "SELECT * FROM utenti WHERE nickname = %s AND passw = %s"
        cursor.execute(sql_select, (nickname, password))
        user = cursor.fetchone()
        print(user)
        if not user:
            return render_template("login.html", "Credenziali errate, Riprova")
        elif nickname != user[4] or nickname.isdigit():
            return render_template("login.html", "Nickname errato, Riprova")
        elif password != user[8]:
            return render_template("login.html", "password errata, Riprova")
        else:
            return redirect(url_for("home"))
    session['loggato'] = True
    return render_template("home.html")

@app.before_request
def require_login():
    allowed_routes = ['login', 'registrati', 'home']
    if 'loggato' not in session and request.endpoint not in allowed_routes:
        return redirect(url_for('login'))

        
@app.route("/logout")
def logout():
    session.pop('loggato', None)
    session.pop('password', None)
    return redirect(url_for('login'))



@app.route("/aggiungi_prodotto", methods = ["POST", "GET"])
def aggiungi_prodotto_route():
    if request.method == "POST":
        cursor = connessione.cursor()
        if connessione is None:
            print("Errore di connessione al database.", 'error')
            return render_template("registrazione.html") 
        nome = request.form['nome']
        descrizione = request.form['descrizione']
        prezzo = request.form['prezzo']
        stock = request.form['stock']
        categoria = request.form['categoria']
        disponibilita = bool(request.form.get("disponibilita", True))
        aggiungi_prodotto(nome, descrizione, prezzo, stock, categoria, disponibilita)
        connessione.commit()
        cursor.close()

        session['nome'] = nome
        session['descrizione'] = descrizione
        session['prezzo'] = prezzo
        session['stock'] = stock
        session['categoria'] = categoria
        session['disponibilita'] = disponibilita


        return redirect(url_for("visualizza_prodotto_route"))  
    return render_template("aggiungi_prodotto.html")


@app.route("/visualizza_prodotti")
def visualizza_prodotto_route():
    lista_prodotti = visualizzi_prodotti(connessione)
    return render_template("prodotti.html", prodotti=lista_prodotti)

@app.route("/aggiorna_prodotto/<int:id_prodotto>", methods=["GET", "POST"])
def aggiorna_prodotto_route(id_prodotto):
    if request.method == "POST":
        nome = request.form['nome']
        descrizione = request.form['descrizione']
        prezzo = request.form['prezzo']
        stock = request.form['stock']
        categoria = request.form['categoria']
        disponibilita = bool(request.form.get("disponibilita", True))

        aggiorna_prodotto(id_prodotto, nome, descrizione, prezzo, stock, categoria, disponibilita)
        return redirect(url_for("visualizza_prodotto_route")) 

    
    cursor = connessione.cursor(dictionary=True)
    cursor.execute("SELECT * FROM prodotti WHERE id=%s", (id_prodotto,))
    prodotto = cursor.fetchone()
    cursor.close()

    return render_template("aggiorna_prodotto.html", prodotto=prodotto)

@app.route("/elimina_prodotto/<int:id_prodotto>", methods = ["POST", "GET"])
def elimina_prodotto_route(id_prodotto):
    elimina_prodotto(id_prodotto)
    return redirect(url_for("visualizza_prodotto_route"))

@app.route("/crea_ordine", methods = ["POST", "GET"])
def crea_ordine_route():
    if request.method == "POST":
        cursor = connessione.cursor()
        if connessione is None:
            print("Errore di connessione al database.", 'error')
            return render_template("registrazione.html") 
        id_utente = request.form['id_utente'] 
        costo_spedizione = request.form['costo_spedizione']
        data_spedizione = request.form['data_spedizione']
        coupon = request.form['coupon']
        crea_ordine(id_utente, costo_spedizione, data_spedizione, coupon)
        connessione.commit()
        cursor.close()
        session['id_utente'] = id_utente
        session['costo_spedizione'] = costo_spedizione
        session['data_spedizione'] = data_spedizione
        session['coupon'] = coupon
        
@app.route("/visualizza_ordini_utente")
def visualizza_ordine_utente_route():
    lista_ordini = visualizza_ordini_utente(connessione)
    return render_template("ordini.html", ordini=lista_ordini)

@app.route("/aggiorna_ordine", methods = ["GET", "POST"])
def aggiorna_ordine_route(id_ordine):
    if request.method == "POST":
        id_ordine = request.form['id_ordine']
        tracking_number = request.form['tracking_number']
        sconto = request.form['sconto']
        coupon = request.form['coupon']
        aggiorna_ordine(id_ordine, tracking_number, sconto, coupon)
        return redirect(url_for("ordini"))
    
@app.route("/ordine/elimina/<int:id_ordine>", methods=["POST"])
def elimina_ordine_route(id_ordine):
    elimina_ordine(connessione, id_ordine)
    return redirect(url_for("visualizza_ordine_utente_route"))

    
@app.route("/carrello/crea/<int:utente_id>", methods=["POST"])
def crea_carrello_route():
    utente_id = session.get('id_utente')
    items = request.form.getlist("items") 
    data_creazione = request.form.get("data_creazione")
    data_ultimo_aggiornamento = request.form.get("data_ultimo_aggiornamento")
    crea_carrello(utente_id, data_creazione, data_ultimo_aggiornamento, items)
    return redirect(url_for("carrello_route", utente_id=utente_id))


@app.route("/carrello/<int:utente_id>")
def visualizza_carrello_route(utente_id):
    carrello = visualizza_carrello(connessione, utente_id)
    return render_template("carrello.html", carrello=carrello)

@app.route("/carrello/aggiorna/<int:id>/<int:id_prodotto>", methods=["POST"])
def aggiorna_carrello_route(id, id_prodotto):
    nuova_quantita = int(request.form.get("quantita", 1))
    aggiorna_carrello(connessione, id, id_prodotto, nuova_quantita)
    return redirect(url_for("carrello_route", utente_id=id))

@app.route("/carrello/elimina/<int:id>", methods=["POST"])
def elimina_carrello_route(id):
    elimina_carrello(connessione, id)
    return redirect(url_for("home"))



if __name__ == '__main__':
    app.run(debug=True)



