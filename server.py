import socket

HOST        = '127.0.0.1'
PORT        = 5555
BUFFER_SIZE = 1024

clienti_conectati = {}
mesaje = {}              # Stocarea mesajelor: {id: {"text": "...", "autor": adresa}}
mesaj_id_counter = 1    # Contor pentru generarea ID-urilor unice

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))

print("=" * 50)
print(f"  SERVER UDP pornit pe {HOST}:{PORT}")
print("  Asteptam mesaje de la clienti...")
print("=" * 50)

while True:
    try:
        date_brute, adresa_client = server_socket.recvfrom(BUFFER_SIZE)
        mesaj_primit = date_brute.decode('utf-8').strip()

        parti = mesaj_primit.split(' ', 1)
        comanda = parti[0].upper()
        argumente = parti[1] if len(parti) > 1 else ''

        print(f"\n[PRIMIT] De la {adresa_client}: '{mesaj_primit}'")

        if comanda == 'CONNECT':
            if adresa_client in clienti_conectati:
                raspuns = "EROARE: Esti deja conectat la server."
            else:
                clienti_conectati[adresa_client] = True
                nr_clienti = len(clienti_conectati)
                raspuns = f"OK: Conectat cu succes. Clienti activi: {nr_clienti}"
                print(f"[SERVER] Client nou conectat: {adresa_client}")

        elif comanda == 'DISCONNECT':
            if adresa_client in clienti_conectati:
                del clienti_conectati[adresa_client]
                raspuns = "OK: Deconectat cu succes. La revedere!"
                print(f"[SERVER] Client deconectat: {adresa_client}")
            else:
                raspuns = "EROARE: Nu esti conectat la server."

        elif comanda == 'PUBLISH':
            if adresa_client not in clienti_conectati:
                raspuns = "EROARE: Nu esti conectat la server."
            elif not argumente or not argumente.strip():
                raspuns = "EROARE: Mesajul nu poate fi gol. Foloseste: PUBLISH <mesaj>"
            else:
                mesaje[mesaj_id_counter] = {
                    "text": argumente.strip(),
                    "autor": adresa_client
                }
                raspuns = f"OK: Mesaj publicat cu ID={mesaj_id_counter}"
                print(f"[SERVER] Mesaj #{mesaj_id_counter} publicat de {adresa_client}")
                mesaj_id_counter += 1

        elif comanda == 'DELETE':
            if adresa_client not in clienti_conectati:
                raspuns = "EROARE: Nu esti conectat la server."
            elif not argumente or not argumente.strip():
                raspuns = "EROARE: Specificati ID-ul mesajului de sters. Foloseste: DELETE <id>"
            else:
                try:
                    msg_id = int(argumente.strip())
                    if msg_id not in mesaje:
                        raspuns = f"EROARE: Mesajul cu ID={msg_id} nu exista."
                    elif mesaje[msg_id]["autor"] != adresa_client:
                        raspuns = "EROARE: Nu poti sterge mesaje ale altor clienti. Doar autorul poate sterge."
                    else:
                        del mesaje[msg_id]
                        raspuns = f"OK: Mesaj #{msg_id} sters cu succes."
                        print(f"[SERVER] Mesaj #{msg_id} sters de {adresa_client}")
                except ValueError:
                    raspuns = f"EROARE: Argumentul '{argumente}' nu este un numar intreg valid."

        elif comanda == 'LIST':
            if adresa_client not in clienti_conectati:
                raspuns = "EROARE: Nu esti conectat la server."
            elif not mesaje:
                raspuns = "Niciun mesaj disponibil pe server."
            else:
                lista_mesaje = []
                for msg_id, msg_data in sorted(mesaje.items()):
                    lista_mesaje.append(f"  [{msg_id}] {msg_data['text']}")
                raspuns = "MESAJE PE SERVER:\n" + "\n".join(lista_mesaje)

        else:
            raspuns = f"EROARE: Comanda '{comanda}' este necunoscuta. Comenzi valide: CONNECT, DISCONNECT, PUBLISH, DELETE, LIST"

        server_socket.sendto(raspuns.encode('utf-8'), adresa_client)
        print(f"[TRIMIS]  Catre {adresa_client}: '{raspuns}'")

    except KeyboardInterrupt:
        print("\n[SERVER] Oprire server...")
        break
    except Exception as e:
        print(f"[EROARE] {e}")

server_socket.close()
print("[SERVER] Socket inchis.")
