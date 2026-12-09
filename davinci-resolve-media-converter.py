#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DaVinci Resolve Medya Dönüştürücü (Adwaita / GTK4 Hafif Sürüm)
"""

import json
import os
import shutil
import subprocess
import sys
import threading
import time

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Gio", "2.0")
from gi.repository import Gdk, Gio, GLib, Gtk

try:
    gi.require_version("Adw", "1")
    from gi.repository import Adw

    HAS_ADW = True
except (ValueError, ImportError):
    Adw = None
    HAS_ADW = False

LANGUAGE_LABELS = {
    "en": "English",
    "tr": "Türkçe",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
}

TRANSLATIONS = {
    "en": {
        "window_title": "DaVinci Resolve Media Converter",
        "drop_title": "Drop Media Files Here",
        "drop_subtitle": "or click to browse (.mp4, .mov, .mkv)",
        "select_files": "Select Video Files",
        "mode_video": "Video + Audio Re-encoded",
        "mode_audio": "Audio Only (Stream Copy)",
        "clear_list": "Clear List",
        "queue_title": "Conversion Queue",
        "empty_queue": "No files added yet",
        "settings_group": "Encoding Settings",
        "video_checkbox": "Re-encode Video",
        "video_subtitle": "Re-encodes the video stream to the selected format",
        "video_codec_label": "Video Format",
        "audio_codec_label": "Audio Format",
        "codec_mpeg4": "MPEG-4 (Default)",
        "codec_dnxhr_lb": "DNxHR LB (Low Size)",
        "codec_dnxhr_hq": "DNxHR HQ (High Quality)",
        "codec_pcm24": "PCM 24-bit (Default)",
        "codec_pcm16": "PCM 16-bit",
        "convert_btn": "Start Conversion",
        "stop_btn": "Stop",
        "lang_tooltip": "Select Language",
        "waiting": "Waiting",
        "converting": "Converting...",
        "completed": "Completed ✅",
        "skipped": "Skipped (Exists)",
        "cancelled": "Cancelled 🛑",
        "error_ffmpeg": "FFmpeg Error",
        "error_prefix": "Error: ",
        "warning": "Warning",
        "info": "Information",
        "ffmpeg_missing": "'ffmpeg' was not found on your system. Please install ffmpeg via your package manager.",
        "clear_running_warning": "Cannot clear the list while conversion is in progress.",
        "add_files_prompt": "Please add at least one media file first.",
        "output_exists_msg": "output files already exist in ./output/ directories:\n\nDo you want to overwrite existing files?",
        "output_exists_title": "Output Files Exist",
        "remove_tooltip": "Remove from list",
        "overwrite_yes": "Overwrite",
        "overwrite_no": "Skip",
        "cancel": "Cancel",
        "ok": "OK",
        "more_files": "\n...and {count} more files.",
    },
    "tr": {
        "window_title": "DaVinci Resolve Medya Dönüştürücü",
        "drop_title": "Medya Dosyalarını Buraya Sürükleyin",
        "drop_subtitle": "veya dosya seçmek için tıklayın (.mp4, .mov, .mkv)",
        "select_files": "Video Dosyaları Seç",
        "mode_video": "Video + Ses Kodlanıyor",
        "mode_audio": "Sadece Ses (Video Kopyalanır)",
        "clear_list": "Listeyi Temizle",
        "queue_title": "Dönüştürme Kuyruğu",
        "empty_queue": "Henüz dosya eklenmedi",
        "settings_group": "Kodlama Ayarları",
        "video_checkbox": "Videoyu da Yeniden Kodla",
        "video_subtitle": "Seçili formata göre video akışını yeniden kodlar",
        "video_codec_label": "Video Formatı",
        "audio_codec_label": "Ses Formatı",
        "codec_mpeg4": "MPEG-4 (Varsayılan)",
        "codec_dnxhr_lb": "DNxHR LB (Düşük Boyut)",
        "codec_dnxhr_hq": "DNxHR HQ (Yüksek Kalite)",
        "codec_pcm24": "PCM 24-bit (Varsayılan)",
        "codec_pcm16": "PCM 16-bit",
        "convert_btn": "Dönüştürmeyi Başlat",
        "stop_btn": "Durdur",
        "lang_tooltip": "Dil Seçin",
        "waiting": "Bekliyor",
        "converting": "Dönüştürülüyor...",
        "completed": "Tamamlandı ✅",
        "skipped": "Atlandı (Mevcut)",
        "cancelled": "İptal Edildi 🛑",
        "error_ffmpeg": "FFmpeg Hatası",
        "error_prefix": "Hata: ",
        "warning": "Uyarı",
        "info": "Bilgi",
        "ffmpeg_missing": "Sistemde 'ffmpeg' bulunamadı. Lütfen paket yöneticinizle ffmpeg kurun.",
        "clear_running_warning": "İşlem devam ederken liste temizlenemez.",
        "add_files_prompt": "Lütfen önce en az bir medya dosyası ekleyin.",
        "output_exists_msg": "adet çıktı dosyası ./output/ dizinlerinde zaten mevcut:\n\nVar olan dosyaların üzerine yazmak istiyor musunuz?",
        "output_exists_title": "Çıktı Dosyaları Mevcut",
        "remove_tooltip": "Listeden kaldır",
        "overwrite_yes": "Üzerine Yaz",
        "overwrite_no": "Atla",
        "cancel": "İptal",
        "ok": "Tamam",
        "more_files": "\n...ve {count} dosya daha.",
    },
    "de": {
        "window_title": "DaVinci Resolve Medienkonverter",
        "drop_title": "Mediendateien hierher ziehen",
        "drop_subtitle": "oder zum Auswählen klicken (.mp4, .mov, .mkv)",
        "select_files": "Videodateien auswählen",
        "mode_video": "Video + Audio neu kodiert",
        "mode_audio": "Nur Audio (Stream-Kopie)",
        "clear_list": "Liste leeren",
        "queue_title": "Warteschlange",
        "empty_queue": "Noch keine Dateien hinzugefügt",
        "settings_group": "Kodierungseinstellungen",
        "video_checkbox": "Video ebenfalls neu kodieren",
        "video_subtitle": "Kodiert den Videostream ins gewählte Format",
        "video_codec_label": "Videoformat",
        "audio_codec_label": "Audioformat",
        "codec_mpeg4": "MPEG-4 (Standard)",
        "codec_dnxhr_lb": "DNxHR LB (Klein)",
        "codec_dnxhr_hq": "DNxHR HQ (Hohe Qualität)",
        "codec_pcm24": "PCM 24-Bit (Standard)",
        "codec_pcm16": "PCM 16-Bit",
        "convert_btn": "Konvertierung starten",
        "stop_btn": "Stoppen",
        "lang_tooltip": "Sprache wählen",
        "waiting": "Wartend",
        "converting": "Konvertiere...",
        "completed": "Abgeschlossen ✅",
        "skipped": "Übersprungen (Vorhanden)",
        "cancelled": "Abgebrochen 🛑",
        "error_ffmpeg": "FFmpeg-Fehler",
        "error_prefix": "Fehler: ",
        "warning": "Warnung",
        "info": "Hinweis",
        "ffmpeg_missing": "'ffmpeg' wurde nicht gefunden. Bitte installieren Sie ffmpeg über Ihre Paketverwaltung.",
        "clear_running_warning": "Die Liste kann während der Konvertierung nicht geleert werden.",
        "add_files_prompt": "Bitte fügen Sie zuerst mindestens eine Mediendatei hinzu.",
        "output_exists_msg": "Ausgabedateien existieren bereits in ./output/-Ordnern:\n\nVorhandene Dateien überschreiben?",
        "output_exists_title": "Ausgabedateien vorhanden",
        "remove_tooltip": "Aus Liste entfernen",
        "overwrite_yes": "Überschreiben",
        "overwrite_no": "Überspringen",
        "cancel": "Abbrechen",
        "ok": "OK",
        "more_files": "\n...und {count} weitere Dateien.",
    },
    "fr": {
        "window_title": "Convertisseur Média DaVinci Resolve",
        "drop_title": "Glissez les fichiers multimédias ici",
        "drop_subtitle": "ou cliquez pour parcourir (.mp4, .mov, .mkv)",
        "select_files": "Sélectionner des vidéos",
        "mode_video": "Vidéo + Audio réencodés",
        "mode_audio": "Audio uniquement (Copie flux)",
        "clear_list": "Vider la liste",
        "queue_title": "File de conversion",
        "empty_queue": "Aucun fichier ajouté",
        "settings_group": "Paramètres d'encodage",
        "video_checkbox": "Réencoder la vidéo",
        "video_subtitle": "Réencode le flux vidéo au format choisi",
        "video_codec_label": "Format vidéo",
        "audio_codec_label": "Format audio",
        "codec_mpeg4": "MPEG-4 (Par défaut)",
        "codec_dnxhr_lb": "DNxHR LB (Taille réduite)",
        "codec_dnxhr_hq": "DNxHR HQ (Haute qualité)",
        "codec_pcm24": "PCM 24 bits (Par défaut)",
        "codec_pcm16": "PCM 16 bits",
        "convert_btn": "Démarrer la conversion",
        "stop_btn": "Arrêter",
        "lang_tooltip": "Choisir la langue",
        "waiting": "En attente",
        "converting": "Conversion...",
        "completed": "Terminé ✅",
        "skipped": "Ignoré (Existant)",
        "cancelled": "Annulé 🛑",
        "error_ffmpeg": "Erreur FFmpeg",
        "error_prefix": "Erreur : ",
        "warning": "Avertissement",
        "info": "Information",
        "ffmpeg_missing": "'ffmpeg' est introuvable. Veuillez installer ffmpeg via votre gestionnaire de paquets.",
        "clear_running_warning": "Impossible de vider la liste pendant la conversion.",
        "add_files_prompt": "Veuillez d'abord ajouter au moins un fichier multimédia.",
        "output_exists_msg": "fichiers de sortie existent déjà dans ./output/ :\n\nVoulez-vous écraser les fichiers existants ?",
        "output_exists_title": "Fichiers de sortie existants",
        "remove_tooltip": "Retirer de la liste",
        "overwrite_yes": "Écraser",
        "overwrite_no": "Ignorer",
        "cancel": "Annuler",
        "ok": "OK",
        "more_files": "\n...et {count} autres fichiers.",
    },
    "es": {
        "window_title": "Convertidor Multimedia DaVinci Resolve",
        "drop_title": "Arrastra los archivos multimedia aquí",
        "drop_subtitle": "o haz clic para seleccionar (.mp4, .mov, .mkv)",
        "select_files": "Seleccionar videos",
        "mode_video": "Video + Audio recodificados",
        "mode_audio": "Solo audio (Copia de flujo)",
        "clear_list": "Limpiar lista",
        "queue_title": "Cola de conversión",
        "empty_queue": "Aún no se han agregado archivos",
        "settings_group": "Ajustes de codificación",
        "video_checkbox": "Recodificar video",
        "video_subtitle": "Recodifica el flujo de video al formato elegido",
        "video_codec_label": "Formato de video",
        "audio_codec_label": "Formato de audio",
        "codec_mpeg4": "MPEG-4 (Predeterminado)",
        "codec_dnxhr_lb": "DNxHR LB (Menor tamaño)",
        "codec_dnxhr_hq": "DNxHR HQ (Alta calidad)",
        "codec_pcm24": "PCM 24 bits (Predeterminado)",
        "codec_pcm16": "PCM 16 bits",
        "convert_btn": "Iniciar conversión",
        "stop_btn": "Detener",
        "lang_tooltip": "Seleccionar idioma",
        "waiting": "Esperando",
        "converting": "Convirtiendo...",
        "completed": "Completado ✅",
        "skipped": "Omitido (Existente)",
        "cancelled": "Cancelado 🛑",
        "error_ffmpeg": "Error de FFmpeg",
        "error_prefix": "Error: ",
        "warning": "Advertencia",
        "info": "Información",
        "ffmpeg_missing": "No se encontró 'ffmpeg'. Instálalo con tu gestor de paquetes.",
        "clear_running_warning": "No se puede limpiar la lista mientras se convierte.",
        "add_files_prompt": "Agrega al menos un archivo multimedia primero.",
        "output_exists_msg": "archivos de salida ya existen en ./output/:\n\n¿Deseas sobrescribir los archivos existentes?",
        "output_exists_title": "Archivos de salida existentes",
        "remove_tooltip": "Quitar de la lista",
        "overwrite_yes": "Sobrescribir",
        "overwrite_no": "Omitir",
        "cancel": "Cancelar",
        "ok": "Aceptar",
        "more_files": "\n...y {count} archivos más.",
    },
}

VALID_EXTS = (".mp4", ".mov", ".mkv")


def get_config_path() -> str:
    app_dir = os.path.join(GLib.get_user_config_dir(), "davinci-resolve-media-converter")
    os.makedirs(app_dir, exist_ok=True)
    return os.path.join(app_dir, "settings.json")


def _normalize_lang_code(raw_locale: str | None) -> str | None:
    if not raw_locale:
        return None
    cleaned = raw_locale.strip().replace("-", "_").split(".")[0].split("@")[0].lower()
    if not cleaned or cleaned in ("c", "posix"):
        return None
    primary = cleaned.split("_")[0]
    if primary in TRANSLATIONS:
        return primary
    return None


def detect_system_language() -> str:
    candidates = []
    for env_key in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        val = os.environ.get(env_key)
        if val:
            for part in val.split(":"):
                candidates.append(part)

    try:
        glib_langs = GLib.get_language_names() or []
        candidates.extend(glib_langs)
    except Exception:
        pass

    for candidate in candidates:
        matched = _normalize_lang_code(candidate)
        if matched:
            return matched

    return "en"


class ConversionWorker(threading.Thread):
    def __init__(
        self,
        file_queue,
        on_progress,
        on_finished,
        convert_video=True,
        video_codec="mpeg4",
        audio_codec="pcm_24",
        overwrite=False,
        lang="en",
    ):
        super().__init__(daemon=True)
        self.file_queue = file_queue
        self.on_progress = on_progress
        self.on_finished = on_finished
        self.convert_video = convert_video
        self.video_codec = video_codec
        self.audio_codec = audio_codec
        self.overwrite = overwrite
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self._cancel_event = threading.Event()
        self.process = None

    def cancel(self):
        self._cancel_event.set()
        proc = self.process
        if proc and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:
                pass

    def _emit_progress(self, idx, file_path, status):
        GLib.idle_add(self.on_progress, idx, file_path, status)

    def _emit_finished(self):
        GLib.idle_add(self.on_finished)

    def run(self):
        for idx, file_path in self.file_queue:
            if self._cancel_event.is_set():
                break

            folder, filename = os.path.split(file_path)
            name, _ = os.path.splitext(filename)

            output_dir = os.path.join(folder, "output")
            os.makedirs(output_dir, exist_ok=True)

            ext = ".mp4" if self.video_codec == "mpeg4" else ".mov"
            output_path = os.path.join(output_dir, f"{name}{ext}")

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0 and not self.overwrite:
                self._emit_progress(idx, file_path, self.t["skipped"])
                continue

            self._emit_progress(idx, file_path, self.t["converting"])

            cmd = ["ffmpeg", "-y", "-i", file_path]
            audio_args = ["-c:a", "pcm_s16le" if self.audio_codec == "pcm_16" else "pcm_s24le"]

            if self.convert_video:
                if self.video_codec == "mpeg4":
                    cmd.extend(["-c:v", "mpeg4", "-q:v", "2", "-pix_fmt", "yuv420p"])
                elif self.video_codec == "dnxhr_hq":
                    cmd.extend(["-c:v", "dnxhd", "-profile:v", "dnxhr_hq", "-pix_fmt", "yuv422p"])
                elif self.video_codec == "dnxhr_lb":
                    cmd.extend(["-c:v", "dnxhd", "-profile:v", "dnxhr_lb", "-pix_fmt", "yuv422p"])
                cmd.extend(audio_args + ["-f", "mp4" if self.video_codec == "mpeg4" else "mov"])
            else:
                cmd.extend(["-c:v", "copy"] + audio_args + ["-f", "mov"])

            cmd.append(output_path)

            try:
                self.process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )

                while self.process.poll() is None:
                    if self._cancel_event.is_set():
                        try:
                            self.process.terminate()
                            self.process.wait(timeout=3)
                        except Exception:
                            try:
                                self.process.kill()
                            except Exception:
                                pass
                        if os.path.exists(output_path):
                            try:
                                os.remove(output_path)
                            except Exception:
                                pass
                        self._emit_progress(idx, file_path, self.t["cancelled"])
                        self._emit_finished()
                        return
                    time.sleep(0.1)

                if self.process.returncode == 0 and os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    self._emit_progress(idx, file_path, self.t["completed"])
                else:
                    if os.path.exists(output_path):
                        try:
                            os.remove(output_path)
                        except Exception:
                            pass
                    _, stderr_data = self.process.communicate()
                    err_msg = stderr_data.splitlines()[-1] if stderr_data else self.t["error_ffmpeg"]
                    self._emit_progress(idx, file_path, f"{self.t['error_prefix']}{err_msg[:35]}")
            except Exception as e:
                if os.path.exists(output_path):
                    try:
                        os.remove(output_path)
                    except Exception:
                        pass
                self._emit_progress(idx, file_path, f"{self.t['error_prefix']}{str(e)[:35]}")
            finally:
                self.process = None

        self._emit_finished()


class FileRowWidget(Gtk.Box):
    def __init__(self, file_path: str, lang: str, on_remove):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.file_path = file_path
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self.on_remove = on_remove
        self.current_status = self.t["waiting"]
        self.is_initial_waiting = True

        self.set_margin_top(8)
        self.set_margin_bottom(8)
        self.set_margin_start(12)
        self.set_margin_end(10)

        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        text_box.set_hexpand(True)

        filename = os.path.basename(file_path)
        self.title_label = Gtk.Label(label=filename)
        self.title_label.set_xalign(0.0)
        self.title_label.set_ellipsize(3)
        self.title_label.add_css_class("heading")

        self.status_label = Gtk.Label(label=f"⏳ {self.current_status}")
        self.status_label.set_xalign(0.0)
        self.status_label.set_ellipsize(3)
        self.status_label.add_css_class("dim-label")
        self.status_label.add_css_class("caption")

        text_box.append(self.title_label)
        text_box.append(self.status_label)

        self.remove_btn = Gtk.Button(icon_name="user-trash-symbolic")
        self.remove_btn.add_css_class("flat")
        self.remove_btn.add_css_class("circular")
        self.remove_btn.set_tooltip_text(self.t["remove_tooltip"])
        self.remove_btn.connect("clicked", lambda _btn: self.on_remove(self.file_path))

        self.append(text_box)
        self.append(self.remove_btn)

    def set_status(self, status_text: str):
        self.is_initial_waiting = False
        self.current_status = status_text
        self.status_label.set_label(status_text)

    def set_remove_enabled(self, enabled: bool):
        self.remove_btn.set_sensitive(enabled)

    def update_language(self, lang: str):
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self.remove_btn.set_tooltip_text(self.t["remove_tooltip"])
        if self.is_initial_waiting:
            self.current_status = self.t["waiting"]
            self.status_label.set_label(f"⏳ {self.current_status}")
        else:
            self.status_label.set_label(self.current_status)


BaseWindow = Adw.ApplicationWindow if HAS_ADW else Gtk.ApplicationWindow


class MainWindow(BaseWindow):
    def __init__(self, app):
        self.settings_data = self._load_settings_file()
        saved_lang = _normalize_lang_code(self.settings_data.get("language"))
        self.lang = saved_lang if saved_lang else detect_system_language()
        self.t = TRANSLATIONS[self.lang]

        super().__init__(application=app, title=self.t["window_title"])
        self.set_default_size(640, 680)

        self.files_list = []
        self.row_map = {}
        self.lang_menu_buttons = {}
        self.worker = None
        self.is_running = False

        self._apply_minimal_css()
        self._build_ui()
        self._setup_drag_and_drop()
        self._apply_saved_options()
        self._refresh_language_menu_selection()

    def _load_settings_file(self) -> dict:
        path = get_config_path()
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
            except Exception:
                pass
        return {}

    def _save_settings(self):
        v_idx = self.video_codec_combo.get_active()
        a_idx = self.audio_codec_combo.get_active()
        payload = {
            "language": self.lang,
            "convert_video": self.video_checkbox.get_active(),
            "video_codec": self.video_codecs[v_idx][1] if 0 <= v_idx < len(self.video_codecs) else "mpeg4",
            "audio_codec": self.audio_codecs[a_idx][1] if 0 <= a_idx < len(self.audio_codecs) else "pcm_24",
        }
        try:
            with open(get_config_path(), "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _apply_minimal_css(self):
        css = b"""
        .drop-card {
            border: 1px dashed alpha(currentColor, 0.28);
            border-radius: 14px;
            padding: 18px;
        }
        .drop-card:hover {
            border-color: @accent_color;
            background-color: alpha(@accent_color, 0.06);
        }
        .mode-pill-video {
            color: #e08600;
            font-weight: 600;
        }
        .mode-pill-audio {
            color: #26a269;
            font-weight: 600;
        }
        .queue-card {
            border-radius: 12px;
        }
        .lang-item-active {
            font-weight: 700;
            color: @accent_color;
        }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        display = Gdk.Display.get_default()
        if display:
            Gtk.StyleContext.add_provider_for_display(
                display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

    def _build_language_menu_button(self) -> Gtk.MenuButton:
        popover = Gtk.Popover()
        menu_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        menu_box.set_margin_top(6)
        menu_box.set_margin_bottom(6)
        menu_box.set_margin_start(6)
        menu_box.set_margin_end(6)

        self.lang_menu_buttons.clear()
        for code, native_name in LANGUAGE_LABELS.items():
            item_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            lbl = Gtk.Label(label=native_name)
            lbl.set_xalign(0.0)
            lbl.set_hexpand(True)

            check_icon = Gtk.Image.new_from_icon_name("object-select-symbolic")
            check_icon.set_visible(code == self.lang)

            item_box.append(lbl)
            item_box.append(check_icon)

            btn = Gtk.Button()
            btn.set_child(item_box)
            btn.add_css_class("flat")
            btn.connect("clicked", lambda _b, lang_code=code, pop=popover: self._on_select_language(lang_code, pop))

            menu_box.append(btn)
            self.lang_menu_buttons[code] = (btn, lbl, check_icon)

        popover.set_child(menu_box)

        menu_btn = Gtk.MenuButton()
        menu_btn.set_icon_name("preferences-desktop-locale-symbolic")
        menu_btn.set_popover(popover)
        menu_btn.add_css_class("flat")
        menu_btn.set_tooltip_text(self.t["lang_tooltip"])
        return menu_btn

    def _refresh_language_menu_selection(self):
        for code, (btn, lbl, check_icon) in self.lang_menu_buttons.items():
            is_selected = code == self.lang
            check_icon.set_visible(is_selected)
            if is_selected:
                lbl.add_css_class("lang-item-active")
            else:
                lbl.remove_css_class("lang-item-active")

    def _build_ui(self):
        outer_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        if HAS_ADW:
            header = Adw.HeaderBar()
            title_widget = Adw.WindowTitle(title=self.t["window_title"], subtitle=self.t["mode_video"])
            header.set_title_widget(title_widget)
            self.header_title_widget = title_widget
            self.mode_badge_label = None
        else:
            header = Gtk.HeaderBar()
            header.set_show_title_buttons(True)
            title_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            self.win_title_lbl = Gtk.Label(label=self.t["window_title"])
            self.win_title_lbl.add_css_class("title")
            self.mode_badge_label = Gtk.Label(label=self.t["mode_video"])
            self.mode_badge_label.add_css_class("subtitle")
            self.mode_badge_label.add_css_class("mode-pill-video")
            title_box.append(self.win_title_lbl)
            title_box.append(self.mode_badge_label)
            header.set_title_widget(title_box)
            self.header_title_widget = None

        self.lang_menu_btn = self._build_language_menu_button()
        header.pack_end(self.lang_menu_btn)

        outer_box.append(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        content.set_margin_top(16)
        content.set_margin_bottom(16)
        content.set_margin_start(18)
        content.set_margin_end(18)
        content.set_vexpand(True)

        # Sürükle-bırak / Dosya Seçme Kartı
        self.drop_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.drop_box.set_halign(Gtk.Align.FILL)
        self.drop_box.set_valign(Gtk.Align.CENTER)
        self.drop_box.add_css_class("drop-card")
        self.drop_box.add_css_class("card")

        icon_img = Gtk.Image.new_from_icon_name("folder-videos-symbolic")
        icon_img.set_pixel_size(32)
        icon_img.add_css_class("dim-label")

        self.drop_title_lbl = Gtk.Label(label=self.t["drop_title"])
        self.drop_title_lbl.add_css_class("title-4")

        self.drop_sub_lbl = Gtk.Label(label=self.t["drop_subtitle"])
        self.drop_sub_lbl.add_css_class("dim-label")
        self.drop_sub_lbl.add_css_class("caption")

        self.drop_box.append(icon_img)
        self.drop_box.append(self.drop_title_lbl)
        self.drop_box.append(self.drop_sub_lbl)

        click_gesture = Gtk.GestureClick()
        click_gesture.connect("released", self._on_drop_area_clicked)
        self.drop_box.add_controller(click_gesture)
        content.append(self.drop_box)

        # Kodlama Ayarları Kartı
        settings_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        settings_card.add_css_class("card")
        settings_card.set_margin_top(2)

        settings_inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        settings_inner.set_margin_top(12)
        settings_inner.set_margin_bottom(12)
        settings_inner.set_margin_start(14)
        settings_inner.set_margin_end(14)

        self.settings_group_lbl = Gtk.Label(label=self.t["settings_group"])
        self.settings_group_lbl.set_xalign(0.0)
        self.settings_group_lbl.add_css_class("heading")
        settings_inner.append(self.settings_group_lbl)

        row_video = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        video_left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        video_left.set_hexpand(True)

        self.video_checkbox = Gtk.CheckButton(label=self.t["video_checkbox"])
        self.video_checkbox.set_active(True)
        self.video_checkbox.connect("toggled", self._on_video_toggled)

        self.video_sub_lbl = Gtk.Label(label=self.t["video_subtitle"])
        self.video_sub_lbl.set_xalign(0.0)
        self.video_sub_lbl.set_margin_start(24)
        self.video_sub_lbl.add_css_class("caption")
        self.video_sub_lbl.add_css_class("dim-label")

        video_left.append(self.video_checkbox)
        video_left.append(self.video_sub_lbl)

        self.video_codecs = [
            ("codec_mpeg4", "mpeg4"),
            ("codec_dnxhr_lb", "dnxhr_lb"),
            ("codec_dnxhr_hq", "dnxhr_hq"),
        ]
        self.video_codec_combo = Gtk.ComboBoxText()
        for key, _ in self.video_codecs:
            self.video_codec_combo.append_text(self.t[key])
        self.video_codec_combo.set_active(0)
        self.video_codec_combo.connect("changed", self._on_option_changed)

        row_video.append(video_left)
        row_video.append(self.video_codec_combo)
        settings_inner.append(row_video)

        settings_inner.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        row_audio = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.audio_codec_label = Gtk.Label(label=self.t["audio_codec_label"])
        self.audio_codec_label.set_xalign(0.0)
        self.audio_codec_label.set_hexpand(True)

        self.audio_codecs = [
            ("codec_pcm24", "pcm_24"),
            ("codec_pcm16", "pcm_16"),
        ]
        self.audio_codec_combo = Gtk.ComboBoxText()
        for key, _ in self.audio_codecs:
            self.audio_codec_combo.append_text(self.t[key])
        self.audio_codec_combo.set_active(0)
        self.audio_codec_combo.connect("changed", self._on_option_changed)

        row_audio.append(self.audio_codec_label)
        row_audio.append(self.audio_codec_combo)
        settings_inner.append(row_audio)

        settings_card.append(settings_inner)
        content.append(settings_card)

        # Kuyruk başlığı + Listeyi Temizle
        queue_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.queue_title_lbl = Gtk.Label(label=self.t["queue_title"])
        self.queue_title_lbl.set_xalign(0.0)
        self.queue_title_lbl.set_hexpand(True)
        self.queue_title_lbl.add_css_class("heading")

        self.clear_btn = Gtk.Button(label=self.t["clear_list"])
        self.clear_btn.add_css_class("flat")
        self.clear_btn.connect("clicked", self._on_clear_list)

        queue_header.append(self.queue_title_lbl)
        queue_header.append(self.clear_btn)
        content.append(queue_header)

        # Dosya kuyruğu kartı
        queue_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        queue_card.add_css_class("card")
        queue_card.add_css_class("queue-card")
        queue_card.set_vexpand(True)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.list_box = Gtk.ListBox()
        self.list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        self.list_box.add_css_class("boxed-list")

        self.empty_label = Gtk.Label(label=self.t["empty_queue"])
        self.empty_label.add_css_class("dim-label")
        self.empty_label.set_margin_top(28)
        self.empty_label.set_margin_bottom(28)
        self.list_box.set_placeholder(self.empty_label)

        scrolled.set_child(self.list_box)
        queue_card.append(scrolled)
        content.append(queue_card)

        # İlerleme çubuğu
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        self.progress_bar.set_fraction(0.0)
        self.progress_bar.set_text("0%")
        content.append(self.progress_bar)

        # Alt aksiyon butonları
        action_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        self.convert_btn = Gtk.Button(label=self.t["convert_btn"])
        self.convert_btn.set_hexpand(True)
        self.convert_btn.add_css_class("suggested-action")
        self.convert_btn.add_css_class("pill")
        self.convert_btn.connect("clicked", self._on_start_conversion)

        self.stop_btn = Gtk.Button(label=self.t["stop_btn"])
        self.stop_btn.set_sensitive(False)
        self.stop_btn.add_css_class("destructive-action")
        self.stop_btn.add_css_class("pill")
        self.stop_btn.connect("clicked", self._on_stop_conversion)

        action_box.append(self.convert_btn)
        action_box.append(self.stop_btn)
        content.append(action_box)

        outer_box.append(content)

        if HAS_ADW:
            self.set_content(outer_box)
        else:
            self.set_child(outer_box)

    def _setup_drag_and_drop(self):
        drop_target = Gtk.DropTarget.new(Gdk.FileList, Gdk.DragAction.COPY)
        drop_target.connect("drop", self._on_drop_files)
        self.add_controller(drop_target)

    def _apply_saved_options(self):
        convert_video = bool(self.settings_data.get("convert_video", True))
        saved_v_codec = self.settings_data.get("video_codec", "mpeg4")
        saved_a_codec = self.settings_data.get("audio_codec", "pcm_24")

        self.video_checkbox.set_active(convert_video)
        self.video_codec_combo.set_active(
            next((i for i, (_, code) in enumerate(self.video_codecs) if code == saved_v_codec), 0)
        )
        self.audio_codec_combo.set_active(
            next((i for i, (_, code) in enumerate(self.audio_codecs) if code == saved_a_codec), 0)
        )
        self._update_mode_ui(convert_video)

    def _update_mode_ui(self, video_enabled: bool):
        self.video_codec_combo.set_sensitive(video_enabled and not self.is_running)
        mode_text = self.t["mode_video"] if video_enabled else self.t["mode_audio"]
        if self.header_title_widget is not None:
            self.header_title_widget.set_subtitle(mode_text)
        if self.mode_badge_label is not None:
            self.mode_badge_label.set_label(mode_text)
            self.mode_badge_label.remove_css_class("mode-pill-video")
            self.mode_badge_label.remove_css_class("mode-pill-audio")
            self.mode_badge_label.add_css_class("mode-pill-video" if video_enabled else "mode-pill-audio")

    def _update_queue_count(self):
        count = len(self.files_list)
        if count > 0:
            self.queue_title_lbl.set_label(f"{self.t['queue_title']} ({count})")
        else:
            self.queue_title_lbl.set_label(self.t["queue_title"])

    def _on_video_toggled(self, check_btn):
        self._update_mode_ui(check_btn.get_active())
        self._save_settings()

    def _on_option_changed(self, _combo):
        self._save_settings()

    def _on_select_language(self, lang_code: str, popover: Gtk.Popover):
        popover.popdown()
        if lang_code not in TRANSLATIONS or lang_code == self.lang:
            return
        self.lang = lang_code
        self.t = TRANSLATIONS[self.lang]
        self._save_settings()
        self._retranslate_ui()
        self._refresh_language_menu_selection()

    def _retranslate_ui(self):
        self.set_title(self.t["window_title"])
        if self.header_title_widget is not None:
            self.header_title_widget.set_title(self.t["window_title"])
        if hasattr(self, "win_title_lbl"):
            self.win_title_lbl.set_label(self.t["window_title"])

        self.lang_menu_btn.set_tooltip_text(self.t["lang_tooltip"])
        self.drop_title_lbl.set_label(self.t["drop_title"])
        self.drop_sub_lbl.set_label(self.t["drop_subtitle"])
        self.settings_group_lbl.set_label(self.t["settings_group"])
        self.video_checkbox.set_label(self.t["video_checkbox"])
        self.video_sub_lbl.set_label(self.t["video_subtitle"])
        self.audio_codec_label.set_label(self.t["audio_codec_label"])
        self.clear_btn.set_label(self.t["clear_list"])
        self.empty_label.set_label(self.t["empty_queue"])
        self.convert_btn.set_label(self.t["convert_btn"])
        self.stop_btn.set_label(self.t["stop_btn"])

        v_active = self.video_codec_combo.get_active()
        self.video_codec_combo.remove_all()
        for key, _ in self.video_codecs:
            self.video_codec_combo.append_text(self.t[key])
        if v_active >= 0:
            self.video_codec_combo.set_active(v_active)

        a_active = self.audio_codec_combo.get_active()
        self.audio_codec_combo.remove_all()
        for key, _ in self.audio_codecs:
            self.audio_codec_combo.append_text(self.t[key])
        if a_active >= 0:
            self.audio_codec_combo.set_active(a_active)

        self._update_mode_ui(self.video_checkbox.get_active())
        self._update_queue_count()
        for row_widget in self.row_map.values():
            row_widget.update_language(self.lang)

    def _on_drop_area_clicked(self, _gesture, _n_press, _x, _y):
        if self.is_running:
            return
        dialog = Gtk.FileDialog()
        dialog.set_title(self.t["select_files"])
        dialog.set_initial_folder(Gio.File.new_for_path(os.path.expanduser("~")))

        media_filter = Gtk.FileFilter()
        media_filter.set_name("Video Files (*.mp4, *.mov, *.mkv)")
        for pattern in ("*.mp4", "*.mov", "*.mkv", "*.MP4", "*.MOV", "*.MKV"):
            media_filter.add_pattern(pattern)

        all_filter = Gtk.FileFilter()
        all_filter.set_name("All Files")
        all_filter.add_pattern("*")

        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(media_filter)
        filters.append(all_filter)
        dialog.set_filters(filters)
        dialog.set_default_filter(media_filter)

        dialog.open_multiple(self, None, self._on_file_dialog_done)

    def _on_file_dialog_done(self, dialog, result):
        try:
            gfiles = dialog.open_multiple_finish(result)
        except GLib.Error:
            return
        paths = [
            gfiles.get_item(i).get_path()
            for i in range(gfiles.get_n_items())
            if gfiles.get_item(i).get_path() and os.path.isfile(gfiles.get_item(i).get_path())
        ]
        if paths:
            self._add_files(paths)

    def _on_drop_files(self, _drop_target, value, _x, _y):
        if self.is_running:
            return False
        collected = []
        gfiles = value.get_files() if hasattr(value, "get_files") else []
        for gfile in gfiles:
            path = gfile.get_path()
            if not path:
                continue
            if os.path.isfile(path) and path.lower().endswith(VALID_EXTS):
                collected.append(path)
            elif os.path.isdir(path):
                for root, _, filenames in os.walk(path):
                    for fname in filenames:
                        if fname.lower().endswith(VALID_EXTS):
                            collected.append(os.path.join(root, fname))
        if collected:
            self._add_files(collected)
            return True
        return False

    def _add_files(self, paths):
        added = False
        for path in paths:
            if path not in self.files_list:
                self.files_list.append(path)
                row_widget = FileRowWidget(path, self.lang, self._remove_file)
                self.list_box.append(row_widget)
                self.row_map[path] = row_widget
                added = True
        if added:
            self._update_queue_count()

    def _remove_file(self, file_path: str):
        if self.is_running:
            return
        row_widget = self.row_map.pop(file_path, None)
        if row_widget is not None:
            self.list_box.remove(row_widget)
        if file_path in self.files_list:
            self.files_list.remove(file_path)
        self._update_queue_count()

    def _on_clear_list(self, _btn):
        if self.is_running:
            self._show_message(self.t["warning"], self.t["clear_running_warning"])
            return
        self.files_list.clear()
        self.row_map.clear()
        while True:
            child = self.list_box.get_first_child()
            if child is None:
                break
            self.list_box.remove(child)
        self._update_queue_count()
        self.progress_bar.set_fraction(0.0)
        self.progress_bar.set_text("0%")

    def _show_message(self, title: str, message: str):
        dialog = Gtk.AlertDialog(message=title)
        dialog.set_detail(message)
        dialog.set_buttons([self.t["ok"]])
        dialog.show(self)

    def _on_start_conversion(self, _btn):
        if self.is_running:
            return
        if not shutil.which("ffmpeg"):
            self._show_message(self.t["warning"], self.t["ffmpeg_missing"])
            return
        if not self.files_list:
            self._show_message(self.t["info"], self.t["add_files_prompt"])
            return

        convert_video = self.video_checkbox.get_active()
        v_idx = self.video_codec_combo.get_active()
        a_idx = self.audio_codec_combo.get_active()
        video_codec = self.video_codecs[v_idx][1] if 0 <= v_idx < len(self.video_codecs) else "mpeg4"
        audio_codec = self.audio_codecs[a_idx][1] if 0 <= a_idx < len(self.audio_codecs) else "pcm_24"
        ext = ".mp4" if video_codec == "mpeg4" else ".mov"

        existing_files = []
        for path in self.files_list:
            folder, filename = os.path.split(path)
            name, _ = os.path.splitext(filename)
            out_p = os.path.join(folder, "output", f"{name}{ext}")
            if os.path.exists(out_p) and os.path.getsize(out_p) > 0:
                existing_files.append(f"./output/{name}{ext}")

        if existing_files:
            msg = f"{len(existing_files)} {self.t['output_exists_msg']}\n\n" + "\n".join(existing_files[:5])
            if len(existing_files) > 5:
                msg += self.t["more_files"].format(count=len(existing_files) - 5)

            dialog = Gtk.AlertDialog(message=self.t["output_exists_title"])
            dialog.set_detail(msg)
            dialog.set_buttons([self.t["overwrite_yes"], self.t["overwrite_no"], self.t["cancel"]])
            dialog.set_cancel_button(2)
            dialog.set_default_button(1)
            dialog.choose(
                self,
                None,
                self._on_overwrite_choice_done,
                (convert_video, video_codec, audio_codec),
            )
            return

        self._launch_worker(convert_video, video_codec, audio_codec, overwrite=False)

    def _on_overwrite_choice_done(self, dialog, result, params):
        try:
            choice = dialog.choose_finish(result)
        except GLib.Error:
            return
        if choice == 2:
            return
        convert_video, video_codec, audio_codec = params
        self._launch_worker(convert_video, video_codec, audio_codec, overwrite=(choice == 0))

    def _launch_worker(self, convert_video, video_codec, audio_codec, overwrite):
        self.is_running = True
        for row_widget in self.row_map.values():
            row_widget.set_remove_enabled(False)

        self.convert_btn.set_sensitive(False)
        self.stop_btn.set_sensitive(True)
        self.clear_btn.set_sensitive(False)
        self.lang_menu_btn.set_sensitive(False)
        self.drop_box.set_sensitive(False)
        self.video_checkbox.set_sensitive(False)
        self.video_codec_combo.set_sensitive(False)
        self.audio_codec_combo.set_sensitive(False)

        self.progress_bar.set_fraction(0.0)
        self.progress_bar.set_text("0%")

        self.worker = ConversionWorker(
            file_queue=list(enumerate(self.files_list)),
            on_progress=self._on_worker_progress,
            on_finished=self._on_worker_finished,
            convert_video=convert_video,
            video_codec=video_codec,
            audio_codec=audio_codec,
            overwrite=overwrite,
            lang=self.lang,
        )
        self.worker.start()

    def _on_stop_conversion(self, _btn):
        if self.worker and self.worker.is_alive():
            self.stop_btn.set_sensitive(False)
            self.worker.cancel()

    def _on_worker_progress(self, idx: int, file_path: str, status: str):
        row_widget = self.row_map.get(file_path)
        if row_widget is not None:
            row_widget.set_status(status)
            self.list_box.scroll_to(row_widget, Gtk.ListScrollFlags.NONE, None)

        total = max(1, len(self.files_list))
        fraction = min(total, idx + 1) / total
        self.progress_bar.set_fraction(fraction)
        self.progress_bar.set_text(f"{int(round(fraction * 100))}%")

    def _on_worker_finished(self):
        self.is_running = False
        self.worker = None

        for row_widget in self.row_map.values():
            row_widget.set_remove_enabled(True)

        self.convert_btn.set_sensitive(True)
        self.stop_btn.set_sensitive(False)
        self.clear_btn.set_sensitive(True)
        self.lang_menu_btn.set_sensitive(True)
        self.drop_box.set_sensitive(True)
        self.video_checkbox.set_sensitive(True)
        self.audio_codec_combo.set_sensitive(True)
        self._update_mode_ui(self.video_checkbox.get_active())


def create_app():
    if HAS_ADW:
        class AdwMediaConverterApp(Adw.Application):
            def __init__(self):
                super().__init__(
                    application_id="org.davinci.mediaconverter",
                    flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
                )

            def do_activate(self):
                win = self.get_active_window()
                if win is None:
                    win = MainWindow(self)
                win.present()

        return AdwMediaConverterApp()

    class GtkMediaConverterApp(Gtk.Application):
        def __init__(self):
            super().__init__(
                application_id="org.davinci.mediaconverter",
                flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
            )

        def do_activate(self):
            win = self.get_active_window()
            if win is None:
                win = MainWindow(self)
            win.present()

    return GtkMediaConverterApp()


def main():
    app = create_app()
    sys.exit(app.run(sys.argv))


if __name__ == "__main__":
    main()
