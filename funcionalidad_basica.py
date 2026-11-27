import hashlib
import os
from kivy.core.audio import SoundLoader
import re

registered_users = {}
user_folders = {}
current_sound = None
pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"


def sign_up_request(mail, password, password_verification):
    if (re.match(pattern, mail) is None):
        return None, "Correo invalido, no cumple con los estandares basicos de un correo electronico"

    already_registered = False
    for registered_mail in registered_users:
        if registered_mail == mail:
            already_registered = True

    if already_registered:
        return None, "Este correo ya está registrado."

    if password == "":
        return None, "Error. Debe ingresar una contraseña."

    if password != password_verification:
        return None, "Error. La contraseña debe ser igual en los dos campos."

    salt = os.urandom(16)
    hashed_password = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000
    )

    registered_users[mail] = {
        'salt': salt,
        'hash': hashed_password
    }
    user_folders[mail] = []

    return mail, "Correo guardado exitosamente"
    

def sign_in_request(mail, password):
    if len(registered_users) == 0:
        return None, "No hay cuentas registradas. Por favor regístrese primero."

    found_it = False
    for registered_mail in registered_users:
        if registered_mail == mail:
            found_it = True

    if found_it == False:
        return None, "Error: El correo ingresado no está registrado."

    user_data = registered_users[mail]

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        user_data["salt"],
        100000
    )

    if new_hash == user_data["hash"]:
        return mail, "Inicio de sesión válido."

    return None, "Error: Contraseña incorrecta."

def create_folder(mail, folder_name):
    if folder_name == "":
        return None, "Ingrese un nombre para la carpeta."

    folder = {}
    folder[folder_name] = []

    user_folders[mail].append(folder)

    return folder, "Carpeta creada con exito."


def find_folder(mail, option_folder):
    folders_list = user_folders[mail]
    for i in range(len(folders_list)):
        folder_dict = folders_list[i]
        for folder_name in folder_dict:
            if option_folder == folder_name:
                return folder_dict
    return None

def get_folders(mail):
    return user_folders[mail]

def add_song(folder, local_url_music):
    if os.path.exists(local_url_music):
        for folder_name in folder:
            songs_list = folder[folder_name]
            songs_list.append(local_url_music)
        return True, "Cancion agregada a la carpeta con exito"
    else:
        return False, "Error: El archivo no existe en esa ruta."

def play_song(folder, selection):
    global current_sound

    songs_list = []
    for folder_name in folder:
        songs_list = folder[folder_name]

    if len(songs_list) > 0:
        if 0 <= selection < len(songs_list):
            if current_sound is not None:
                current_sound.stop()

            current_sound = SoundLoader.load(songs_list[selection])
            if current_sound is not None:
                current_sound.play()
                return True, f"Reproduciendo: {songs_list[selection]}"
            else:
                return False, "Error: No se pudo cargar el archivo de audio."
        else:
            return False, "Operación cancelada."
    else:
        return False, "Esta carpeta esta vacia"

def stop_song():
    global current_sound
    if current_sound is not None:
        current_sound.stop()
        return "Reproducción detenida."
    return "No hay ninguna canción reproduciéndose."