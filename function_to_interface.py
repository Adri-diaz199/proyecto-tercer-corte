import hashlib
import os
from kivy.core.audio import SoundLoader

registered_users = {}
user_folders = {}
current_sound = None


def sign_up_request(mail, password, password_verification):
    if not mail_verification(mail):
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

    if not found_it:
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


def mail_verification(mail):
    at_counter = 0
    point_counter = 0
    count_aux = 0
    for i in mail:
        if(mail[count_aux] == "@"):
            at_counter = at_counter + 1
        if(mail[count_aux] == "."):
            point_counter = point_counter + 1

        count_aux = count_aux + 1

    if(at_counter == 1):
        split_mail = mail.split("@")
        if(4 <= len(split_mail[0]) < 15):
            if(point_counter != 0):
                split_mail_after_at = split_mail[1].split(".")
                if(2 < len(split_mail_after_at[0]) < 20) and (2 <= len(split_mail_after_at[point_counter]) < 5):
                    return True

    return False


def create_folder(mail, folder_name):
    if folder_name == "":
        return None, "Ingrese un nombre para la carpeta."

    folder = []
    folder.append(0)
    folder[0] = folder_name

    folders_list = user_folders[mail]
    folders_list.append(0)
    folders_list[len(folders_list) - 1] = folder

    return folder, "Carpeta creada con exito."


def find_folder(mail, option_folder):
    folders_list = user_folders[mail]
    for i in range(len(folders_list)):
        if(option_folder == folders_list[i][0]):
            return folders_list[i]
    return None

def get_folders(mail):
    return user_folders[mail]

def add_song(folder, local_url_music):
    if os.path.exists(local_url_music):
        folder.append(local_url_music)
        return True, "Cancion agregada a la carpeta con exito"
    else:
        return False, "Error: El archivo no existe en esa ruta."


def play_song(folder, selection):
    global current_sound

    if(len(folder) > 1):
        if 0 < selection < len(folder):
            if current_sound is not None:
                current_sound.stop()

            current_sound = SoundLoader.load(folder[selection])
            if current_sound is not None:
                current_sound.play()
                return True, f"Reproduciendo: {folder[selection]}"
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