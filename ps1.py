import customtkinter as ctk
import mysql.connector, os
from tkinter import messagebox, filedialog
from PIL import Image 

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- BASE DE DONNÉES ---

def initialiser_bd():
    try:
        conn = mysql.connector.connect(host="localhost", user="root", password="")
        cursor = conn.cursor()
        
        cursor.execute("CREATE DATABASE IF NOT EXISTS animalerie_db")
        cursor.execute("USE animalerie_db")

        # Tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INT AUTO_INCREMENT PRIMARY KEY, 
                username VARCHAR(50) UNIQUE, 
                password VARCHAR(50)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS animaux (
                id INT AUTO_INCREMENT PRIMARY KEY, 
                nom VARCHAR(50), 
                espece VARCHAR(50), 
                age INT,
                image_path VARCHAR(255)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rdv (
                id INT AUTO_INCREMENT PRIMARY KEY,
                animal_id INT,
                date_rdv VARCHAR(50),
                cause VARCHAR(255),
                FOREIGN KEY (animal_id) REFERENCES animaux(id)
            )
        """)

        # Données par défaut
        cursor.execute("SELECT COUNT(*) FROM utilisateurs")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO utilisateurs (username, password) VALUES ('admin', 'admin')")
        
        cursor.execute("SELECT COUNT(*) FROM animaux")
        if cursor.fetchone()[0] == 0: 
            anim_par_defaut = [
                ('Rex', 'Chien (Berger Allemand)', 5, ""),
                ('Mocha', 'Chat (Siamois)', 3, ""),
                ('Lulu', 'Poisson rouge', 1, ""),
                ('Coco', 'Perroquet', 2, "")
            ]
            cursor.executemany("INSERT INTO animaux (nom, espece, age, image_path) VALUES (%s,%s,%s,%s)", anim_par_defaut)
            
        conn.commit()
        conn.close()
    except mysql.connector.Error as e:
        print(f"Erreur d'initialisation : {e}")

def db_query(sql, params=(), fetch=False):
    try:
        db = mysql.connector.connect(host="localhost", user="root", password="", database="animalerie_db")
        cursor = db.cursor()
        cursor.execute(sql, params)
        res = cursor.fetchall() if fetch else db.commit()
        db.close()
        return res
    except mysql.connector.Error as e:
        messagebox.showerror("Erreur Base de données", f"Problème avec MySQL : {e}")
        return []

# --- LOGIQUE INTERFACE ---

def action_login():
    nom = entry_nom.get() 
    mdp = entry_mdp.get()
    try:
        db = mysql.connector.connect(host="localhost", user="root", password="", database="animalerie_db")
        cursor = db.cursor()
        cursor.execute("SELECT * FROM utilisateurs WHERE username = %s AND password = %s", (nom, mdp))
        
        if cursor.fetchone():
            frame_login.pack_forget() # On retire l'écran de login
            afficher_sidebar()
            global content_frame
            content_frame = ctk.CTkFrame(fenetre, fg_color="transparent")
            content_frame.pack(side="right", fill="both", expand=True)
            afficher_galerie()
        else:
            messagebox.showwarning("Erreur", "Identifiants incorrects")
        db.close()
    except Exception as e:
        # CORRECTION ICI : Utilisation d'une f-string pour n'envoyer que 2 arguments
        messagebox.showerror("Erreur de connexion", f"Vérifiez que XAMPP (MySQL) est lancé.\n\nType d'erreur : {e}")

def charger_image_cv(chemin, taille=(100, 100)):
    try:
        if chemin and os.path.exists(chemin):
            img_pil = Image.open(chemin)
        else:
            img_pil = Image.new('RGB', taille, (50, 50, 50))
        return ctk.CTkImage(img_pil, size=taille)
    except:
        return None

def vider_fenetre():
    for widget in content_frame.winfo_children():
        widget.destroy()

# --- PAGES ---

def afficher_sidebar():
    sidebar = ctk.CTkFrame(fenetre, width=200, corner_radius=0)
    sidebar.pack(side="left", fill="y")
    ctk.CTkLabel(sidebar, text="POLY VÉTO", font=("Arial", 20, "bold")).pack(pady=30)
    ctk.CTkButton(sidebar, text=" Galerie", command=afficher_galerie).pack(pady=10, padx=20, fill="x")
    ctk.CTkButton(sidebar, text=" Ajouter Animal", fg_color="green", command=ouvrir_ajout_animal).pack(pady=10, padx=20, fill="x")
    ctk.CTkButton(sidebar, text=" Rendez-vous", fg_color="#1f538d", command=afficher_page_rdv).pack(pady=10, padx=20, fill="x")
    ctk.CTkButton(sidebar, text=" Quitter", fg_color="#444", command=fenetre.quit).pack(side="bottom", pady=20, padx=20, fill="x")

def afficher_galerie():
    vider_fenetre()
    ctk.CTkLabel(content_frame, text="NOS PATIENTS", font=("Arial", 24, "bold")).pack(pady=20)
    
    scroll = ctk.CTkScrollableFrame(content_frame, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=20, pady=10)
    
    animaux = db_query("SELECT * FROM animaux", fetch=True)
    for anim in animaux:
        card = ctk.CTkFrame(scroll)
        card.pack(fill="x", pady=5, padx=5)

        img_label = ctk.CTkLabel(card, image=charger_image_cv(anim[4], (60, 60)), text="")
        img_label.pack(side="left", padx=10, pady=5)
        
        infos = f"{anim[1]} ({anim[2]}) - {anim[3]} ans"
        ctk.CTkLabel(card, text=infos, font=("Arial", 14)).pack(side="left", padx=10)
        
        ctk.CTkButton(card, text="Modifier", width=80, command=lambda a=anim: ouvrir_ajout_animal(a)).pack(side="right", padx=10)

def ouvrir_ajout_animal(anim=None):
    vider_fenetre()
    global chemin_photo_temp
    chemin_photo_temp = anim[4] if anim else ""
    
    ctk.CTkLabel(content_frame, text="FICHE ANIMAL", font=("Arial", 24, "bold")).pack(pady=20)
    form = ctk.CTkFrame(content_frame)
    form.pack(pady=10, padx=50, fill="both", expand=True)

    lbl_apercu = ctk.CTkLabel(form, text="", image=charger_image_cv(chemin_photo_temp, (150, 150)))
    lbl_apercu.pack(pady=10)

    def choisir_image():
        global chemin_photo_temp
        fichier = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg")])
        if fichier:
            chemin_photo_temp = fichier
            lbl_apercu.configure(image=charger_image_cv(chemin_photo_temp, (150, 150)))

    ctk.CTkButton(form, text=" Choisir une photo", command=choisir_image, fg_color="#5D6D7E").pack(pady=5)

    e_nom = ctk.CTkEntry(form, placeholder_text="Nom", width=300)
    e_nom.insert(0, anim[1] if anim else ""); e_nom.pack(pady=10)
    
    e_esp = ctk.CTkEntry(form, placeholder_text="Espèce", width=300)
    e_esp.insert(0, anim[2] if anim else ""); e_esp.pack(pady=10)
    
    e_age = ctk.CTkEntry(form, placeholder_text="Âge", width=300)
    e_age.insert(0, str(anim[3]) if anim else ""); e_age.pack(pady=10)

    def valider():
        if not e_nom.get() or not e_esp.get() or not e_age.get():
            messagebox.showwarning("Erreur", "Champs obligatoires manquants !")
            return
        
        if anim:
            db_query("UPDATE animaux SET nom=%s, espece=%s, age=%s, image_path=%s WHERE id=%s", 
                     (e_nom.get(), e_esp.get(), e_age.get(), chemin_photo_temp, anim[0]))
        else: 
            db_query("INSERT INTO animaux (nom, espece, age, image_path) VALUES (%s, %s, %s, %s)", 
                     (e_nom.get(), e_esp.get(), e_age.get(), chemin_photo_temp))
        
        afficher_galerie()
    ctk.CTkButton(form, text="Sauvegarder", fg_color="green", command=valider, height=40).pack(pady=20)

def afficher_page_rdv():
    vider_fenetre()
    ctk.CTkLabel(content_frame, text="CALENDRIER DES RENDEZ-VOUS", font=("Arial", 24, "bold")).pack(pady=20)

    cadre_ajout = ctk.CTkFrame(content_frame)
    cadre_ajout.pack(fill="x", padx=20, pady=10)

    animaux = db_query("SELECT id, nom FROM animaux", fetch=True)
    liste_noms = [f"{a[1]} (ID:{a[0]})" for a in animaux]

    if not liste_noms: 
        liste_noms = ["Aucun animal enregistré"]
    
    select_animal = ctk.CTkComboBox(cadre_ajout, values=liste_noms, width=200)
    select_animal.grid(row=0, column=0, padx=10, pady=15)
    
    e_date = ctk.CTkEntry(cadre_ajout, placeholder_text="Date (ex: 15/05)", width=120)
    e_date.grid(row=0, column=1, padx=10)
    
    e_cause = ctk.CTkEntry(cadre_ajout, placeholder_text="Motif (Vaccin...)", width=200)
    e_cause.grid(row=0, column=2, padx=10)

    def fixer_rdv():
        if select_animal.get() != "Aucun animal enregistré" and e_date.get() != "":
            try:
                id_animal = select_animal.get().split("ID:")[1].replace(")", "")
                db_query("INSERT INTO rdv (animal_id, date_rdv, cause) VALUES (%s, %s, %s)", 
                         (id_animal, e_date.get(), e_cause.get()))
                messagebox.showinfo("Succès", "Rendez-vous ajouté !")
                afficher_page_rdv()
            except:
                messagebox.showerror("Erreur", "Format d'ID invalide")
        else:
            messagebox.showwarning("Erreur", "Veuillez choisir un animal et une date.")

    ctk.CTkButton(cadre_ajout, text="Fixer RDV", command=fixer_rdv, fg_color="green").grid(row=0, column=3, padx=10)

    scroll_rdv = ctk.CTkScrollableFrame(content_frame, fg_color="transparent")
    scroll_rdv.pack(fill="both", expand=True, padx=20, pady=10)

    tous_rdv = db_query("""
        SELECT r.id, a.nom, r.date_rdv, r.cause 
        FROM rdv r 
        JOIN animaux a ON r.animal_id = a.id
        ORDER BY r.id DESC
    """, fetch=True)

    if not tous_rdv:
        ctk.CTkLabel(scroll_rdv, text="Aucun rendez-vous pour le moment.", font=("Arial", 13, "italic")).pack(pady=20)

    for r in tous_rdv:
        ligne = ctk.CTkFrame(scroll_rdv)
        ligne.pack(fill="x", pady=5, padx=5)
        
        infos_rdv = f" {r[2]}  |   Patient: {r[1]}  |   Motif: {r[3]}"
        ctk.CTkLabel(ligne, text=infos_rdv, font=("Arial", 13)).pack(side="left", padx=15, pady=10)

        ctk.CTkButton(ligne, text="Supprimer", width=80, fg_color="#922b21", 
                      command=lambda id_r=r[0]: [db_query("DELETE FROM rdv WHERE id=%s", (id_r,)), afficher_page_rdv()]).pack(side="right", padx=10)

# --- LANCEMENT ---

initialiser_bd()

fenetre = ctk.CTk()
fenetre.geometry("1100x750")
fenetre.title("VetOffice")

frame_login = ctk.CTkFrame(fenetre, corner_radius=0) 
frame_login.pack(fill="both", expand=True)

login_container = ctk.CTkFrame(frame_login, fg_color="transparent")
login_container.place(relx=0.5, rely=0.5, anchor="center")

ctk.CTkLabel(login_container, text="CONNEXION", font=("Arial", 32, "bold")).pack(pady=40)

entry_nom = ctk.CTkEntry(login_container, placeholder_text="Utilisateur", width=300, height=45)
entry_nom.pack(pady=10)
entry_mdp = ctk.CTkEntry(login_container, placeholder_text="Mot de passe", show="*", width=300, height=45)
entry_mdp.pack(pady=10)
ctk.CTkButton(login_container, text="Entrer", command=action_login, width=200, height=40).pack(pady=40)

fenetre.mainloop()