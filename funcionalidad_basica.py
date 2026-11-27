import hashlib
import os
from kivy.core.audio import SoundLoader
import re

registered_users = {}
user_folders = {}
current_sound = None
pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"


def sign_up_request(mail, password, password_verification):
    if (re.match(pattern, mail)) == False:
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
    

def sign_in_request():
    if len(registered_users) == 0:
        print("No hay cuentas registradas. Por favor regístrese primero.")
        return None

    mail = input("Ingrese su correo: ")
    found_it = False

    for registered_mail in registered_users:
        if registered_mail == mail:
            found_it = True

    if not found_it:
        print("Error: El correo ingresado no está registrado.")
        return None

    password = input("Ingrese su contraseña: ")
    user_data = registered_users[mail]

    new_hash = hashlib.pbkdf2_hmac(
        "sha256", 
        password.encode("utf-8"), 
        user_data["salt"], 100000)

    if new_hash == user_data["hash"]:
        print("Inicio de sesión válido.")
        return mail

    print("Error: Contraseña incorrecta.")
    return None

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
                
def create_folder():
    folder = []
    folder_name = input("Ingrese el nombre de la carpeta creada: ")
    folder.append(0)
    folder[0] = folder_name
    return folder

def folder_menu(folder):
    navegation_option = 0

    while (navegation_option != 9):
        print("Agregue una cancion con la opcion 1")
        print("Reproduzca canciones con la opcion 2")
        print("Detener la musica con la opcion 3")
        print("Salir al menu principal con el 9")

        navegation_option = input("Ingrese una opcoin de navegacion: ")
        navegation_option = number_validation(navegation_option)

        if(navegation_option == 1):
            local_url_music = input("Ingrese la ruta de la musica en el computador que deseas agregar: ")

            if os.path.exists(local_url_music):
                folder.append(local_url_music)
                print("Cancion agregada a la carpeta con exito")
            else:
                print("Error: El archivo no existe en esa ruta.")

        if(navegation_option == 2):
            if(len(folder) > 1):
                print(f"---- {folder[0]} ----")

                for i in range(1, len(folder)):
                    print(f"{i}. {folder[i]}")

                selection = input("Ingrese el número de la canción a reproducir (o 0 para cancelar): ")
                selection = number_validation(selection)

                if 0 < selection < len(folder):
                    pygame.mixer.music.load(folder[selection])
                    pygame.mixer.music.play()
                    print(f"Reproduciendo: {folder[selection]}")
                else:
                    print("Operación cancelada.")

            else:
                print("Esta carpeta esta vacia")

        if(navegation_option == 3):
            pygame.mixer.music.stop()
            print("Reproducción detenida.")


def number_validation(number):
    while(number.isdigit() == False):
        number = input("Ingrese por favor un valor numerico: ")
    number = int(number)
    return number

def index(mail):
    folders_list = []
    option_index = 0
    while(option_index != 9):
        print()
        print(f"Perfil de usuario: {mail}")
        print("1 para crear carpeta")
        print("2 para abrir una carpeta (escribir el nombre de la carpeta exacta)")

        print("9 para salir de la sesion")
        print()
        option_index = int(input("Ingrese una opcion de navegacion: "))

        if(option_index == 1):
            folders_list.append(0)
            folder = create_folder()

            folders_list[len(folders_list) - 1] = folder

        if(option_index == 2):
            print()
            option_folder = input("Ingrese el nombre exacto de la carpeta que quiere abrir: ")
            for i in range(len(folders_list)):
                if(option_folder == folders_list[i][0]):
                    folder_menu(folder)
                else:
                    print("carpeta no encontrada")

        if(option_index == 9):
            boot_menu()

        for i in range(len(folders_list)):
            print("====================")
            print(folders_list[i][0])

def boot_menu():
    print()
    print("1 para registrarse")
    print("2 para iniciar sesion")
    print("3 para terminar el programa")
    print()
    option_boot_menu = int(input("Ingrese una opcion de navegacion: "))

    if option_boot_menu == 1:
            mail = sign_up_request()
            if mail is not None:
                index(mail)

    elif option_boot_menu == 2:
        mail = sign_in_request()
        while(mail is None):
            mail = sign_in_request()
        if mail is not None:
                index(mail)            

boot_menu()