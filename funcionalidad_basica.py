import hashlib
import os
import random
import re
import time
from kivy.core.audio import SoundLoader
from kivy.clock import Clock

registered_users = {}
user_folders = {}
current_sound = None
current_volume = 1.0
stop_timer_event = None
playlist_queue = []
playing_folder = None
current_queue_pos = 0
shuffle_enabled = False
pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
play_started_at = 0.0


def sign_up_request(mail, password, password_verification):
    if re.match(pattern, mail) is None:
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

    keys = list(registered_users)
    found_it = False
    user_data = None

    for i in range(len(keys)):
        current_mail = keys[i]
        if len(current_mail) == len(mail):
            same = True
            for j in range(len(mail)):
                if current_mail[j] != mail[j]:
                    same = False
            if same:
                found_it = True
                user_data = registered_users[current_mail]

    if found_it == False:
        return None, "Error: El correo ingresado no está registrado."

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

def rename_folder(mail, folder, new_name):
    if new_name == "":
        return False, "Error: Ingrese un nombre válido para la carpeta."

    old_name = ""
    for aux in folder:
        old_name = aux

    folders_list = user_folders[mail]
    already_exists = False
    for i in range(len(folders_list)):
        for existing_name in folders_list[i]:
            if existing_name == new_name:
                already_exists = True

    if already_exists:
        return False, "Error: Ya existe una carpeta con ese nombre."

    songs_list = folder[old_name]
    del folder[old_name]
    folder[new_name] = songs_list
    return True, "Carpeta renombrada con éxito."

def get_folders(mail):
    return user_folders[mail]


def duration_to_seconds(duration_str):
    partes = duration_str.split(":")
    if len(partes) == 3:
        return int(partes[0]) * 3600 + int(partes[1]) * 60 + int(partes[2])
    elif len(partes) == 2:
        return int(partes[0]) * 60 + int(partes[1])
    return 0


def add_song(folder, local_url_music):
    if os.path.exists(local_url_music):
        temp_sound = SoundLoader.load(local_url_music)
        if temp_sound is None:
            return False, "Error: No se pudo cargar el archivo de audio."

        total_seconds = int(temp_sound.length)
        temp_sound.unload()

        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        duracion = f"{hours}:{minutes:02d}:{seconds:02d}"

        song_data = {
            "name": os.path.basename(local_url_music),
            "path": local_url_music,
            "duration": duracion
        }

        for folder_name in folder:
            songs_list = folder[folder_name]
            songs_list.append(song_data)

        return True, "Cancion agregada a la carpeta con exito"
    else:
        return False, "Error: El archivo no existe en esa ruta."

def edit_song(folder, selection, new_name="", new_duration=""):
    songs_list = []
    for folder_name in folder:
        songs_list = folder[folder_name]

    if 0 <= selection < len(songs_list):
        song = songs_list[selection]
        did_changes = False

        if new_name != "" and new_name != song["name"]:
            song["name"] = new_name
            did_changes = True

        if new_duration != "":
            parts = new_duration.split(":")
            valid_format = True

            if len(parts) != 2 and len(parts) != 3:
                valid_format = False
            else:
                for i in range(len(parts)):
                    part = parts[i]
                    if part == "":
                        valid_format = False
                    else:
                        for j in range(len(part)):
                            value = part[j]
                            if value < "0" or value > "9":
                                valid_format = False

            if valid_format == False:
                return False, "Error: Formato inválido. Usa H:MM:SS o MM:SS."

            seconds = duration_to_seconds(new_duration)
            if seconds <= 0:
                return False, "Error: La duración debe ser mayor a 0 segundos."

            if new_duration != song["duration"]:
                song["duration"] = new_duration
                did_changes = True

        if did_changes and playing_folder is folder and len(playlist_queue) > 0 and playlist_queue[current_queue_pos] == selection:
            stop_song()

        return True, "Canción actualizada con éxito."
    return False, "Error: Canción no encontrada."

def delete_folder(mail, folder):
    if playing_folder is folder:
        stop_song()

    folders_list = user_folders[mail]
    index_to_remove = -1
    for i in range(len(folders_list)):
        if folders_list[i] is folder:
            index_to_remove = i

    if index_to_remove != -1:
        folders_list.pop(index_to_remove)
        return True, "Carpeta eliminada con éxito."
    return False, "Error: No se encontró la carpeta."


def delete_song(folder, selection):
    songs_list = get_songs_from_folder(folder)
    if 0 <= selection < len(songs_list):
        if playing_folder is folder:
            stop_song()
        songs_list.pop(selection)
        return True, "Canción eliminada de la carpeta."
    return False, "Error: Canción no encontrada."

def get_songs_from_folder(folder):
    for folder_name in folder:
        return folder[folder_name]
    return []


def build_playlist_queue(songs_list, start_index):
    global playlist_queue, current_queue_pos
    playlist_queue = []
    current_queue_pos = 0

    if shuffle_enabled:
        playlist_queue.append(start_index)
        remaining = []
        for i in range(len(songs_list)):
            if i != start_index:
                remaining.append(i)
        random.shuffle(remaining)
        for idx in remaining:
            playlist_queue.append(idx)
    else:
        for i in range(start_index, len(songs_list)):
            playlist_queue.append(i)
        for i in range(0, start_index):
            playlist_queue.append(i)

def play_song(folder, selection, on_auto_next=None):
    global playing_folder
    register_listened_time()
    songs_list = get_songs_from_folder(folder)
    if len(songs_list) > 0:
        if 0 <= selection < len(songs_list):
            playing_folder = folder  
            build_playlist_queue(songs_list, selection)
            return play_current_queue_item(on_auto_next)
        else:
            return False, "Operación cancelada."
    else:
        return False, "Esta carpeta esta vacia"

def play_current_queue_item(on_auto_next=None):
    global current_sound, stop_timer_event, play_started_at
    register_listened_time()
    play_started_at = 0.0
    if playing_folder is None:
        return False, "No hay ninguna carpeta en reproducción."

    songs_list = get_songs_from_folder(playing_folder)
    if len(songs_list) == 0 or len(playlist_queue) == 0:
        return False, "Esta carpeta esta vacia"

    if stop_timer_event is not None:
        stop_timer_event.cancel()
        stop_timer_event = None
    if current_sound is not None:
        current_sound.stop()

    song_index = playlist_queue[current_queue_pos]
    song = songs_list[song_index]
    current_sound = SoundLoader.load(song["path"])

    if current_sound is not None:
        current_sound.volume = current_volume
        current_sound.play()
        play_started_at = time.time()

        segundos = duration_to_seconds(song["duration"])
        if segundos > 0:
            def auto_advance(dt):
                exito, msg = next_song(on_auto_next)
                if on_auto_next is not None:
                    on_auto_next(exito, msg)

            stop_timer_event = Clock.schedule_once(auto_advance, segundos)

        modo = " [SHUFFLE]" if shuffle_enabled else ""
        return True, f"Reproduciendo{modo}: {song['name']} ({song['duration']})"
    else:
        return False, "Error: No se pudo cargar el archivo de audio."

def get_most_played_song(mail):
    register_listened_time()
    if mail == "" or mail is None:
        return None, "", 0

    folders_list = user_folders[mail]
    best_song = None
    best_folder_name = ""
    max_seconds = 0.0

    for i in range(len(folders_list)):
        folder = folders_list[i]
        for folder_name in folder:
            songs_list = folder[folder_name]
            for j in range(len(songs_list)):
                song = songs_list[j]
                sec = 0.0
                for k in song:
                    if k == "listened_seconds":
                        sec = song["listened_seconds"]

                if sec > max_seconds:
                    max_seconds = sec
                    best_song = song
                    best_folder_name = folder_name

    return best_song, best_folder_name, int(max_seconds)

def next_song(on_auto_next=None):
    global current_queue_pos
    register_listened_time()
    if playing_folder is None:
        return False, "No hay ninguna reproducción activa."

    songs_list = get_songs_from_folder(playing_folder)
    if len(songs_list) == 0:
        return False, "Esta carpeta esta vacia"

    if len(playlist_queue) != len(songs_list):
        build_playlist_queue(songs_list, 0)
    else:
        current_queue_pos = (current_queue_pos + 1) % len(playlist_queue)

    return play_current_queue_item(on_auto_next)


def prev_song(on_auto_next=None):
    global current_queue_pos
    register_listened_time()
    if playing_folder is None:
        return False, "No hay ninguna reproducción activa."

    songs_list = get_songs_from_folder(playing_folder)
    if len(songs_list) == 0:
        return False, "Esta carpeta esta vacia"

    if len(playlist_queue) != len(songs_list):
        build_playlist_queue(songs_list, 0)
    else:
        current_queue_pos = (current_queue_pos - 1) % len(playlist_queue)

    return play_current_queue_item(on_auto_next)


def toggle_shuffle(fallback_folder=None):
    global shuffle_enabled
    register_listened_time()
    shuffle_enabled = not shuffle_enabled

    target_folder = playing_folder if playing_folder is not None else fallback_folder
    if target_folder is not None:
        songs_list = get_songs_from_folder(target_folder)
        if len(songs_list) > 0 and len(playlist_queue) == len(songs_list):
            current_song_idx = playlist_queue[current_queue_pos]
            build_playlist_queue(songs_list, current_song_idx)

    return shuffle_enabled

def stop_song():
    global current_sound, stop_timer_event, playing_folder, playlist_queue, current_queue_pos, play_started_at
    register_listened_time()
    play_started_at = 0.0
    if stop_timer_event is not None:
        stop_timer_event.cancel()
        stop_timer_event = None
    if current_sound is not None:
        current_sound.stop()
    playing_folder = None
    playlist_queue = []
    current_queue_pos = 0
    return "Reproducción detenida."

def format_seconds(seconds):
    total = int(seconds)
    if total < 0:
        total = 0
    hours = total // 3600
    minutes = (total % 3600) // 60
    second = total % 60
    if hours > 0:
        return f"{hours}:{minutes:02d}:{second:02d}"
    return f"{minutes:02d}:{second:02d}"


def get_playback_progress():
    register_listened_time()
    if current_sound is not None and playing_folder is not None and len(playlist_queue) > 0:
        songs_list = get_songs_from_folder(playing_folder)
        if len(songs_list) > 0:
            song = songs_list[playlist_queue[current_queue_pos]]
            max_sec = duration_to_seconds(song["duration"])
            if max_sec <= 0:
                max_sec = int(current_sound.length)
            pos = current_sound.get_pos()
            if pos is None or pos < 0:
                pos = 0
            if max_sec > 0 and pos > max_sec:
                pos = max_sec
            return True, pos, max_sec
    return False, 0, 1

def seek_song(target_seconds, on_auto_next=None):
    global stop_timer_event
    if current_sound is not None and playing_folder is not None and len(playlist_queue) > 0:
        songs_list = get_songs_from_folder(playing_folder)
        song = songs_list[playlist_queue[current_queue_pos]]
        max_sec = duration_to_seconds(song["duration"])

        if target_seconds < 0:
            target_seconds = 0
        if max_sec > 0 and target_seconds > max_sec:
            target_seconds = max_sec

        current_sound.seek(target_seconds)

        if stop_timer_event is not None:
            stop_timer_event.cancel()
            stop_timer_event = None

        remaining = max_sec - target_seconds
        if remaining > 0:
            def auto_advance(dt):
                exito, msg = next_song(on_auto_next)
                if on_auto_next is not None:
                    on_auto_next(exito, msg)

            stop_timer_event = Clock.schedule_once(auto_advance, remaining)

def set_volume(volume_value):
    global current_volume
    if volume_value < 0.0:
        volume_value = 0.0
    elif volume_value > 1.0:
        volume_value = 1.0

    current_volume = volume_value
    if current_sound is not None:
        current_sound.volume = current_volume

def get_now_playing_status():
    if current_sound is not None and playing_folder is not None and len(playlist_queue) > 0:
        songs_list = get_songs_from_folder(playing_folder)
        if len(songs_list) > 0:
            song = songs_list[playlist_queue[current_queue_pos]]
            if (shuffle_enabled):
                mode = " [SHUFFLE]"  
            else: 
                mode = ""
            return True, f"Reproduciendo{mode}: {song['name']} ({song['duration']})", shuffle_enabled
    return False, "Listo para reproducir", shuffle_enabled

def search_folders(mail, query):
    folders_list = user_folders[mail]
    clean_query = query.lower()

    if clean_query == "":
        return folders_list

    filtered = []
    for i in range(len(folders_list)):
        folder = folders_list[i]
        for folder_name in folder:
            clean_name = folder_name.lower()
            coincidence = False
            len_search = len(clean_query)
            len_name = len(clean_name)

            if len_search <= len_name:
                for j in range(len_name - len_search + 1):
                    same = True
                    for k in range(len_search):
                        if clean_name[j + k] != clean_query[k]:
                            same = False
                    if same:
                        coincidence = True

            if coincidence:
                filtered.append(folder)

    return filtered

def register_listened_time():
    global play_started_at
    if play_started_at > 0 and playing_folder is not None and len(playlist_queue) > 0:
        songs_list = get_songs_from_folder(playing_folder)
        if 0 <= current_queue_pos < len(playlist_queue) and len(songs_list) > 0:
            song_idx = playlist_queue[current_queue_pos]
            if 0 <= song_idx < len(songs_list):
                song = songs_list[song_idx]
                now = time.time()
                difference = now - play_started_at
                if difference > 0:
                    has_key = False
                    for k in song:
                        if k == "listened_seconds":
                            has_key = True
                    if not has_key:
                        song["listened_seconds"] = 0.0
                    song["listened_seconds"] = song["listened_seconds"] + difference
                play_started_at = now

