import os

os.environ['KIVY_NO_ENV_CONFIG'] = '1'

from kivy.config import Config
Config.set('graphics', 'width', '1060')
Config.set('graphics', 'height', '680')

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
from kivy.uix.slider import Slider
from kivy.clock import Clock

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

class AudioPlayerMixin:
    def init_player_controls(self):
        self.is_seeking = False

        # --- PANEL VERTICAL DE VOLUMEN (DERECHA) ---
        right_volume_panel = BoxLayout(
            orientation='vertical',
            spacing=8,
            padding=[8, 14, 8, 14],
            size_hint=(None, 1),
            width=95
        )
        with right_volume_panel.canvas.before:
            Color(*C_PLUM)
            rv_bg = RoundedRectangle(pos=right_volume_panel.pos, size=right_volume_panel.size, radius=[14])
            Color(*C_ORANGE)
            rv_line = Line(rounded_rectangle=(right_volume_panel.x, right_volume_panel.y, right_volume_panel.width, right_volume_panel.height, 14), width=1.4)

        def update_rv(inst, val):
            rv_bg.pos = inst.pos
            rv_bg.size = inst.size
            rv_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 14)

        right_volume_panel.bind(pos=update_rv, size=update_rv)

        self.vol_percent_lbl = Label(
            text="100%",
            font_size='13sp',
            bold=True,
            color=C_AMBER,
            size_hint_y=None,
            height=26
        )

        self.volume_slider = Slider(
            orientation='vertical',
            min=0,
            max=100,
            value=int(backend.current_volume * 100),
            cursor_size=(18, 18),
            value_track=True,
            value_track_color=C_ORANGE
        )
        self.volume_slider.bind(value=self.on_volume_change)

        vol_title_lbl = Label(
            text="VOL",
            font_size='12sp',
            bold=True,
            color=C_TEXT_MUTED,
            size_hint_y=None,
            height=24
        )

        right_volume_panel.add_widget(self.vol_percent_lbl)
        right_volume_panel.add_widget(self.volume_slider)
        right_volume_panel.add_widget(vol_title_lbl)

        # --- DOCK INFERIOR (NOW PLAYING + 4 BOTONES + BARRA DE PROGRESO) ---
        bottom_player_dock = BoxLayout(
            orientation='vertical',
            spacing=8,
            padding=[14, 10, 14, 10],
            size_hint=(1, None),
            height=134
        )
        with bottom_player_dock.canvas.before:
            Color(*C_PLUM)
            bpd_bg = RoundedRectangle(pos=bottom_player_dock.pos, size=bottom_player_dock.size, radius=[14])
            Color(*C_VIOLET)
            bpd_line = Line(rounded_rectangle=(bottom_player_dock.x, bottom_player_dock.y, bottom_player_dock.width, bottom_player_dock.height, 14), width=1.4)

        def update_bpd(inst, val):
            bpd_bg.pos = inst.pos
            bpd_bg.size = inst.size
            bpd_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 14)

        bottom_player_dock.bind(pos=update_bpd, size=update_bpd)

        now_playing_box = BoxLayout(size_hint_y=None, height=28, padding=[10, 0, 10, 0])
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
        bottom_player_dock.add_widget(now_playing_box)

        footer_box = BoxLayout(
            orientation='horizontal',
            spacing=10,
            size_hint_y=None,
            height=42
        )

        self.btn_prev = StyledButton(
            text="<< ANTERIOR",
            bg_color=C_PLUM_LIGHT,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            height=40
        )
        self.btn_stop = StyledButton(
            text="DETENER",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            height=40
        )
        self.btn_next = StyledButton(
            text="SIGUIENTE >>",
            bg_color=C_PLUM_LIGHT,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            height=40
        )
        self.btn_shuffle = StyledButton(
            text="SHUFFLE: OFF",
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_AMBER,
            height=40
        )

        self.btn_prev.bind(on_release=self.on_prev_song)
        self.btn_stop.bind(on_release=self.on_stop_song)
        self.btn_next.bind(on_release=self.on_next_song)
        self.btn_shuffle.bind(on_release=self.on_toggle_shuffle)

        footer_box.add_widget(self.btn_prev)
        footer_box.add_widget(self.btn_stop)
        footer_box.add_widget(self.btn_next)
        footer_box.add_widget(self.btn_shuffle)
        bottom_player_dock.add_widget(footer_box)

        progress_box = BoxLayout(
            orientation='horizontal',
            spacing=10,
            size_hint_y=None,
            height=30,
            padding=[8, 0, 8, 0]
        )
        with progress_box.canvas.before:
            Color(*C_BLACK)
            pb_bg = RoundedRectangle(pos=progress_box.pos, size=progress_box.size, radius=[8])

        def update_pb(inst, val):
            pb_bg.pos = inst.pos
            pb_bg.size = inst.size

        progress_box.bind(pos=update_pb, size=update_pb)

        self.current_time_lbl = Label(
            text="00:00",
            font_size='12sp',
            bold=True,
            color=C_AMBER,
            size_hint_x=None,
            width=48
        )

        self.progress_slider = Slider(
            min=0,
            max=100,
            value=0,
            cursor_size=(16, 16),
            value_track=True,
            value_track_color=C_ORANGE
        )
        self.progress_slider.bind(on_touch_down=self.on_slider_touch_down)
        self.progress_slider.bind(on_touch_move=self.on_slider_touch_move)
        self.progress_slider.bind(on_touch_up=self.on_slider_touch_up)

        self.total_time_lbl = Label(
            text="00:00",
            font_size='12sp',
            bold=True,
            color=C_TEXT_MUTED,
            size_hint_x=None,
            width=48
        )

        progress_box.add_widget(self.current_time_lbl)
        progress_box.add_widget(self.progress_slider)
        progress_box.add_widget(self.total_time_lbl)
        bottom_player_dock.add_widget(progress_box)

        Clock.schedule_interval(self.update_progress_bar, 0.25)
        return right_volume_panel, bottom_player_dock

    def sync_player_state(self):
        # Sincroniza volumen
        vol_pct = int(backend.current_volume * 100)
        self.volume_slider.value = vol_pct
        self.vol_percent_lbl.text = f"{vol_pct}%"

        # Sincroniza canción en reproducción y estado de Shuffle
        activo, msg, shuffle_on = backend.get_now_playing_status()
        self.status_label.color = C_AMBER if activo else C_TEXT_MUTED
        self.status_label.text = msg

        if shuffle_on:
            self.btn_shuffle.text = "SHUFFLE: ON"
            self.btn_shuffle.bg_color = C_VIOLET
        else:
            self.btn_shuffle.text = "SHUFFLE: OFF"
            self.btn_shuffle.bg_color = C_BLACK

        self._refresh_index_most_played()
    
    def _refresh_index_most_played(self):
        if hasattr(self, "update_most_played"):
            self.update_most_played()
            return
        app = App.get_running_app()
        if app and app.root:
            for screen in app.root.screens:
                if hasattr(screen, "update_most_played"):
                    screen.update_most_played()

    def _update_now_playing_ui(self, exito, mensaje):
        self.status_label.color = C_AMBER if exito else C_ORANGE
        self.status_label.text = mensaje
        self._refresh_index_most_played()

    def on_prev_song(self, *args):
        exito, mensaje = backend.prev_song(on_auto_next=self._update_now_playing_ui)
        self._update_now_playing_ui(exito, mensaje)

    def on_next_song(self, *args):
        exito, mensaje = backend.next_song(on_auto_next=self._update_now_playing_ui)
        self._update_now_playing_ui(exito, mensaje)

    def on_toggle_shuffle(self, *args):
        folder = getattr(App.get_running_app(), 'current_folder', None)
        activo = backend.toggle_shuffle(fallback_folder=folder)
        if activo:
            self.btn_shuffle.text = "SHUFFLE: ON"
            self.btn_shuffle.bg_color = C_VIOLET
            self.status_label.color = C_AMBER
            self.status_label.text = "Modo aleatorio (Shuffle) activado"
        else:
            self.btn_shuffle.text = "SHUFFLE: OFF"
            self.btn_shuffle.bg_color = C_BLACK
            self.status_label.color = C_TEXT_MUTED
            self.status_label.text = "Modo aleatorio (Shuffle) desactivado"

    def on_stop_song(self, *args):
        mensaje = backend.stop_song()
        self.status_label.color = C_TEXT_MUTED
        self.status_label.text = mensaje
        self._refresh_index_most_played()

    def on_volume_change(self, slider, value):
        porcentaje = int(value)
        self.vol_percent_lbl.text = f"{porcentaje}%"
        backend.set_volume(value / 100.0)

    def update_progress_bar(self, dt):
        # Solo actualiza si esta pantalla es la que está visible actualmente
        if self.manager and self.manager.current != self.name:
            return
        if self.is_seeking:
            return

        activo, pos, max_sec = backend.get_playback_progress()
        if activo:
            self.progress_slider.max = max_sec if max_sec > 0 else 1
            self.progress_slider.value = pos
            self.current_time_lbl.text = backend.format_seconds(pos)
            self.total_time_lbl.text = backend.format_seconds(max_sec)
            self._refresh_index_most_played()
        else:
            self.progress_slider.value = 0
            self.current_time_lbl.text = "00:00"
            self.total_time_lbl.text = "00:00"

    def on_slider_touch_down(self, slider, touch):
        if slider.collide_point(*touch.pos):
            self.is_seeking = True
            self.current_time_lbl.text = backend.format_seconds(slider.value)

    def on_slider_touch_move(self, slider, touch):
        if self.is_seeking:
            self.current_time_lbl.text = backend.format_seconds(slider.value)

    def on_slider_touch_up(self, slider, touch):
        if self.is_seeking:
            self.is_seeking = False
            backend.seek_song(slider.value, on_auto_next=self._update_now_playing_ui)


# --- 4. INDEX (PERFIL Y CARPETAS SIN BÚSQUEDA POR TEXTO) ---
class IndexScreen(RichScreen, AudioPlayerMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, self.title_lbl, self.sub_lbl = self.create_panel(
            title_text="MIS CARPETAS",
            subtitle_text="BIBLIOTECA DE AUDIO",
            width=866,
            height=475
        )

        # Extraer el panel central de IndexScreen
        center_panel = self.children[0]
        self.remove_widget(center_panel)
        center_panel.size_hint = (None, None)
        center_panel.size = (866, 475)

        # Reorganizar encabezado en 2 columnas:
        # Izquierda: título y correo | Derecha: canción más escuchada y carpeta
        header_parent = self.title_lbl.parent
        title_idx = header_parent.children.index(self.title_lbl)

        header_parent.remove_widget(self.title_lbl)
        header_parent.remove_widget(self.sub_lbl)

        header_row = BoxLayout(
            orientation='horizontal',
            spacing=12,
            size_hint_y=None,
            height=58
        )

        left_header = BoxLayout(orientation='vertical', spacing=2, size_hint_x=0.48)
        self.title_lbl.halign = 'left'
        self.title_lbl.bind(size=self.title_lbl.setter('text_size'))
        self.sub_lbl.halign = 'left'
        self.sub_lbl.bind(size=self.sub_lbl.setter('text_size'))
        left_header.add_widget(self.title_lbl)
        left_header.add_widget(self.sub_lbl)

        right_header = BoxLayout(
            orientation='vertical',
            padding=[12, 6, 12, 6],
            size_hint_x=0.52
        )
        with right_header.canvas.before:
            Color(*C_BLACK)
            rh_bg = RoundedRectangle(pos=right_header.pos, size=right_header.size, radius=[10])
            Color(*C_AMBER)
            rh_line = Line(rounded_rectangle=(right_header.x, right_header.y, right_header.width, right_header.height, 10), width=1.1)

        def update_rh(inst, val):
            rh_bg.pos = inst.pos
            rh_bg.size = inst.size
            rh_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        right_header.bind(pos=update_rh, size=update_rh)

        self.top_song_lbl = Label(
            text="MÁS ESCUCHADA:\nAún sin tiempo registrado",
            font_size='12sp',
            bold=True,
            color=C_AMBER,
            halign='right',
            valign='middle'
        )
        self.top_song_lbl.bind(size=self.top_song_lbl.setter('text_size'))
        right_header.add_widget(self.top_song_lbl)

        header_row.add_widget(left_header)
        header_row.add_widget(right_header)

        insert_pos = min(title_idx, len(header_parent.children))
        header_parent.add_widget(header_row, index=insert_pos)

        root_layout = BoxLayout(
            orientation='vertical',
            spacing=12,
            size_hint=(None, None),
            size=(975, 615),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )

        top_row = BoxLayout(
            orientation='horizontal',
            spacing=14,
            size_hint=(1, None),
            height=475
        )

        # Barra para crear nueva carpeta
        create_box = BoxLayout(
            orientation='horizontal',
            spacing=8,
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

        self.new_folder_input = StyledInput(hint_text="Nombre de la nueva carpeta...")

        btn_create = StyledButton(
            text="+ CREAR CARPETA",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            size_hint_x=None,
            width=165,
            height=44
        )
        btn_create.bind(on_release=self.on_create_folder)

        create_box.add_widget(self.new_folder_input)
        create_box.add_widget(btn_create)
        body.add_widget(create_box)

        # Contenedor principal de carpetas y buscador
        folders_wrapper = BoxLayout(orientation='vertical', padding=[10, 10, 10, 10], spacing=6)
        with folders_wrapper.canvas.before:
            Color(*C_BLACK)
            fw_bg = RoundedRectangle(pos=folders_wrapper.pos, size=folders_wrapper.size, radius=[10])
            Color(*C_VIOLET)
            fw_line = Line(rounded_rectangle=(folders_wrapper.x, folders_wrapper.y, folders_wrapper.width, folders_wrapper.height, 10), width=1.2)

        def update_fw(inst, val):
            fw_bg.pos = inst.pos
            fw_bg.size = inst.size
            fw_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        folders_wrapper.bind(pos=update_fw, size=update_fw)

        search_row = BoxLayout(orientation='horizontal', spacing=8, size_hint_y=None, height=38)

        self.search_folder_input = StyledInput(hint_text="Buscar carpeta por nombre...")
        self.search_folder_input.bind(text=self.on_search_folder_text)

        btn_clear_search = StyledButton(
            text="LIMPIAR",
            bg_color=C_PLUM_LIGHT,
            hover_color=C_VIOLET,
            border_color=C_AMBER,
            size_hint_x=None,
            width=95,
            height=38
        )
        btn_clear_search.bind(on_release=self.clear_folder_search)

        search_row.add_widget(self.search_folder_input)
        search_row.add_widget(btn_clear_search)
        folders_wrapper.add_widget(search_row)

        folders_wrapper.add_widget(Label(
            text="CARPETAS DISPONIBLES (HAZ CLIC PARA ABRIR)",
            font_size='12sp',
            bold=True,
            color=C_TEXT_MUTED,
            size_hint_y=None,
            height=20
        ))

        scroll = ScrollView()
        self.folders_container = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None, padding=[2, 4, 2, 4])
        self.folders_container.bind(minimum_height=self.folders_container.setter('height'))
        scroll.add_widget(self.folders_container)
        folders_wrapper.add_widget(scroll)
        body.add_widget(folders_wrapper)

        # Botón cerrar sesión
        btn_logout = StyledButton(
            text="CERRAR SESIÓN",
            bg_color=C_BLACK,
            hover_color=C_ORANGE,
            border_color=C_ORANGE,
            size_hint_y=None,
            height=42
        )
        btn_logout.bind(on_release=self.on_logout)
        body.add_widget(btn_logout)

        # Conectar volumen derecho y dock inferior desde AudioPlayerMixin
        right_volume_panel, bottom_player_dock = self.init_player_controls()
        top_row.add_widget(center_panel)
        top_row.add_widget(right_volume_panel)

        root_layout.add_widget(top_row)
        root_layout.add_widget(bottom_player_dock)
        self.add_widget(root_layout)

    def on_pre_enter(self):
        mail = App.get_running_app().current_user
        self.sub_lbl.text = f"PERFIL: {mail}"
        self.search_folder_input.text = ""
        self.refresh_folders()
        self.sync_player_state()
        self.update_most_played()

    def update_most_played(self):
        mail = App.get_running_app().current_user
        if not mail:
            return
        best_song, folder_name, total_sec = backend.get_most_played_song(mail)
        if best_song is not None and total_sec > 0:
            tiempo_fmt = backend.format_seconds(total_sec)
            self.top_song_lbl.text = (
                f"MÁS ESCUCHADA: {best_song['name']}\n"
                f"CARPETA: {folder_name}  |  {tiempo_fmt}"
            )
        else:
            self.top_song_lbl.text = "MÁS ESCUCHADA:\nAún sin tiempo registrado"

    def on_search_folder_text(self, instance, value):
        self.refresh_folders()

    def clear_folder_search(self, *args):
        self.search_folder_input.text = ""
        self.refresh_folders()

    def refresh_folders(self):
        self.folders_container.clear_widgets()
        mail = App.get_running_app().current_user
        query = self.search_folder_input.text if hasattr(self, 'search_folder_input') else ""
        folders_list = backend.search_folders(mail, query)

        if len(folders_list) == 0:
            mensaje_vacio = (
                "No se encontraron carpetas con ese nombre."
                if query.strip() != ""
                else "Aún no tienes carpetas. Crea una arriba."
            )
            self.folders_container.add_widget(Label(
                text=mensaje_vacio,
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

                row = BoxLayout(orientation='horizontal', spacing=8, size_hint_y=None, height=46)

                btn_folder = StyledButton(
                    text=f"CARPETA:  {folder_name.upper()}   |   {total_canciones} PISTAS",
                    bg_color=C_VIOLET,
                    hover_color=C_ORANGE,
                    border_color=C_AMBER,
                    size_hint_x=0.68
                )
                btn_folder.bind(on_release=lambda inst, f=folder: self.open_folder(f))

                btn_edit_folder = StyledButton(
                    text="EDITAR",
                    bg_color=C_PLUM_LIGHT,
                    hover_color=C_VIOLET,
                    border_color=C_AMBER,
                    size_hint_x=0.16
                )
                btn_edit_folder.bind(on_release=lambda inst, f=folder, fn=folder_name: self.open_rename_folder_popup(f, fn))

                btn_del_folder = StyledButton(
                    text="BORRAR",
                    bg_color=C_BLACK,
                    hover_color=C_ORANGE,
                    border_color=C_ORANGE,
                    size_hint_x=0.16
                )
                btn_del_folder.bind(on_release=lambda inst, f=folder, fn=folder_name: self.open_delete_folder_popup(f, fn))

                row.add_widget(btn_folder)
                row.add_widget(btn_edit_folder)
                row.add_widget(btn_del_folder)
                self.folders_container.add_widget(row)

    def open_rename_folder_popup(self, folder, current_name):
        content = BoxLayout(orientation='vertical', spacing=12, padding=14)

        name_input = StyledInput(text=current_name, hint_text="Nuevo nombre de la carpeta")
        error_lbl = Label(text="", color=C_ORANGE, font_size='12sp', size_hint_y=None, height=22)

        btns_row = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=44)
        btn_confirm = StyledButton(
            text="GUARDAR",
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

        btns_row.add_widget(btn_confirm)
        btns_row.add_widget(btn_cancel)
        content.add_widget(name_input)
        content.add_widget(error_lbl)
        content.add_widget(btns_row)

        popup = Popup(
            title=f"RENOMBRAR CARPETA: {current_name.upper()}",
            title_color=C_AMBER,
            title_size='15sp',
            separator_color=C_ORANGE,
            background_color=C_PLUM,
            content=content,
            size_hint=(0.65, 0.36)
        )

        def confirm_rename(*_):
            mail = App.get_running_app().current_user
            exito, mensaje = backend.rename_folder(mail, folder, name_input.text.strip())
            if exito:
                popup.dismiss()
                self.refresh_folders()
                self.update_most_played()
            else:
                error_lbl.text = mensaje

        btn_confirm.bind(on_release=confirm_rename)
        btn_cancel.bind(on_release=popup.dismiss)
        popup.open()

    def open_delete_folder_popup(self, folder, folder_name):
        content = BoxLayout(orientation='vertical', spacing=14, padding=16)

        msg_lbl = Label(
            text=f"¿Estás seguro de que deseas eliminar la carpeta '{folder_name}' y todas sus canciones?",
            color=C_AMBER,
            font_size='14sp',
            halign='center',
            valign='middle'
        )
        msg_lbl.bind(size=msg_lbl.setter('text_size'))

        btns_row = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=44)
        btn_confirm = StyledButton(
            text="SÍ, ELIMINAR",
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

        btns_row.add_widget(btn_confirm)
        btns_row.add_widget(btn_cancel)
        content.add_widget(msg_lbl)
        content.add_widget(btns_row)

        popup = Popup(
            title="CONFIRMAR ELIMINACIÓN",
            title_color=C_ORANGE,
            title_size='15sp',
            separator_color=C_ORANGE,
            background_color=C_PLUM,
            content=content,
            size_hint=(0.65, 0.34)
        )

        def confirm_delete(*_):
            mail = App.get_running_app().current_user
            exito, mensaje = backend.delete_folder(mail, folder)
            popup.dismiss()
            if exito:
                self.refresh_folders()
                self.sync_player_state()
                self.update_most_played()

        btn_confirm.bind(on_release=confirm_delete)
        btn_cancel.bind(on_release=popup.dismiss)
        popup.open()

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
class FolderMenuScreen(RichScreen, AudioPlayerMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, self.title_lbl, self.sub_lbl = self.create_panel(
            title_text="CARPETA DE AUDIO",
            subtitle_text="REPRODUCTOR ACTIVO",
            width=660,
            height=475
        )

        # Extraer el panel central creado por create_panel
        center_panel = self.children[0]
        self.remove_widget(center_panel)
        center_panel.size_hint = (None, None)
        center_panel.size = (660, 475)

        # Contenedor principal vertical: Arriba (3 columnas) + Abajo (Dock de reproducción)
        root_layout = BoxLayout(
            orientation='vertical',
            spacing=12,
            size_hint=(None, None),
            size=(975, 615),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )

        top_columns = BoxLayout(
            orientation='horizontal',
            spacing=14,
            size_hint=(1, None),
            height=475
        )

        # 1. BARRA LATERAL IZQUIERDA
        # 1. BARRA LATERAL IZQUIERDA (Navegador rápido minimizado de carpetas)
        left_sidebar = BoxLayout(
            orientation='vertical',
            spacing=8,
            padding=[10, 12, 10, 12],
            size_hint=(None, 1),
            width=190
        )
        with left_sidebar.canvas.before:
            Color(*C_PLUM)
            ls_bg = RoundedRectangle(pos=left_sidebar.pos, size=left_sidebar.size, radius=[14])
            Color(*C_VIOLET)
            ls_line = Line(rounded_rectangle=(left_sidebar.x, left_sidebar.y, left_sidebar.width, left_sidebar.height, 14), width=1.4)

        def update_ls(inst, val):
            ls_bg.pos = inst.pos
            ls_bg.size = inst.size
            ls_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 14)

        left_sidebar.bind(pos=update_ls, size=update_ls)

        left_sidebar.add_widget(Label(
            text="MIS CARPETAS",
            font_size='12sp',
            bold=True,
            color=C_AMBER,
            size_hint_y=None,
            height=22
        ))

        # Buscador minimizado (campo compacto + botón X para limpiar)
        mini_search_row = BoxLayout(orientation='horizontal', spacing=4, size_hint_y=None, height=34)

        self.sidebar_search_input = StyledInput(hint_text="Buscar...")
        self.sidebar_search_input.font_size = '12sp'
        self.sidebar_search_input.bind(text=self.on_sidebar_search_text)

        btn_clear_mini = StyledButton(
            text="X",
            font_size='11sp',
            bg_color=C_PLUM_LIGHT,
            hover_color=C_ORANGE,
            border_color=C_AMBER,
            size_hint_x=None,
            width=30,
            height=34
        )
        btn_clear_mini.bind(on_release=self.clear_sidebar_search)

        mini_search_row.add_widget(self.sidebar_search_input)
        mini_search_row.add_widget(btn_clear_mini)
        left_sidebar.add_widget(mini_search_row)

        # Lista vertical compacta de carpetas
        sidebar_scroll = ScrollView()
        self.sidebar_folders_container = BoxLayout(
            orientation='vertical',
            spacing=6,
            size_hint_y=None,
            padding=[0, 2, 0, 2]
        )
        self.sidebar_folders_container.bind(minimum_height=self.sidebar_folders_container.setter('height'))
        sidebar_scroll.add_widget(self.sidebar_folders_container)
        left_sidebar.add_widget(sidebar_scroll)

        # 2. REORGANIZAR HEADER DEL PANEL CENTRAL CON BOTÓN FLECHA COMPACTO
        header_parent = self.title_lbl.parent
        title_index = header_parent.children.index(self.title_lbl)
        header_parent.remove_widget(self.title_lbl)
        header_parent.remove_widget(self.sub_lbl)

        header_row = BoxLayout(orientation='horizontal', spacing=12, size_hint_y=None, height=52)

        btn_back = StyledButton(
            text="<",
            font_size='20sp',
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_AMBER,
            size_hint=(None, None),
            size=(42, 42),
            pos_hint={'center_y': 0.5}
        )
        btn_back.bind(on_release=lambda *_: self.go_to('index', direction='right'))

        title_col = BoxLayout(orientation='vertical', spacing=2)
        title_col.add_widget(self.title_lbl)
        title_col.add_widget(self.sub_lbl)

        header_row.add_widget(btn_back)
        header_row.add_widget(title_col)
        header_parent.add_widget(header_row, index=title_index - 1)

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

        # 3. OBTENER VOLUMEN DERECHO Y DOCK INFERIOR DESDE AudioPlayerMixin
        right_volume_panel, bottom_player_dock = self.init_player_controls()

        top_columns.add_widget(left_sidebar)
        top_columns.add_widget(center_panel)
        top_columns.add_widget(right_volume_panel)

        root_layout.add_widget(top_columns)
        root_layout.add_widget(bottom_player_dock)
        self.add_widget(root_layout)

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
        self.sidebar_search_input.text = ""
        self.refresh_sidebar_folders()
        self.refresh_songs()
        self.sync_player_state()

    def on_sidebar_search_text(self, instance, value):
        self.refresh_sidebar_folders()

    def clear_sidebar_search(self, *args):
        self.sidebar_search_input.text = ""
        self.refresh_sidebar_folders()

    def switch_sidebar_folder(self, target_folder):
        App.get_running_app().current_folder = target_folder
        folder_name = ""
        for key in target_folder:
            folder_name = key
        self.title_lbl.text = folder_name.upper()
        self.refresh_sidebar_folders()
        self.refresh_songs()

    def refresh_sidebar_folders(self):
        self.sidebar_folders_container.clear_widgets()
        mail = App.get_running_app().current_user
        active_folder = App.get_running_app().current_folder
        query = self.sidebar_search_input.text if hasattr(self, 'sidebar_search_input') else ""
        folders_list = backend.search_folders(mail, query)

        if len(folders_list) == 0:
            self.sidebar_folders_container.add_widget(Label(
                text="Sin resultados",
                color=C_TEXT_MUTED,
                font_size='11sp',
                size_hint_y=None,
                height=32
            ))
            return

        for i in range(len(folders_list)):
            folder = folders_list[i]
            for folder_name in folder:
                total_pistas = len(folder[folder_name])
                is_active = (folder is active_folder)

                # Acorta nombres muy largos para que quepan limpios en 190px
                short_name = folder_name if len(folder_name) <= 13 else folder_name[:11] + ".."

                btn_mini_folder = StyledButton(
                    text=f"{short_name.upper()} ({total_pistas})",
                    font_size='11sp',
                    bg_color=C_VIOLET if is_active else C_BLACK,
                    hover_color=C_ORANGE,
                    border_color=C_AMBER if is_active else C_VIOLET,
                    size_hint_y=None,
                    height=34
                )
                btn_mini_folder.bind(on_release=lambda inst, f=folder: self.switch_sidebar_folder(f))
                self.sidebar_folders_container.add_widget(btn_mini_folder)

    def open_edit_song(self, idx):
        App.get_running_app().current_song_index = idx
        self.go_to('edit_song', direction='left')

    def on_delete_song(self, idx):
        folder = App.get_running_app().current_folder
        exito, mensaje = backend.delete_song(folder, idx)
        self.status_label.color = C_AMBER if exito else C_ORANGE
        self.status_label.text = mensaje
        if exito:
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
            song = songs_list[i]
            row = BoxLayout(orientation='horizontal', spacing=8, size_hint_y=None, height=44)

            btn_song = StyledButton(
                text=f"PISTA #{i + 1} — {song['name']}  [{song['duration']}]",
                bg_color=C_PLUM_LIGHT,
                hover_color=C_VIOLET,
                border_color=C_ORANGE,
                size_hint_x=0.68
            )
            btn_song.bind(on_release=lambda inst, idx=i: self.on_play_song(idx))

            btn_edit = StyledButton(
                text="EDITAR",
                bg_color=C_VIOLET,
                hover_color=C_ORANGE,
                border_color=C_AMBER,
                size_hint_x=0.16
            )
            btn_edit.bind(on_release=lambda inst, idx=i: self.open_edit_song(idx))

            btn_delete = StyledButton(
                text="BORRAR",
                bg_color=C_BLACK,
                hover_color=C_ORANGE,
                border_color=C_ORANGE,
                size_hint_x=0.16
            )
            btn_delete.bind(on_release=lambda inst, idx=i: self.on_delete_song(idx))

            row.add_widget(btn_song)
            row.add_widget(btn_edit)
            row.add_widget(btn_delete)
            self.songs_container.add_widget(row)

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
        exito, mensaje = backend.play_song(folder, selection, on_auto_next=self._update_now_playing_ui)
        self._update_now_playing_ui(exito, mensaje)

class EditSongScreen(RichScreen, AudioPlayerMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        body, self.title_lbl, self.sub_lbl = self.create_panel(
            title_text="EDITAR PISTA",
            subtitle_text="MODIFICAR NOMBRE Y DURACIÓN",
            width=866,
            height=475
        )

        # Extraer el panel central para envolverlo junto al volumen y el dock inferior
        center_panel = self.children[0]
        self.remove_widget(center_panel)
        center_panel.size_hint = (None, None)
        center_panel.size = (866, 475)

        root_layout = BoxLayout(
            orientation='vertical',
            spacing=12,
            size_hint=(None, None),
            size=(975, 615),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )

        top_row = BoxLayout(
            orientation='horizontal',
            spacing=14,
            size_hint=(1, None),
            height=475
        )

        form_box = BoxLayout(orientation='vertical', spacing=12, padding=[14, 14, 14, 14])
        with form_box.canvas.before:
            Color(*C_BLACK)
            fb_bg = RoundedRectangle(pos=form_box.pos, size=form_box.size, radius=[10])
            Color(*C_VIOLET)
            fb_line = Line(rounded_rectangle=(form_box.x, form_box.y, form_box.width, form_box.height, 10), width=1.2)

        def update_fb(inst, val):
            fb_bg.pos = inst.pos
            fb_bg.size = inst.size
            fb_line.rounded_rectangle = (inst.x, inst.y, inst.width, inst.height, 10)

        form_box.bind(pos=update_fb, size=update_fb)

        self.name_input = StyledInput(hint_text="Nombre de la canción")
        self.duration_input = StyledInput(hint_text="Duración (ej. 0:03:55 o 0:15)")

        form_box.add_widget(self.name_input)
        form_box.add_widget(self.duration_input)
        body.add_widget(form_box)

        # Etiqueta independiente para errores de edición (no pisa el Now Playing del dock)
        self.edit_msg_label = Label(
            text="",
            font_size='13sp',
            bold=True,
            color=C_ORANGE,
            size_hint_y=None,
            height=26
        )
        body.add_widget(self.edit_msg_label)

        bottom_row = BoxLayout(orientation='horizontal', spacing=12, size_hint_y=None, height=44)
        btn_save = StyledButton(
            text="GUARDAR CAMBIOS",
            bg_color=C_ORANGE,
            hover_color=C_AMBER,
            border_color=C_AMBER,
            hover_text_color=C_BLACK,
            height=44
        )
        btn_back = StyledButton(
            text="CANCELAR",
            bg_color=C_BLACK,
            hover_color=C_VIOLET,
            border_color=C_VIOLET,
            height=44
        )

        btn_save.bind(on_release=self.on_save_changes)
        btn_back.bind(on_release=lambda *_: self.go_to('folder_menu', direction='right'))

        bottom_row.add_widget(btn_save)
        bottom_row.add_widget(btn_back)
        body.add_widget(bottom_row)

        # Agregar volumen derecho y dock inferior desde AudioPlayerMixin
        right_volume_panel, bottom_player_dock = self.init_player_controls()
        top_row.add_widget(center_panel)
        top_row.add_widget(right_volume_panel)

        root_layout.add_widget(top_row)
        root_layout.add_widget(bottom_player_dock)
        self.add_widget(root_layout)

    def on_pre_enter(self):
        app = App.get_running_app()
        folder = app.current_folder
        idx = app.current_song_index

        songs_list = []
        for key in folder:
            songs_list = folder[key]

        song = songs_list[idx]
        self.sub_lbl.text = f"ARCHIVO: {os.path.basename(song['path'])}"
        self.name_input.text = song['name']
        self.duration_input.text = song['duration']
        self.edit_msg_label.text = ""
        self.sync_player_state()

    def on_save_changes(self, *args):
        app = App.get_running_app()
        exito, mensaje = backend.edit_song(
            app.current_folder,
            app.current_song_index,
            new_name=self.name_input.text.strip(),
            new_duration=self.duration_input.text.strip()
        )
        if exito:
            self.sync_player_state()
            self.go_to('folder_menu', direction='right')
        else:
            self.edit_msg_label.text = mensaje
        
class Application(App):
    current_user = None
    current_folder = None
    current_song_index = None

    def build(self):
        self.title = "Sound Vault"
        Window.clearcolor = C_BLACK

        sm = ScreenManager(transition=SlideTransition())
        sm.add_widget(BootMenuScreen(name='menu'))
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(RegisterScreen(name='register'))
        sm.add_widget(IndexScreen(name='index'))
        sm.add_widget(FolderMenuScreen(name='folder_menu'))
        sm.add_widget(EditSongScreen(name='edit_song'))
        return sm


if __name__ == '__main__':
    Application().run()