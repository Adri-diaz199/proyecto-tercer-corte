import os

os.environ['KIVY_NO_ENV_CONFIG'] = '1'

from kivy.config import Config
Config.set('graphics', 'width', '800')
Config.set('graphics', 'height', '600')

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import funcionalidad_basica as backend
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.popup import Popup


# Paleta "Naranja y violeta" (HEX -> RGBA)
C_AMBER = (244 / 255, 161 / 255, 0 / 255, 1)        # #F4A100
C_ORANGE = (232 / 255, 115 / 255, 12 / 255, 1)      # #E8730C
C_VIOLET = (122 / 255, 62 / 255, 157 / 255, 1)      # #7A3E9D
C_VIOLET_HOVER = (146 / 255, 78 / 255, 186 / 255, 1)
C_PLUM = (62 / 255, 31 / 255, 71 / 255, 1)          # #3E1F47
C_PLUM_LIGHT = (78 / 255, 40 / 255, 90 / 255, 1)
C_BLACK = (26 / 255, 20 / 255, 35 / 255, 1)         # #1A1423
C_SHADOW = (12 / 255, 8 / 255, 18 / 255, 0.75)
C_TEXT_LIGHT = (0.97, 0.95, 0.99, 1)
C_TEXT_MUTED = (0.78, 0.71, 0.84, 1)


class StyledButton(Button):
    """Botón con relleno, borde de acento, sombra y cambio de color al pasar el cursor."""
    def __init__(
        self,
        bg_color=C_ORANGE,
        hover_color=C_AMBER,
        border_color=C_AMBER,
        text_color=C_TEXT_LIGHT,
        hover_text_color=None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        self.base_color = bg_color
        self.hover_color = hover_color
        self.border_color = border_color
        self.base_text_color = text_color
        self.hover_text_color = hover_text_color if hover_text_color else text_color
        self.color = self.base_text_color
        self.font_size = '14sp'
        self.bold = True

        with self.canvas.before:
            # Sombra inferior
            Color(*C_SHADOW)
            self.shadow_rect = RoundedRectangle(pos=(self.x + 2, self.y - 3), size=self.size, radius=[10])
            # Fondo del botón
            self.color_instruction = Color(*self.base_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[10])
            # Borde marcado
            self.border_instruction = Color(*self.border_color)
            self.border_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, 10),
                width=1.3
            )

        self.bind(pos=self._update_graphics, size=self._update_graphics)
        Window.bind(mouse_pos=self._on_mouse_pos)

    def _update_graphics(self, *args):
        self.shadow_rect.pos = (self.x + 2, self.y - 3)
        self.shadow_rect.size = self.size
        self.rect.pos = self.pos
        self.rect.size = self.size
        self.border_line.rounded_rectangle = (self.x, self.y, self.width, self.height, 10)

    def _on_mouse_pos(self, window, pos):
        if not self.get_root_window():
            return
        is_hovered = self.collide_point(*self.to_widget(*pos))
        target_bg = self.hover_color if is_hovered else self.base_color
        target_txt = self.hover_text_color if is_hovered else self.base_text_color
        if self.color_instruction.rgba != list(target_bg):
            self.color_instruction.rgba = target_bg
            self.color = target_txt


class StyledInput(TextInput):
    """Campo de texto oscuro con borde violeta que se ilumina en naranja ámbar al enfocar."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.multiline = False
        self.background_normal = ''
        self.background_active = ''
        self.background_color = C_BLACK
        self.foreground_color = C_TEXT_LIGHT
        self.hint_text_color = C_TEXT_MUTED
        self.cursor_color = C_AMBER
        self.padding = [14, 12, 14, 12]
        self.font_size = '14sp'
        self.size_hint_y = None
        self.height = 44

        with self.canvas.after:
            self.border_color_inst = Color(*C_VIOLET)
            self.border_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, 8),
                width=1.4
            )

        self.bind(pos=self._update_border, size=self._update_border, focus=self._on_focus_border)

    def _update_border(self, *args):
        self.border_line.rounded_rectangle = (self.x, self.y, self.width, self.height, 8)

    def _on_focus_border(self, instance, focused):
        self.border_color_inst.rgba = C_AMBER if focused else C_VIOLET
        self.border_line.width = 1.8 if focused else 1.4

class RichScreen(Screen):
    """Pantalla base con fondo decorado, tarjeta con sombra, borde doble y encabezado violeta."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*C_BLACK)
            self.bg_base = Rectangle(pos=self.pos, size=self.size)
            # Formas geométricas decorativas en el fondo
            Color(62 / 255, 31 / 255, 71 / 255, 0.55)
            self.orb_1 = Ellipse(pos=(-90, 320), size=(360, 360))
            Color(122 / 255, 62 / 255, 157 / 255, 0.25)
            self.orb_2 = Ellipse(pos=(540, -110), size=(380, 380))
            Color(244 / 255, 161 / 255, 0 / 255, 0.08)
            self.orb_3 = Ellipse(pos=(610, 420), size=(220, 220))

        self.bind(pos=self._update_bg, size=self._update_bg)

    def _update_bg(self, *args):
        self.bg_base.pos = self.pos
        self.bg_base.size = self.size

    def create_panel(self, title_text, subtitle_text, width=440, height=440):
        anchor = AnchorLayout(anchor_x='center', anchor_y='center')

        # Contenedor principal de la tarjeta
        card = BoxLayout(
            orientation='vertical',
            size_hint=(None, None),
            size=(width, height),
            padding=[0, 0, 0, 22],
            spacing=12
        )

        with card.canvas.before:
            # Sombra profunda
            Color(*C_SHADOW)
            shadow = RoundedRectangle(pos=(card.x + 8, card.y - 8), size=card.size, radius=[16])
            # Fondo Ciruela (#3E1F47)
            Color(*C_PLUM)
            bg_rect = RoundedRectangle(pos=card.pos, size=card.size, radius=[16])
            # Borde exterior Violeta (#7A3E9D)
            Color(*C_VIOLET)
            outer_border = Line(
                rounded_rectangle=(card.x, card.y, card.width, card.height, 16),
                width=2.0
            )

        def update_card(inst, val):
            shadow.pos = (inst.x + 8, inst.y - 8)
            shadow.size = inst.size
            bg_rect.pos = inst.pos
            bg_rect.size = inst.size
            outer_border.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 16)

        card.bind(pos=update_card, size=update_card)

        # Encabezado superior con banda Violeta (#7A3E9D) y línea Naranja Ámbar (#F4A100)
        header = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=78,
            padding=[24, 12, 24, 10],
            spacing=2
        )
        with header.canvas.before:
            Color(*C_VIOLET)
            header_bg = RoundedRectangle(
                pos=header.pos,
                size=header.size,
                radius=[16, 16, 0, 0]
            )
            Color(*C_AMBER)
            accent_bar = Rectangle(pos=header.pos, size=(header.width, 4))

        def update_header(inst, val):
            header_bg.pos = inst.pos
            header_bg.size = inst.size
            accent_bar.pos = inst.pos
            accent_bar.size = (inst.width, 4)

        header.bind(pos=update_header, size=update_header)

        title_lbl = Label(
            text=title_text,
            font_size='22sp',
            bold=True,
            color=C_TEXT_LIGHT,
            halign='left',
            valign='middle'
        )
        title_lbl.bind(size=title_lbl.setter('text_size'))

        sub_lbl = Label(
            text=subtitle_text,
            font_size='13sp',
            color=C_AMBER,
            bold=True,
            halign='left',
            valign='middle'
        )
        sub_lbl.bind(size=sub_lbl.setter('text_size'))

        header.add_widget(title_lbl)
        header.add_widget(sub_lbl)
        card.add_widget(header)

        # Cuerpo interno con márgenes laterales
        body = BoxLayout(
            orientation='vertical',
            padding=[26, 8, 26, 0],
            spacing=12
        )
        card.add_widget(body)

        anchor.add_widget(card)
        self.add_widget(anchor)
        return body, title_lbl, sub_lbl

    def go_to(self, screen_name, direction='left'):
        self.manager.transition.direction = direction
        self.manager.current = screen_name


# --- 1. PANTALLA DE INICIO ---
class BootMenuScreen(RichScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, _, _ = self.create_panel(
            title_text="SOUND VAULT",
            subtitle_text="GESTOR Y REPRODUCTOR DE AUDIO",
            width=420,
            height=380
        )

        info_box = BoxLayout(size_hint_y=None, height=44, padding=[10, 0, 10, 0])
        with info_box.canvas.before:
            Color(*C_BLACK)
            r = RoundedRectangle(pos=info_box.pos, size=info_box.size, radius=[8])
        info_box.bind(pos=lambda i, v: setattr(r, 'pos', i.pos), size=lambda i, v: setattr(r, 'size', i.size))

        info_box.add_widget(Label(
            text="Accede a tu biblioteca personal de musicas",
            font_size='13sp',
            color=C_TEXT_MUTED
        ))
        body.add_widget(info_box)

        btn_login = StyledButton(
            text="INICIAR SESIÓN",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            text_color=C_TEXT_LIGHT,
            hover_text_color=C_BLACK,
            size_hint_y=None,
            height=48
        )
        btn_register = StyledButton(
            text="CREAR CUENTA NUEVA",
            bg_color=C_VIOLET,
            hover_color=C_VIOLET_HOVER,
            border_color=C_AMBER,
            size_hint_y=None,
            height=48
        )
        btn_exit = StyledButton(
            text="CERRAR PROGRAMA",
            bg_color=C_BLACK,
            hover_color=C_PLUM_LIGHT,
            border_color=C_ORANGE,
            text_color=C_ORANGE,
            hover_text_color=C_AMBER,
            size_hint_y=None,
            height=44
        )

        btn_login.bind(on_release=lambda *_: self.go_to('login', direction='left'))
        btn_register.bind(on_release=lambda *_: self.go_to('register', direction='left'))
        btn_exit.bind(on_release=lambda *_: App.get_running_app().stop())

        body.add_widget(btn_login)
        body.add_widget(btn_register)
        body.add_widget(btn_exit)


# --- 2. INICIAR SESIÓN ---
class LoginScreen(RichScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, _, _ = self.create_panel(
            title_text="INICIAR SESIÓN",
            subtitle_text="INGRESA TUS CREDENCIALES",
            width=430,
            height=420
        )

        self.mail_input = StyledInput(hint_text="Correo electrónico")
        self.pass_input = StyledInput(hint_text="Contraseña", password=True)

        self.status_label = Label(
            text="",
            font_size='13sp',
            bold=True,
            color=C_AMBER,
            size_hint_y=None,
            height=32,
            halign='center',
            valign='middle'
        )
        self.status_label.bind(size=self.status_label.setter('text_size'))

        btn_submit = StyledButton(
            text="ENTRAR AL PERFIL",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            size_hint_y=None,
            height=48
        )
        btn_back = StyledButton(
            text="VOLVER AL INICIO",
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            size_hint_y=None,
            height=42
        )

        btn_submit.bind(on_release=self.on_login)
        btn_back.bind(on_release=self.on_back)

        body.add_widget(self.mail_input)
        body.add_widget(self.pass_input)
        body.add_widget(self.status_label)
        body.add_widget(btn_submit)
        body.add_widget(btn_back)

    def on_login(self, *args):
        mail, mensaje = backend.sign_in_request(self.mail_input.text, self.pass_input.text)
        if mail is not None:
            App.get_running_app().current_user = mail
            self.mail_input.text = ""
            self.pass_input.text = ""
            self.status_label.text = ""
            self.go_to('index', direction='left')
        else:
            self.status_label.text = mensaje

    def on_back(self, *args):
        self.status_label.text = ""
        self.go_to('menu', direction='right')


# --- 3. REGISTRO ---
class RegisterScreen(RichScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, _, _ = self.create_panel(
            title_text="REGISTRO DE USUARIO",
            subtitle_text="CREA TU PERFIL SEGURO",
            width=430,
            height=480
        )

        self.mail_input = StyledInput(hint_text="Correo electrónico")
        self.pass_input = StyledInput(hint_text="Contraseña", password=True)
        self.confirm_input = StyledInput(hint_text="Confirmar contraseña", password=True)

        self.status_label = Label(
            text="",
            font_size='13sp',
            bold=True,
            color=C_AMBER,
            size_hint_y=None,
            height=36,
            halign='center',
            valign='middle'
        )
        self.status_label.bind(size=self.status_label.setter('text_size'))

        btn_submit = StyledButton(
            text="REGISTRAR Y CONTINUAR",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            size_hint_y=None,
            height=48
        )
        btn_back = StyledButton(
            text="VOLVER AL INICIO",
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            size_hint_y=None,
            height=42
        )

        btn_submit.bind(on_release=self.on_register)
        btn_back.bind(on_release=self.on_back)

        body.add_widget(self.mail_input)
        body.add_widget(self.pass_input)
        body.add_widget(self.confirm_input)
        body.add_widget(self.status_label)
        body.add_widget(btn_submit)
        body.add_widget(btn_back)

    def on_register(self, *args):
        mail, mensaje = backend.sign_up_request(
            self.mail_input.text,
            self.pass_input.text,
            self.confirm_input.text
        )
        if mail is not None:
            App.get_running_app().current_user = mail
            self.mail_input.text = ""
            self.pass_input.text = ""
            self.confirm_input.text = ""
            self.status_label.text = ""
            self.go_to('index', direction='left')
        else:
            self.status_label.text = mensaje

    def on_back(self, *args):
        self.status_label.text = ""
        self.go_to('menu', direction='right')


# --- 4. INDEX (PERFIL Y CARPETAS SIN BÚSQUEDA POR TEXTO) ---
class IndexScreen(RichScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, self.title_lbl, self.sub_lbl = self.create_panel(
            title_text="PANEL DE CARPETAS",
            subtitle_text="USUARIO ACTIVO",
            width=660,
            height=520
        )

        # Panel de creación de carpeta
        create_box = BoxLayout(
            orientation='horizontal',
            spacing=10,
            size_hint_y=None,
            height=56,
            padding=[10, 6, 10, 6]
        )
        with create_box.canvas.before:
            Color(*C_BLACK)
            cb_bg = RoundedRectangle(pos=create_box.pos, size=create_box.size, radius=[10])
            Color(*C_VIOLET)
            cb_line = Line(rounded_rectangle=(create_box.x, create_box.y, create_box.width, create_box.height, 10), width=1.2)

        def update_cb(inst, val):
            cb_bg.pos = inst.pos
            cb_bg.size = inst.size
            cb_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        create_box.bind(pos=update_cb, size=update_cb)

        self.new_folder_input = StyledInput(hint_text="Escribe el nombre de una nueva carpeta...")
        btn_create = StyledButton(
            text="+ CREAR CARPETA",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            size_hint_x=None,
            width=170,
            height=44
        )
        btn_create.bind(on_release=self.on_create_folder)
        create_box.add_widget(self.new_folder_input)
        create_box.add_widget(btn_create)
        body.add_widget(create_box)

        self.status_label = Label(
            text="",
            font_size='13sp',
            bold=True,
            color=C_AMBER,
            size_hint_y=None,
            height=22
        )
        body.add_widget(self.status_label)

        # Lista visual de carpetas
        list_wrapper = BoxLayout(orientation='vertical', padding=[10, 10, 10, 10], spacing=6)
        with list_wrapper.canvas.before:
            Color(*C_BLACK)
            lw_bg = RoundedRectangle(pos=list_wrapper.pos, size=list_wrapper.size, radius=[10])
            Color(*C_VIOLET)
            lw_line = Line(rounded_rectangle=(list_wrapper.x, list_wrapper.y, list_wrapper.width, list_wrapper.height, 10), width=1.2)

        def update_lw(inst, val):
            lw_bg.pos = inst.pos
            lw_bg.size = inst.size
            lw_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        list_wrapper.bind(pos=update_lw, size=update_lw)

        list_wrapper.add_widget(Label(
            text="COLECCIONES DISPONIBLES (SELECCIONA UNA PARA ABRIR)",
            font_size='12sp',
            bold=True,
            color=C_TEXT_MUTED,
            size_hint_y=None,
            height=20
        ))

        scroll = ScrollView()
        self.folders_container = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None, padding=[2, 4, 2, 4])
        self.folders_container.bind(minimum_height=self.folders_container.setter('height'))
        scroll.add_widget(self.folders_container)
        list_wrapper.add_widget(scroll)
        body.add_widget(list_wrapper)

        btn_logout = StyledButton(
            text="CERRAR SESIÓN",
            bg_color=C_BLACK,
            hover_color=C_PLUM_LIGHT,
            border_color=C_ORANGE,
            text_color=C_ORANGE,
            hover_text_color=C_AMBER,
            size_hint_y=None,
            height=44
        )
        btn_logout.bind(on_release=self.on_logout)
        body.add_widget(btn_logout)

    def on_pre_enter(self):
        mail = App.get_running_app().current_user
        self.sub_lbl.text = f"PERFIL: {mail}"
        self.status_label.text = ""
        self.refresh_folders()

    def refresh_folders(self):
        self.folders_container.clear_widgets()
        mail = App.get_running_app().current_user
        folders_list = backend.get_folders(mail)

        if len(folders_list) == 0:
            self.folders_container.add_widget(Label(
                text="No hay carpetas creadas todavía. Crea una arriba para empezar.",
                color=C_TEXT_MUTED,
                font_size='13sp',
                size_hint_y=None,
                height=44
            ))
            return

        for i in range(len(folders_list)):
            folder = folders_list[i]
            for folder_name in folder:
                canciones = folder[folder_name]
                total_canciones = len(canciones)
                btn_folder = StyledButton(
                    text=f"CARPETA:  {folder_name.upper()}   |   {total_canciones} PISTAS",
                    bg_color=C_VIOLET,
                    hover_color=C_ORANGE,
                    border_color=C_AMBER,
                    size_hint_y=None,
                    height=46
                )
                btn_folder.bind(on_release=lambda inst, f=folder: self.open_folder(f))
                self.folders_container.add_widget(btn_folder)

    def on_create_folder(self, *args):
        mail = App.get_running_app().current_user
        folder, mensaje = backend.create_folder(mail, self.new_folder_input.text)
        if folder is not None:
            self.new_folder_input.text = ""
            self.status_label.color = C_AMBER
            self.status_label.text = mensaje
            self.refresh_folders()
        else:
            self.status_label.color = C_ORANGE
            self.status_label.text = mensaje

    def open_folder(self, folder):
        App.get_running_app().current_folder = folder
        self.go_to('folder_menu', direction='left')

    def on_logout(self, *args):
        backend.stop_song()
        App.get_running_app().current_user = None
        App.get_running_app().current_folder = None
        self.go_to('menu', direction='right')


# --- 5. FOLDER MENU (REPRODUCTOR DE CARPETA) ---
class FolderMenuScreen(RichScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, self.title_lbl, self.sub_lbl = self.create_panel(
            title_text="CARPETA DE AUDIO",
            subtitle_text="REPRODUCTOR ACTIVO",
            width=660,
            height=530
        )

        # Barra para agregar canción (campo + botón examinar + botón agregar)
        add_box = BoxLayout(
            orientation='horizontal',
            spacing=8,
            size_hint_y=None,
            height=56,
            padding=[10, 6, 10, 6]
        )
        with add_box.canvas.before:
            Color(*C_BLACK)
            ab_bg = RoundedRectangle(pos=add_box.pos, size=add_box.size, radius=[10])
            Color(*C_VIOLET)
            ab_line = Line(rounded_rectangle=(add_box.x, add_box.y, add_box.width, add_box.height, 10), width=1.2)

        def update_ab(inst, val):
            ab_bg.pos = inst.pos
            ab_bg.size = inst.size
            ab_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        add_box.bind(pos=update_ab, size=update_ab)

        self.song_path_input = StyledInput(hint_text="Ruta del archivo o usa Examinar...")

        btn_browse = StyledButton(
            text="EXAMINAR",
            bg_color=C_VIOLET,
            hover_color=C_VIOLET_HOVER,
            border_color=C_AMBER,
            size_hint_x=None,
            width=115,
            height=44
        )
        btn_browse.bind(on_release=self.open_file_chooser)

        btn_add = StyledButton(
            text="+ AGREGAR",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            size_hint_x=None,
            width=125,
            height=44
        )
        btn_add.bind(on_release=self.on_add_song)

        add_box.add_widget(self.song_path_input)
        add_box.add_widget(btn_browse)
        add_box.add_widget(btn_add)
        body.add_widget(add_box)

        # Banner de estado / Now Playing
        now_playing_box = BoxLayout(size_hint_y=None, height=34, padding=[12, 0, 12, 0])
        with now_playing_box.canvas.before:
            Color(*C_BLACK)
            np_bg = RoundedRectangle(pos=now_playing_box.pos, size=now_playing_box.size, radius=[8])
            Color(*C_AMBER)
            np_accent = Rectangle(pos=now_playing_box.pos, size=(5, now_playing_box.height))

        def update_np(inst, val):
            np_bg.pos = inst.pos
            np_bg.size = inst.size
            np_accent.pos = inst.pos
            np_accent.size = (5, inst.height)

        now_playing_box.bind(pos=update_np, size=update_np)

        self.status_label = Label(
            text="Listo para reproducir",
            font_size='13sp',
            bold=True,
            color=C_AMBER,
            halign='left',
            valign='middle'
        )
        self.status_label.bind(size=self.status_label.setter('text_size'))
        now_playing_box.add_widget(self.status_label)
        body.add_widget(now_playing_box)

        # Lista de canciones
        songs_wrapper = BoxLayout(orientation='vertical', padding=[10, 10, 10, 10], spacing=6)
        with songs_wrapper.canvas.before:
            Color(*C_BLACK)
            sw_bg = RoundedRectangle(pos=songs_wrapper.pos, size=songs_wrapper.size, radius=[10])
            Color(*C_VIOLET)
            sw_line = Line(rounded_rectangle=(songs_wrapper.x, songs_wrapper.y, songs_wrapper.width, songs_wrapper.height, 10), width=1.2)

        def update_sw(inst, val):
            sw_bg.pos = inst.pos
            sw_bg.size = inst.size
            sw_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        songs_wrapper.bind(pos=update_sw, size=update_sw)

        songs_wrapper.add_widget(Label(
            text="LISTA DE REPRODUCCIÓN (HAZ CLIC EN UNA CANCIÓN)",
            font_size='12sp',
            bold=True,
            color=C_TEXT_MUTED,
            size_hint_y=None,
            height=20
        ))

        scroll = ScrollView()
        self.songs_container = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None, padding=[2, 4, 2, 4])
        self.songs_container.bind(minimum_height=self.songs_container.setter('height'))
        scroll.add_widget(self.songs_container)
        songs_wrapper.add_widget(scroll)
        body.add_widget(songs_wrapper)

        # Controles inferiores
        bottom_row = BoxLayout(orientation='horizontal', spacing=12, size_hint_y=None, height=44)
        btn_stop = StyledButton(
            text="DETENER MÚSICA",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            height=44
        )
        btn_back = StyledButton(
            text="VOLVER A CARPETAS",
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            height=44
        )

        btn_stop.bind(on_release=self.on_stop_song)
        btn_back.bind(on_release=lambda *_: self.go_to('index', direction='right'))

        bottom_row.add_widget(btn_stop)
        bottom_row.add_widget(btn_back)
        body.add_widget(bottom_row)

    def open_file_chooser(self, *args):
        content = BoxLayout(orientation='vertical', spacing=10, padding=12)

        filechooser = FileChooserListView(
            path=os.path.expanduser('~'),
            filters=['*.mp3', '*.wav', '*.ogg', '*.flac', '*.m4a']
        )

        buttons_row = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=44)
        btn_select = StyledButton(
            text="SELECCIONAR ARCHIVO",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            height=44
        )
        btn_cancel = StyledButton(
            text="CANCELAR",
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            height=44
        )

        buttons_row.add_widget(btn_select)
        buttons_row.add_widget(btn_cancel)
        content.add_widget(filechooser)
        content.add_widget(buttons_row)

        popup = Popup(
            title="SELECCIONAR ARCHIVO DE AUDIO",
            title_color=C_AMBER,
            title_size='15sp',
            separator_color=C_ORANGE,
            background_color=C_PLUM,
            content=content,
            size_hint=(0.88, 0.88)
        )

        def confirm_selection(*_):
            if len(filechooser.selection) > 0:
                self.song_path_input.text = filechooser.selection[0]
                popup.dismiss()

        # Permite confirmar tanto con el botón como haciendo doble clic en el archivo
        btn_select.bind(on_release=confirm_selection)
        filechooser.bind(on_submit=confirm_selection)
        btn_cancel.bind(on_release=popup.dismiss)

        popup.open()

    def on_pre_enter(self):
        folder = App.get_running_app().current_folder
        folder_name = ""
        for key in folder:
            folder_name = key
        self.title_lbl.text = folder_name.upper()
        self.refresh_songs()

    def refresh_songs(self):
        self.songs_container.clear_widgets()
        folder = App.get_running_app().current_folder

        songs_list = []
        for key in folder:
            songs_list = folder[key]

        self.sub_lbl.text = f"TOTAL DE CANCIONES: {len(songs_list)}"

        if len(songs_list) == 0:
            self.songs_container.add_widget(Label(
                text="Esta carpeta está vacía. Agrega la ruta de un audio arriba.",
                color=C_TEXT_MUTED,
                font_size='13sp',
                size_hint_y=None,
                height=44
            ))
            return

        for i in range(len(songs_list)):
            song_name = os.path.basename(songs_list[i])
            btn_song = StyledButton(
                text=f"PISTA #{i + 1}   —   {song_name}",
                bg_color=C_PLUM_LIGHT,
                hover_color=C_VIOLET,
                border_color=C_ORANGE,
                size_hint_y=None,
                height=44
            )
            btn_song.bind(on_release=lambda inst, idx=i: self.on_play_song(idx))
            self.songs_container.add_widget(btn_song)

    def on_add_song(self, *args):
        folder = App.get_running_app().current_folder
        exito, mensaje = backend.add_song(folder, self.song_path_input.text)
        if exito:
            self.song_path_input.text = ""
            self.status_label.color = C_AMBER
            self.status_label.text = mensaje
            self.refresh_songs()
        else:
            self.status_label.color = C_ORANGE
            self.status_label.text = mensaje

    def on_play_song(self, selection):
        folder = App.get_running_app().current_folder
        exito, mensaje = backend.play_song(folder, selection)
        self.status_label.color = C_AMBER if exito else C_ORANGE
        self.status_label.text = mensaje

    def on_stop_song(self, *args):
        mensaje = backend.stop_song()
        self.status_label.color = C_TEXT_MUTED
        self.status_label.text = mensaje

class Application(App):
    current_user = None
    current_folder = None

    def build(self):
        self.title = "Sound Vault"
        Window.clearcolor = C_BLACK

        sm = ScreenManager(transition=SlideTransition())
        sm.add_widget(BootMenuScreen(name='menu'))
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(RegisterScreen(name='register'))
        sm.add_widget(IndexScreen(name='index'))
        sm.add_widget(FolderMenuScreen(name='folder_menu'))
        return sm


if __name__ == '__main__':
    Application().run()