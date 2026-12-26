#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Media Converter for Resolve
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time

from PyQt6.QtCore import (
    QLocale,
    QMimeData,
    QPointF,
    QStandardPaths,
    QTimer,
    Qt,
    QThread,
    QUrl,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QAction,
    QActionGroup,
    QDrag,
    QDragEnterEvent,
    QDropEvent,
    QColor,
    QIcon,
    QPainter,
    QPalette,
    QPen,
    QPixmap,
    QPolygonF,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QLineEdit,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

LANGUAGE_LABELS = {
    "en": "English",
    "tr": "Türkçe",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "pt": "Português (Brasil)",
    "it": "Italiano",
    "pl": "Polski",
    "ru": "Русский",
    "uk": "Українська",
    "zh": "简体中文",
    "ja": "日本語",
    "ko": "한국어",
}

TRANSLATIONS = {
    "en": {
        "window_title": "Media Converter for Resolve",
        "drop_title": "Drop Media Files Here",
        "drop_subtitle": "or click to browse (.mp4, .mov, .mkv)",
        "select_files": "Select Video Files",
        "mode_video": "Video + Audio Re-encoded",
        "mode_audio": "Audio Only",
        "clear_list": "Clear List",
        "queue_title": "Conversion Queue",
        "empty_queue": "No files added yet",
        "settings_group": "Encoding Settings",
        "video_checkbox": "Re-encode Video",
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
        "theme_tooltip_dark": "Switch to Light Theme",
        "theme_tooltip_light": "Switch to Dark Theme",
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
        "output_exists_msg": "output files already exist:\n\nDo you want to overwrite existing files?",
        "output_exists_title": "Output Files Exist",
        "remove_tooltip": "Remove from list",
        "drag_tooltip": "Drag to DaVinci Resolve",
        "overwrite_yes": "Overwrite",
        "overwrite_no": "Skip",
        "cancel": "Cancel",
        "ok": "OK",
        "more_files": "\n...and {count} more files.",
        "output_group": "Output Folder",
        "output_mode_default": "./output/ (Default)",
        "output_mode_same": "Same folder (_converted)",
        "output_mode_custom": "Custom folder...",
        "output_browse": "Browse...",
        "output_choose_title": "Select Output Folder",
        "output_no_folder": "No folder selected",
    },
    "tr": {
        "window_title": "Resolve için Medya Dönüştürücü",
        "drop_title": "Medya Dosyalarını Buraya Sürükleyin",
        "drop_subtitle": "veya dosya seçmek için tıklayın (.mp4, .mov, .mkv)",
        "select_files": "Video Dosyaları Seç",
        "mode_video": "Video + Ses Kodlanıyor",
        "mode_audio": "Sadece Ses",
        "clear_list": "Listeyi Temizle",
        "queue_title": "Dönüştürme Kuyruğu",
        "empty_queue": "Henüz dosya eklenmedi",
        "settings_group": "Kodlama Ayarları",
        "video_checkbox": "Videoyu da Yeniden Kodla",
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
        "theme_tooltip_dark": "Açık Temaya Geç",
        "theme_tooltip_light": "Koyu Temaya Geç",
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
        "output_exists_msg": "adet çıktı dosyası zaten mevcut:\n\nVar olan dosyaların üzerine yazmak istiyor musunuz?",
        "output_exists_title": "Çıktı Dosyaları Mevcut",
        "remove_tooltip": "Listeden kaldır",
        "drag_tooltip": "DaVinci Resolve'a sürükle",
        "overwrite_yes": "Üzerine Yaz",
        "overwrite_no": "Atla",
        "cancel": "İptal",
        "ok": "Tamam",
        "more_files": "\n...ve {count} dosya daha.",
        "output_group": "Çıktı Klasörü",
        "output_mode_default": "./output/ (Varsayılan)",
        "output_mode_same": "Aynı klasör (_converted)",
        "output_mode_custom": "Özel klasör...",
        "output_browse": "Gözat...",
        "output_choose_title": "Çıktı Klasörü Seçin",
        "output_no_folder": "Klasör seçilmedi",
    },
    "de": {
        "window_title": "Medienkonverter für Resolve",
        "drop_title": "Mediendateien hierher ziehen",
        "drop_subtitle": "oder zum Auswählen klicken (.mp4, .mov, .mkv)",
        "select_files": "Videodateien auswählen",
        "mode_video": "Video + Audio neu kodiert",
        "mode_audio": "Nur Audio",
        "clear_list": "Liste leeren",
        "queue_title": "Warteschlange",
        "empty_queue": "Noch keine Dateien hinzugefügt",
        "settings_group": "Kodierungseinstellungen",
        "video_checkbox": "Video ebenfalls neu kodieren",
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
        "theme_tooltip_dark": "Zum hellen Design wechseln",
        "theme_tooltip_light": "Zum dunklen Design wechseln",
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
        "output_exists_msg": "Ausgabedateien existieren bereits:\n\nVorhandene Dateien überschreiben?",
        "output_exists_title": "Ausgabedateien vorhanden",
        "remove_tooltip": "Aus Liste entfernen",
        "drag_tooltip": "Zu DaVinci Resolve ziehen",
        "overwrite_yes": "Überschreiben",
        "overwrite_no": "Überspringen",
        "cancel": "Abbrechen",
        "ok": "OK",
        "more_files": "\n...und {count} weitere Dateien.",
        "output_group": "Ausgabeordner",
        "output_mode_default": "./output/ (Standard)",
        "output_mode_same": "Gleicher Ordner (_converted)",
        "output_mode_custom": "Benutzerdefinierter Ordner...",
        "output_browse": "Durchsuchen...",
        "output_choose_title": "Ausgabeordner auswählen",
        "output_no_folder": "Kein Ordner ausgewählt",
    },
    "fr": {
        "window_title": "Convertisseur Média pour Resolve",
        "drop_title": "Glissez les fichiers multimédias ici",
        "drop_subtitle": "ou cliquez pour parcourir (.mp4, .mov, .mkv)",
        "select_files": "Sélectionner des vidéos",
        "mode_video": "Vidéo + Audio réencodés",
        "mode_audio": "Audio uniquement",
        "clear_list": "Vider la liste",
        "queue_title": "File de conversion",
        "empty_queue": "Aucun fichier ajouté",
        "settings_group": "Paramètres d'encodage",
        "video_checkbox": "Réencoder la vidéo",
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
        "theme_tooltip_dark": "Passer au thème clair",
        "theme_tooltip_light": "Passer au thème sombre",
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
        "output_exists_msg": "fichiers de sortie existent déjà :\n\nVoulez-vous écraser les fichiers existants ?",
        "output_exists_title": "Fichiers de sortie existants",
        "remove_tooltip": "Retirer de la liste",
        "drag_tooltip": "Glisser vers DaVinci Resolve",
        "overwrite_yes": "Écraser",
        "overwrite_no": "Ignorer",
        "cancel": "Annuler",
        "ok": "OK",
        "more_files": "\n...et {count} autres fichiers.",
        "output_group": "Dossier de sortie",
        "output_mode_default": "./output/ (Par défaut)",
        "output_mode_same": "Même dossier (_converted)",
        "output_mode_custom": "Dossier personnalisé...",
        "output_browse": "Parcourir...",
        "output_choose_title": "Sélectionner le dossier de sortie",
        "output_no_folder": "Aucun dossier sélectionné",
    },
    "es": {
        "window_title": "Convertidor Multimedia para Resolve",
        "drop_title": "Arrastra los archivos multimedia aquí",
        "drop_subtitle": "o haz clic para seleccionar (.mp4, .mov, .mkv)",
        "select_files": "Seleccionar videos",
        "mode_video": "Video + Audio recodificados",
        "mode_audio": "Solo audio",
        "clear_list": "Limpiar lista",
        "queue_title": "Cola de conversión",
        "empty_queue": "Aún no se han agregado archivos",
        "settings_group": "Ajustes de codificación",
        "video_checkbox": "Recodificar video",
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
        "theme_tooltip_dark": "Cambiar a tema claro",
        "theme_tooltip_light": "Cambiar a tema oscuro",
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
        "output_exists_msg": "archivos de salida ya existen:\n\n¿Deseas sobrescribir los archivos existentes?",
        "output_exists_title": "Archivos de salida existentes",
        "remove_tooltip": "Quitar de la lista",
        "drag_tooltip": "Arrastrar a DaVinci Resolve",
        "overwrite_yes": "Sobrescribir",
        "overwrite_no": "Omitir",
        "cancel": "Cancelar",
        "ok": "Aceptar",
        "more_files": "\n...y {count} archivos más.",
        "output_group": "Carpeta de salida",
        "output_mode_default": "./output/ (Predeterminada)",
        "output_mode_same": "Misma carpeta (_converted)",
        "output_mode_custom": "Carpeta personalizada...",
        "output_browse": "Examinar...",
        "output_choose_title": "Seleccionar carpeta de salida",
        "output_no_folder": "No se ha seleccionado ninguna carpeta",
    },
    "pt": {
        "window_title": "Conversor de Mídia para Resolve",
        "drop_title": "Arraste os arquivos de mídia aqui",
        "drop_subtitle": "ou clique para selecionar (.mp4, .mov, .mkv)",
        "select_files": "Selecionar Vídeos",
        "mode_video": "Vídeo + Áudio Recodificados",
        "mode_audio": "Apenas Áudio",
        "clear_list": "Limpar Lista",
        "queue_title": "Fila de Conversão",
        "empty_queue": "Nenhum arquivo adicionado ainda",
        "settings_group": "Configurações de Codificação",
        "video_checkbox": "Recodificar Vídeo",
        "video_codec_label": "Formato de Vídeo",
        "audio_codec_label": "Formato de Áudio",
        "codec_mpeg4": "MPEG-4 (Padrão)",
        "codec_dnxhr_lb": "DNxHR LB (Tamanho Reduzido)",
        "codec_dnxhr_hq": "DNxHR HQ (Alta Qualidade)",
        "codec_pcm24": "PCM 24 bits (Padrão)",
        "codec_pcm16": "PCM 16 bits",
        "convert_btn": "Iniciar Conversão",
        "stop_btn": "Parar",
        "lang_tooltip": "Selecionar Idioma",
        "theme_tooltip_dark": "Mudar para tema claro",
        "theme_tooltip_light": "Mudar para tema escuro",
        "waiting": "Aguardando",
        "converting": "Convertendo...",
        "completed": "Concluído ✅",
        "skipped": "Ignorado (Já Existe)",
        "cancelled": "Cancelado 🛑",
        "error_ffmpeg": "Erro no FFmpeg",
        "error_prefix": "Erro: ",
        "warning": "Aviso",
        "info": "Informação",
        "ffmpeg_missing": "'ffmpeg' não foi encontrado no sistema. Instale-o pelo gerenciador de pacotes.",
        "clear_running_warning": "Não é possível limpar a lista durante a conversão.",
        "add_files_prompt": "Adicione pelo menos um arquivo de mídia primeiro.",
        "output_exists_msg": "arquivos de saída já existem:\n\nDeseja sobrescrever os arquivos existentes?",
        "output_exists_title": "Arquivos de Saída Existentes",
        "remove_tooltip": "Remover da lista",
        "drag_tooltip": "Arrastar para DaVinci Resolve",
        "overwrite_yes": "Sobrescrever",
        "overwrite_no": "Pular",
        "cancel": "Cancelar",
        "ok": "OK",
        "more_files": "\n...e mais {count} arquivos.",
        "output_group": "Pasta de Saída",
        "output_mode_default": "./output/ (Padrão)",
        "output_mode_same": "Mesma pasta (_converted)",
        "output_mode_custom": "Pasta personalizada...",
        "output_browse": "Procurar...",
        "output_choose_title": "Selecionar Pasta de Saída",
        "output_no_folder": "Nenhuma pasta selecionada",
    },
    "it": {
        "window_title": "Convertitore Media per Resolve",
        "drop_title": "Trascina qui i file multimediali",
        "drop_subtitle": "oppure clicca per sfogliare (.mp4, .mov, .mkv)",
        "select_files": "Seleziona file video",
        "mode_video": "Video + Audio ricodificati",
        "mode_audio": "Solo audio",
        "clear_list": "Svuota elenco",
        "queue_title": "Coda di conversione",
        "empty_queue": "Nessun file aggiunto",
        "settings_group": "Impostazioni di codifica",
        "video_checkbox": "Ricodifica video",
        "video_codec_label": "Formato video",
        "audio_codec_label": "Formato audio",
        "codec_mpeg4": "MPEG-4 (Predefinito)",
        "codec_dnxhr_lb": "DNxHR LB (Dimensione ridotta)",
        "codec_dnxhr_hq": "DNxHR HQ (Alta qualità)",
        "codec_pcm24": "PCM 24 bit (Predefinito)",
        "codec_pcm16": "PCM 16 bit",
        "convert_btn": "Avvia conversione",
        "stop_btn": "Ferma",
        "lang_tooltip": "Seleziona lingua",
        "theme_tooltip_dark": "Passa al tema chiaro",
        "theme_tooltip_light": "Passa al tema scuro",
        "waiting": "In attesa",
        "converting": "Conversione...",
        "completed": "Completato ✅",
        "skipped": "Saltato (Esistente)",
        "cancelled": "Annullato 🛑",
        "error_ffmpeg": "Errore FFmpeg",
        "error_prefix": "Errore: ",
        "warning": "Avviso",
        "info": "Informazione",
        "ffmpeg_missing": "'ffmpeg' non trovato sul sistema. Installalo tramite il gestore pacchetti.",
        "clear_running_warning": "Impossibile svuotare l'elenco durante la conversione.",
        "add_files_prompt": "Aggiungi prima almeno un file multimediale.",
        "output_exists_msg": "file di output esistono già:\n\nVuoi sovrascrivere i file esistenti?",
        "output_exists_title": "File di output esistenti",
        "remove_tooltip": "Rimuovi dall'elenco",
        "drag_tooltip": "Trascina in DaVinci Resolve",
        "overwrite_yes": "Sovrascrivi",
        "overwrite_no": "Salta",
        "cancel": "Annulla",
        "ok": "OK",
        "more_files": "\n...e altri {count} file.",
        "output_group": "Cartella di output",
        "output_mode_default": "./output/ (Predefinita)",
        "output_mode_same": "Stessa cartella (_converted)",
        "output_mode_custom": "Cartella personalizzata...",
        "output_browse": "Sfoglia...",
        "output_choose_title": "Seleziona cartella di output",
        "output_no_folder": "Nessuna cartella selezionata",
    },
    "pl": {
        "window_title": "Konwerter Mediów dla Resolve",
        "drop_title": "Upuść pliki multimedialne tutaj",
        "drop_subtitle": "lub kliknij, aby wybrać (.mp4, .mov, .mkv)",
        "select_files": "Wybierz pliki wideo",
        "mode_video": "Wideo + Audio (ponowne kodowanie)",
        "mode_audio": "Tylko audio",
        "clear_list": "Wyczyść listę",
        "queue_title": "Kolejka konwersji",
        "empty_queue": "Nie dodano jeszcze plików",
        "settings_group": "Ustawienia kodowania",
        "video_checkbox": "Koduj ponownie wideo",
        "video_codec_label": "Format wideo",
        "audio_codec_label": "Format audio",
        "codec_mpeg4": "MPEG-4 (Domyślny)",
        "codec_dnxhr_lb": "DNxHR LB (Mały rozmiar)",
        "codec_dnxhr_hq": "DNxHR HQ (Wysoka jakość)",
        "codec_pcm24": "PCM 24-bit (Domyślny)",
        "codec_pcm16": "PCM 16-bit",
        "convert_btn": "Rozpocznij konwersję",
        "stop_btn": "Zatrzymaj",
        "lang_tooltip": "Wybierz język",
        "theme_tooltip_dark": "Przełącz na jasny motyw",
        "theme_tooltip_light": "Przełącz na ciemny motyw",
        "waiting": "Oczekuje",
        "converting": "Konwertowanie...",
        "completed": "Ukończono ✅",
        "skipped": "Pominięto (Istnieje)",
        "cancelled": "Anulowano 🛑",
        "error_ffmpeg": "Błąd FFmpeg",
        "error_prefix": "Błąd: ",
        "warning": "Ostrzeżenie",
        "info": "Informacja",
        "ffmpeg_missing": "Nie znaleziono 'ffmpeg' w systemie. Zainstaluj ffmpeg za pomocą menedżera pakietów.",
        "clear_running_warning": "Nie można wyczyścić listy podczas trwania konwersji.",
        "add_files_prompt": "Najpierw dodaj co najmniej jeden plik multimedialny.",
        "output_exists_msg": "plików wyjściowych już istnieje:\n\nCzy chcesz nadpisać istniejące pliki?",
        "output_exists_title": "Pliki wyjściowe już istnieją",
        "remove_tooltip": "Usuń z listy",
        "drag_tooltip": "Przeciągnij do DaVinci Resolve",
        "overwrite_yes": "Nadpisz",
        "overwrite_no": "Pomiń",
        "cancel": "Anuluj",
        "ok": "OK",
        "more_files": "\n...i jeszcze {count} plików.",
        "output_group": "Folder wyjściowy",
        "output_mode_default": "./output/ (Domyślny)",
        "output_mode_same": "Ten sam folder (_converted)",
        "output_mode_custom": "Własny folder...",
        "output_browse": "Przeglądaj...",
        "output_choose_title": "Wybierz folder wyjściowy",
        "output_no_folder": "Nie wybrano folderu",
    },
    "ru": {
        "window_title": "Медиаконвертер для Resolve",
        "drop_title": "Перетащите медиафайлы сюда",
        "drop_subtitle": "или нажмите для выбора (.mp4, .mov, .mkv)",
        "select_files": "Выбрать видеофайлы",
        "mode_video": "Перекодирование видео и аудио",
        "mode_audio": "Только аудио",
        "clear_list": "Очистить список",
        "queue_title": "Очередь конвертации",
        "empty_queue": "Файлы ещё не добавлены",
        "settings_group": "Параметры кодирования",
        "video_checkbox": "Перекодировать видео",
        "video_codec_label": "Формат видео",
        "audio_codec_label": "Формат аудио",
        "codec_mpeg4": "MPEG-4 (по умолчанию)",
        "codec_dnxhr_lb": "DNxHR LB (меньший размер)",
        "codec_dnxhr_hq": "DNxHR HQ (высокое качество)",
        "codec_pcm24": "PCM 24-бит (по умолчанию)",
        "codec_pcm16": "PCM 16-бит",
        "convert_btn": "Начать конвертацию",
        "stop_btn": "Остановить",
        "lang_tooltip": "Выбрать язык",
        "theme_tooltip_dark": "Переключить на светлую тему",
        "theme_tooltip_light": "Переключить на тёмную тему",
        "waiting": "Ожидание",
        "converting": "Конвертация...",
        "completed": "Готово ✅",
        "skipped": "Пропущено (файл есть)",
        "cancelled": "Отменено 🛑",
        "error_ffmpeg": "Ошибка FFmpeg",
        "error_prefix": "Ошибка: ",
        "warning": "Предупреждение",
        "info": "Информация",
        "ffmpeg_missing": "Утилита 'ffmpeg' не найдена. Установите ffmpeg через менеджер пакетов.",
        "clear_running_warning": "Нельзя очистить список во время конвертации.",
        "add_files_prompt": "Сначала добавьте хотя бы один медиафайл.",
        "output_exists_msg": "выходных файлов уже существуют:\n\nПерезаписать существующие файлы?",
        "output_exists_title": "Файлы уже существуют",
        "remove_tooltip": "Удалить из списка",
        "drag_tooltip": "Перетащите в DaVinci Resolve",
        "overwrite_yes": "Перезаписать",
        "overwrite_no": "Пропустить",
        "cancel": "Отмена",
        "ok": "ОК",
        "more_files": "\n...и ещё {count} файлов.",
        "output_group": "Папка вывода",
        "output_mode_default": "./output/ (по умолчанию)",
        "output_mode_same": "Та же папка (_converted)",
        "output_mode_custom": "Своя папка...",
        "output_browse": "Обзор...",
        "output_choose_title": "Выберите папку вывода",
        "output_no_folder": "Папка не выбрана",
    },
    "uk": {
        "window_title": "Медіаконвертер для Resolve",
        "drop_title": "Перетягніть медіафайли сюди",
        "drop_subtitle": "або натисніть для вибору (.mp4, .mov, .mkv)",
        "select_files": "Вибрати відеофайли",
        "mode_video": "Перекодування відео та аудіо",
        "mode_audio": "Лише аудіо",
        "clear_list": "Очистити список",
        "queue_title": "Черга конвертації",
        "empty_queue": "Файли ще не додано",
        "settings_group": "Параметри кодування",
        "video_checkbox": "Перекодувати відео",
        "video_codec_label": "Формат відео",
        "audio_codec_label": "Формат аудіо",
        "codec_mpeg4": "MPEG-4 (за замовчуванням)",
        "codec_dnxhr_lb": "DNxHR LB (менший розмір)",
        "codec_dnxhr_hq": "DNxHR HQ (висока якість)",
        "codec_pcm24": "PCM 24-біт (за замовчуванням)",
        "codec_pcm16": "PCM 16-біт",
        "convert_btn": "Почати конвертацію",
        "stop_btn": "Зупинити",
        "lang_tooltip": "Вибрати мову",
        "theme_tooltip_dark": "Перемкнути на світлу тему",
        "theme_tooltip_light": "Перемкнути на темну тему",
        "waiting": "Очікування",
        "converting": "Конвертація...",
        "completed": "Завершено ✅",
        "skipped": "Пропущено (вже існує)",
        "cancelled": "Скасовано 🛑",
        "error_ffmpeg": "Помилка FFmpeg",
        "error_prefix": "Помилка: ",
        "warning": "Попередження",
        "info": "Інформація",
        "ffmpeg_missing": "Утиліту 'ffmpeg' не знайдено. Встановіть ffmpeg через менеджер пакетів.",
        "clear_running_warning": "Неможливо очистити список під час конвертації.",
        "add_files_prompt": "Спочатку додайте принаймні один медіафайл.",
        "output_exists_msg": "вихідних файлів уже існують:\n\nПерезаписати наявні файли?",
        "output_exists_title": "Вихідні файли вже існують",
        "remove_tooltip": "Видалити зі списку",
        "drag_tooltip": "Перетягніть у DaVinci Resolve",
        "overwrite_yes": "Перезаписати",
        "overwrite_no": "Пропустити",
        "cancel": "Скасувати",
        "ok": "Гаразд",
        "more_files": "\n...і ще {count} файлів.",
        "output_group": "Тека виведення",
        "output_mode_default": "./output/ (за замовчуванням)",
        "output_mode_same": "Та сама тека (_converted)",
        "output_mode_custom": "Власна тека...",
        "output_browse": "Огляд...",
        "output_choose_title": "Оберіть теку виведення",
        "output_no_folder": "Теку не вибрано",
    },
    "zh": {
        "window_title": "Resolve 媒体转换器",
        "drop_title": "将媒体文件拖放到此处",
        "drop_subtitle": "或点击选择文件 (.mp4, .mov, .mkv)",
        "select_files": "选择视频文件",
        "mode_video": "视频 + 音频重新编码",
        "mode_audio": "仅音频",
        "clear_list": "清空列表",
        "queue_title": "转换队列",
        "empty_queue": "尚未添加文件",
        "settings_group": "编码设置",
        "video_checkbox": "重新编码视频",
        "video_codec_label": "视频格式",
        "audio_codec_label": "音频格式",
        "codec_mpeg4": "MPEG-4（默认）",
        "codec_dnxhr_lb": "DNxHR LB（较小体积）",
        "codec_dnxhr_hq": "DNxHR HQ（高质量）",
        "codec_pcm24": "PCM 24-bit（默认）",
        "codec_pcm16": "PCM 16-bit",
        "convert_btn": "开始转换",
        "stop_btn": "停止",
        "lang_tooltip": "选择语言",
        "theme_tooltip_dark": "切换到浅色主题",
        "theme_tooltip_light": "切换到深色主题",
        "waiting": "等待中",
        "converting": "正在转换...",
        "completed": "已完成 ✅",
        "skipped": "已跳过（文件已存在）",
        "cancelled": "已取消 🛑",
        "error_ffmpeg": "FFmpeg 错误",
        "error_prefix": "错误：",
        "warning": "警告",
        "info": "提示",
        "ffmpeg_missing": "系统中未找到 'ffmpeg'。请使用包管理器安装 ffmpeg。",
        "clear_running_warning": "转换进行中，无法清空列表。",
        "add_files_prompt": "请先添加至少一个媒体文件。",
        "output_exists_msg": "个输出文件已存在：\n\n是否覆盖现有文件？",
        "output_exists_title": "输出文件已存在",
        "remove_tooltip": "从列表中移除",
        "drag_tooltip": "拖到 DaVinci Resolve",
        "overwrite_yes": "覆盖",
        "overwrite_no": "跳过",
        "cancel": "取消",
        "ok": "确定",
        "more_files": "\n...还有 {count} 个文件。",
        "output_group": "输出文件夹",
        "output_mode_default": "./output/（默认）",
        "output_mode_same": "同一文件夹（_converted）",
        "output_mode_custom": "自定义文件夹...",
        "output_browse": "浏览...",
        "output_choose_title": "选择输出文件夹",
        "output_no_folder": "未选择文件夹",
    },
    "ja": {
        "window_title": "Resolve 用メディアコンバーター",
        "drop_title": "ここにメディアファイルをドロップ",
        "drop_subtitle": "またはクリックして選択 (.mp4, .mov, .mkv)",
        "select_files": "動画ファイルを選択",
        "mode_video": "映像 + 音声を再エンコード",
        "mode_audio": "音声のみ",
        "clear_list": "リストをクリア",
        "queue_title": "変換キュー",
        "empty_queue": "ファイルが追加されていません",
        "settings_group": "エンコード設定",
        "video_checkbox": "映像も再エンコードする",
        "video_codec_label": "映像フォーマット",
        "audio_codec_label": "音声フォーマット",
        "codec_mpeg4": "MPEG-4（デフォルト）",
        "codec_dnxhr_lb": "DNxHR LB（低容量）",
        "codec_dnxhr_hq": "DNxHR HQ（高品質）",
        "codec_pcm24": "PCM 24-bit（デフォルト）",
        "codec_pcm16": "PCM 16-bit",
        "convert_btn": "変換を開始",
        "stop_btn": "停止",
        "lang_tooltip": "言語を選択",
        "theme_tooltip_dark": "ライトテーマに切り替え",
        "theme_tooltip_light": "ダークテーマに切り替え",
        "waiting": "待機中",
        "converting": "変換中...",
        "completed": "完了 ✅",
        "skipped": "スキップ（既存ファイル）",
        "cancelled": "キャンセル 🛑",
        "error_ffmpeg": "FFmpeg エラー",
        "error_prefix": "エラー: ",
        "warning": "警告",
        "info": "情報",
        "ffmpeg_missing": "'ffmpeg' が見つかりません。パッケージマネージャーから ffmpeg をインストールしてください。",
        "clear_running_warning": "変換中はリストをクリアできません。",
        "add_files_prompt": "最初に少なくとも1つのメディアファイルを追加してください。",
        "output_exists_msg": "個の出力ファイルが既に存在します：\n\n既存のファイルを上書きしますか？",
        "output_exists_title": "出力ファイルが既に存在します",
        "remove_tooltip": "リストから削除",
        "drag_tooltip": "DaVinci Resolve にドラッグ",
        "overwrite_yes": "上書き",
        "overwrite_no": "スキップ",
        "cancel": "キャンセル",
        "ok": "OK",
        "more_files": "\n...他 {count} 件のファイル。",
        "output_group": "出力フォルダ",
        "output_mode_default": "./output/（デフォルト）",
        "output_mode_same": "同じフォルダ（_converted）",
        "output_mode_custom": "カスタムフォルダ...",
        "output_browse": "参照...",
        "output_choose_title": "出力フォルダを選択",
        "output_no_folder": "フォルダが選択されていません",
    },
    "ko": {
        "window_title": "Resolve용 미디어 변환기",
        "drop_title": "여기에 미디어 파일을 끌어다 놓으세요",
        "drop_subtitle": "또는 클릭하여 파일 선택 (.mp4, .mov, .mkv)",
        "select_files": "비디오 파일 선택",
        "mode_video": "비디오 + 오디오 재인코딩",
        "mode_audio": "오디오만",
        "clear_list": "목록 지우기",
        "queue_title": "변환 대기열",
        "empty_queue": "추가된 파일이 없습니다",
        "settings_group": "인코딩 설정",
        "video_checkbox": "비디오도 재인코딩",
        "video_codec_label": "비디오 형식",
        "audio_codec_label": "오디오 형식",
        "codec_mpeg4": "MPEG-4 (기본값)",
        "codec_dnxhr_lb": "DNxHR LB (저용량)",
        "codec_dnxhr_hq": "DNxHR HQ (고화질)",
        "codec_pcm24": "PCM 24-bit (기본값)",
        "codec_pcm16": "PCM 16-bit",
        "convert_btn": "변환 시작",
        "stop_btn": "중지",
        "lang_tooltip": "언어 선택",
        "theme_tooltip_dark": "라이트 테마로 전환",
        "theme_tooltip_light": "다크 테마로 전환",
        "waiting": "대기 중",
        "converting": "변환 중...",
        "completed": "완료됨 ✅",
        "skipped": "건너뜀 (파일 존재)",
        "cancelled": "취소됨 🛑",
        "error_ffmpeg": "FFmpeg 오류",
        "error_prefix": "오류: ",
        "warning": "경고",
        "info": "알림",
        "ffmpeg_missing": "시스템에서 'ffmpeg'를 찾을 수 없습니다. 패키지 관리자로 ffmpeg를 설치하세요.",
        "clear_running_warning": "변환이 진행 중일 때는 목록을 지울 수 없습니다.",
        "add_files_prompt": "먼저 미디어 파일을 하나 이상 추가하세요.",
        "output_exists_msg": "개의 출력 파일이 이미 존재합니다:\n\n기존 파일을 덮어쓰시겠습니까?",
        "output_exists_title": "출력 파일이 이미 존재함",
        "remove_tooltip": "목록에서 제거",
        "drag_tooltip": "DaVinci Resolve로 드래그",
        "overwrite_yes": "덮어쓰기",
        "overwrite_no": "건너뛰기",
        "cancel": "취소",
        "ok": "확인",
        "more_files": "\n...외 {count}개 파일.",
        "output_group": "출력 폴더",
        "output_mode_default": "./output/ (기본값)",
        "output_mode_same": "같은 폴더 (_converted)",
        "output_mode_custom": "사용자 지정 폴더...",
        "output_browse": "찾아보기...",
        "output_choose_title": "출력 폴더 선택",
        "output_no_folder": "선택된 폴더 없음",
    },
}

VALID_EXTS = (".mp4", ".mov", ".mkv")

OUTPUT_MODES = [
    ("output_mode_default", "default"),
    ("output_mode_same", "same_suffix"),
    ("output_mode_custom", "custom"),
]
OUTPUT_MODE_IDS = [mode for _, mode in OUTPUT_MODES]


def compute_output_path(file_path: str, ext: str, mode: str, custom_dir: str = "") -> str:
    folder, filename = os.path.split(file_path)
    name, _ = os.path.splitext(filename)
    if mode == "same_suffix":
        return os.path.join(folder, f"{name}_converted{ext}")
    if mode == "custom" and custom_dir:
        return os.path.join(custom_dir, f"{name}{ext}")
    return os.path.join(folder, "output", f"{name}{ext}")


def ensure_check_icon(filename: str, color_hex: str) -> str:
    """Draws a small check mark PNG into the config folder so Qt stylesheets can use it."""
    path = os.path.join(os.path.dirname(get_config_path()), filename)
    pixmap = QPixmap(14, 14)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color_hex))
    pen.setWidthF(2.0)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.drawPolyline(QPolygonF([QPointF(3, 7.5), QPointF(5.8, 10.2), QPointF(11, 3.8)]))
    painter.end()
    pixmap.save(path, "PNG")
    return path.replace(os.sep, "/")


def format_size(num_bytes):
    if num_bytes is None:
        return "—"
    size = float(num_bytes)
    for unit in ("B", "KB", "MB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def file_size_or_none(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return None


def probe_codecs(path: str) -> tuple[str, str]:
    """Returns (video_codec, audio_codec) of the SOURCE file, read from ffmpeg's stream info."""
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        return "?", "?"
    try:
        result = subprocess.run(
            [ffmpeg, "-hide_banner", "-i", path],
            capture_output=True, text=True, timeout=20,
        )
        info = result.stderr or ""
    except Exception:
        return "?", "?"
    video = audio = "—"
    pattern = re.compile(r"Stream #\d+:\d+[^:\n]*: (Video|Audio): ([A-Za-z0-9_]+)")
    for kind, codec in pattern.findall(info):
        if kind == "Video" and video == "—":
            video = codec
        elif kind == "Audio" and audio == "—":
            audio = codec
    return video, audio


def display_folder(path):
    folder = os.path.dirname(path)
    home = os.path.expanduser("~")
    if folder == home or folder.startswith(home + os.sep):
        folder = "~" + folder[len(home):]
    return folder


def find_ffmpeg() -> str | None:
    env_bin = os.environ.get("FFMPEG_BIN")
    if env_bin and os.path.isfile(env_bin) and os.access(env_bin, os.X_OK):
        return env_bin

    appdir = os.environ.get("APPDIR")
    if appdir:
        bundled = os.path.join(appdir, "usr", "bin", "ffmpeg")
        if os.path.isfile(bundled) and os.access(bundled, os.X_OK):
            return bundled

    exe_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    sibling = os.path.join(exe_dir, "ffmpeg")
    if os.path.isfile(sibling) and os.access(sibling, os.X_OK):
        return sibling

    return shutil.which("ffmpeg")


def get_config_path() -> str:
    base_dir = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.ConfigLocation)
    if not base_dir:
        base_dir = os.path.join(os.path.expanduser("~"), ".config")
    app_dir = os.path.join(base_dir, "media-converter-for-resolve")
    os.makedirs(app_dir, exist_ok=True)
    return os.path.join(app_dir, "settings.json")


def _normalize_lang_code(raw_locale: str | None) -> str | None:
    if not raw_locale:
        return None
    cleaned = raw_locale.strip().replace("-", "_").split(".")[0].split("@")[0].lower()
    if not cleaned or cleaned in ("c", "posix"):
        return None
    if cleaned in TRANSLATIONS:
        return cleaned
    primary = cleaned.split("_")[0]
    if primary in TRANSLATIONS:
        return primary
    return None


def detect_system_language() -> str:
    candidates = []
    for env_key in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        val = os.environ.get(env_key)
        if val:
            candidates.extend(val.split(":"))

    try:
        candidates.extend(QLocale.system().uiLanguages())
        candidates.append(QLocale.system().name())
    except Exception:
        pass

    for candidate in candidates:
        matched = _normalize_lang_code(candidate)
        if matched:
            return matched

    return "en"


class ConversionWorker(QThread):
    progress = pyqtSignal(int, str, str, str)  # idx, file_path, status, output_path
    finished_all = pyqtSignal()

    def __init__(
        self,
        file_queue,
        ffmpeg_bin="ffmpeg",
        convert_video=True,
        video_codec="mpeg4",
        audio_codec="pcm_24",
        overwrite=False,
        lang="en",
        output_mode="default",
        custom_dir="",
    ):
        super().__init__()
        self.output_mode = output_mode
        self.custom_dir = custom_dir
        self.file_queue = file_queue
        self.ffmpeg_bin = ffmpeg_bin
        self.convert_video = convert_video
        self.video_codec = video_codec
        self.audio_codec = audio_codec
        self.overwrite = overwrite
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self._cancelled = False
        self.process = None

    def cancel(self):
        self._cancelled = True
        proc = self.process
        if proc and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:
                pass

    def run(self):
        for idx, file_path in self.file_queue:
            if self._cancelled:
                break

            ext = ".mp4" if self.video_codec == "mpeg4" else ".mov"
            output_path = compute_output_path(file_path, ext, self.output_mode, self.custom_dir)

            try:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
            except OSError as e:
                self.progress.emit(idx, file_path, f"{self.t['error_prefix']}{str(e)[:40]}", "")
                continue

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0 and not self.overwrite:
                self.progress.emit(idx, file_path, self.t["skipped"], output_path)
                continue

            self.progress.emit(idx, file_path, self.t["converting"], "")

            cmd = [self.ffmpeg_bin, "-y", "-i", file_path]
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
                    if self._cancelled:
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
                        self.progress.emit(idx, file_path, self.t["cancelled"], "")
                        self.finished_all.emit()
                        return
                    time.sleep(0.1)

                if self.process.returncode == 0 and os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    self.progress.emit(idx, file_path, self.t["completed"], output_path)
                else:
                    if os.path.exists(output_path):
                        try:
                            os.remove(output_path)
                        except Exception:
                            pass
                    _, stderr_data = self.process.communicate()
                    err_msg = stderr_data.splitlines()[-1] if stderr_data else self.t["error_ffmpeg"]
                    self.progress.emit(idx, file_path, f"{self.t['error_prefix']}{err_msg[:40]}", "")
            except Exception as e:
                if os.path.exists(output_path):
                    try:
                        os.remove(output_path)
                    except Exception:
                        pass
                self.progress.emit(idx, file_path, f"{self.t['error_prefix']}{str(e)[:40]}", "")
            finally:
                self.process = None

        self.finished_all.emit()


class DropCard(QFrame):
    clicked = pyqtSignal()
    files_dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dropCard")
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 22, 20, 22)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.icon_label = QLabel("🎬")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setObjectName("dropIcon")

        self.title_label = QLabel()
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setObjectName("dropTitle")

        self.subtitle_label = QLabel()
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setObjectName("dropSubtitle")

        layout.addWidget(self.icon_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.isEnabled():
            self.clicked.emit()
        super().mousePressEvent(event)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if self.isEnabled() and event.source() is None and event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setProperty("dragActive", True)
            self.style().unpolish(self)
            self.style().polish(self)
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.setProperty("dragActive", False)
        self.style().unpolish(self)
        self.style().polish(self)
        super().dragLeaveEvent(event)

    def dropEvent(self, event: QDropEvent):
        if event.source() is not None:
            # Drag started inside this app (e.g. a converted file from the queue): never re-add it.
            event.ignore()
            return
        self.setProperty("dragActive", False)
        self.style().unpolish(self)
        self.style().polish(self)
        if not self.isEnabled():
            return
        collected = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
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
            self.files_dropped.emit(collected)
            event.acceptProposedAction()


class FileRowWidget(QWidget):
    remove_requested = pyqtSignal(str)

    def __init__(self, file_path: str, lang: str, details: str, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self.details_full = details
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self.colors = {"muted": "#888888", "ok": "#22c55e", "run": "#3D7AD6", "err": "#C93B3B"}
        self.state = "waiting"
        self.error_detail = ""
        self.output_path: str | None = None
        self.drag_start_pos = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 10, 10)
        layout.setSpacing(12)

        text_col = QVBoxLayout()
        text_col.setSpacing(3)

        self.title_label = QLabel()
        self.title_label.setObjectName("rowTitle")
        self.title_label.setToolTip(file_path)
        self.title_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

        self.details_label = QLabel()
        self.details_label.setObjectName("rowDetails")
        self.details_label.setToolTip(details)
        self.details_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

        text_col.addWidget(self.title_label)
        text_col.addWidget(self.details_label)

        self.status_label = QLabel()
        self.status_label.setObjectName("rowStatus")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.remove_btn = QToolButton()
        self.remove_btn.setText("✕")
        self.remove_btn.setObjectName("rowRemoveBtn")
        self.remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.remove_btn.setToolTip(self.t["remove_tooltip"])
        # Deferred so the button is not deleted while its own click handler is running.
        self.remove_btn.clicked.connect(
            lambda: QTimer.singleShot(0, lambda: self.remove_requested.emit(self.file_path))
        )

        layout.addLayout(text_col, 1)
        layout.addWidget(self.status_label)
        layout.addWidget(self.remove_btn)

        self._refresh_elide()
        self._render_status()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh_elide()

    def _refresh_elide(self):
        width = max(60, self.details_label.width())
        self.details_label.setText(
            self.details_label.fontMetrics().elidedText(self.details_full, Qt.TextElideMode.ElideMiddle, width)
        )
        title = os.path.basename(self.file_path)
        self.title_label.setText(
            self.title_label.fontMetrics().elidedText(title, Qt.TextElideMode.ElideMiddle, max(60, self.title_label.width()))
        )

    def _render_status(self):
        if self.state == "waiting":
            text = f"⏳ {self.t['waiting']}"
        elif self.state == "error":
            text = f"{self.t['error_prefix']}{self.error_detail}"
        else:
            text = self.t[self.state]
        color = {
            "converting": self.colors["run"],
            "completed": self.colors["ok"],
            "error": self.colors["err"],
        }.get(self.state, self.colors["muted"])
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"color: {color};")

    def set_status(self, state: str, detail: str = ""):
        self.state = state
        self.error_detail = detail
        self._render_status()

    def set_output_path(self, path: str | None):
        self.output_path = path
        if path and os.path.exists(path):
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            self.setToolTip(self.t.get("drag_tooltip", ""))
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.setToolTip("")

    def set_remove_enabled(self, enabled: bool):
        self.remove_btn.setEnabled(enabled)

    def apply_theme(self, colors: dict):
        self.colors = colors
        self._render_status()

    def update_language(self, lang: str):
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self.remove_btn.setToolTip(self.t["remove_tooltip"])
        if self.output_path and os.path.exists(self.output_path):
            self.setToolTip(self.t.get("drag_tooltip", ""))
        self._render_status()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_pos = event.pos()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.MouseButton.LeftButton):
            return
        if self.drag_start_pos is None:
            return
        if not self.output_path or not os.path.exists(self.output_path):
            return
        if (event.pos() - self.drag_start_pos).manhattanLength() < QApplication.startDragDistance():
            return

        drag = QDrag(self)
        mime = QMimeData()
        mime.setUrls([QUrl.fromLocalFile(self.output_path)])
        drag.setMimeData(mime)
        try:
            pixmap = self.grab()
            drag.setPixmap(pixmap.scaledToWidth(220, Qt.TransformationMode.SmoothTransformation))
            drag.setHotSpot(event.pos())
        except Exception:
            pass

        drag.exec(Qt.DropAction.CopyAction)
        self.drag_start_pos = None

    def mouseReleaseEvent(self, event):
        self.drag_start_pos = None
        super().mouseReleaseEvent(event)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings_data = self._load_settings_file()
        saved_lang = _normalize_lang_code(self.settings_data.get("language"))
        self.lang = saved_lang if saved_lang else detect_system_language()
        self.t = TRANSLATIONS[self.lang]

        saved_theme = self.settings_data.get("theme")
        if saved_theme in ("dark", "light"):
            self.is_dark_theme = saved_theme == "dark"
        else:
            self.is_dark_theme = self.palette().color(QPalette.ColorRole.Window).lightness() < 160

        self.files_list: list[str] = []
        self.row_map: dict[str, tuple[QListWidgetItem, FileRowWidget]] = {}
        self.colors: dict[str, str] = {}
        self.lang_actions: dict[str, QAction] = {}
        self.worker: ConversionWorker | None = None
        self.is_running = False

        saved_output_mode = self.settings_data.get("output_mode", "default")
        self.output_mode = saved_output_mode if saved_output_mode in OUTPUT_MODE_IDS else "default"
        self.output_custom_dir = str(self.settings_data.get("output_custom_dir") or "")

        self.video_codecs = [
            ("codec_mpeg4", "mpeg4"),
            ("codec_dnxhr_lb", "dnxhr_lb"),
            ("codec_dnxhr_hq", "dnxhr_hq"),
        ]
        self.audio_codecs = [
            ("codec_pcm24", "pcm_24"),
            ("codec_pcm16", "pcm_16"),
        ]

        self.setWindowTitle(self.t["window_title"])
        self.resize(540, 756)
        self.setMinimumSize(540, 756)
        self.setAcceptDrops(True)

        self._build_ui()
        self._apply_resolve_style()
        self._apply_saved_options()
        self._refresh_language_checks()
        self._retranslate_ui()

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
        v_idx = self.video_codec_combo.currentIndex()
        a_idx = self.audio_codec_combo.currentIndex()
        payload = {
            "language": self.lang,
            "theme": "dark" if self.is_dark_theme else "light",
            "convert_video": self.video_checkbox.isChecked(),
            "video_codec": self.video_codecs[v_idx][1] if 0 <= v_idx < len(self.video_codecs) else "mpeg4",
            "audio_codec": self.audio_codecs[a_idx][1] if 0 <= a_idx < len(self.audio_codecs) else "pcm_24",
            "output_mode": self.output_mode,
            "output_custom_dir": self.output_custom_dir,
        }
        try:
            with open(get_config_path(), "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("centralRoot")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QFrame()
        header.setObjectName("headerBar")
        header.setFixedHeight(44)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 14, 0)
        header_layout.setSpacing(6)

        self.mode_badge = QFrame()
        self.mode_badge.setObjectName("modeBadge")
        badge_layout = QHBoxLayout(self.mode_badge)
        badge_layout.setContentsMargins(10, 4, 12, 4)
        badge_layout.setSpacing(7)

        self.mode_dot = QLabel("●")
        self.mode_dot.setObjectName("modeDot")

        self.mode_label = QLabel()
        self.mode_label.setObjectName("modeLabel")
        self.mode_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        badge_layout.addWidget(self.mode_dot)
        badge_layout.addWidget(self.mode_label)

        self.theme_btn = QToolButton()
        self.theme_btn.setObjectName("headerIconBtn")
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.clicked.connect(self._on_toggle_theme)

        self.lang_btn = QToolButton()
        self.lang_btn.setObjectName("headerIconBtn")
        self.lang_btn.setText("🌐")
        self.lang_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        lang_menu = QMenu(self)
        lang_menu.setObjectName("langMenu")
        lang_group = QActionGroup(self)
        lang_group.setExclusive(True)

        for code, native_name in LANGUAGE_LABELS.items():
            action = QAction(native_name, self)
            action.setCheckable(True)
            action.triggered.connect(lambda _checked, c=code: self._on_select_language(c))
            lang_group.addAction(action)
            lang_menu.addAction(action)
            self.lang_actions[code] = action

        self.lang_btn.setMenu(lang_menu)

        header_layout.addWidget(self.mode_badge, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header_layout.addStretch(1)
        header_layout.addWidget(self.theme_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        header_layout.addWidget(self.lang_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        root.addWidget(header)

        content = QVBoxLayout()
        content.setContentsMargins(20, 16, 20, 20)
        content.setSpacing(14)

        self.drop_card = DropCard()
        self.drop_card.clicked.connect(self._on_open_file_dialog)
        self.drop_card.files_dropped.connect(self._add_files)
        content.addWidget(self.drop_card)

        settings_card = QFrame()
        settings_card.setObjectName("card")
        settings_layout = QVBoxLayout(settings_card)
        settings_layout.setContentsMargins(16, 14, 16, 14)
        settings_layout.setSpacing(12)

        self.settings_group_lbl = QLabel()
        self.settings_group_lbl.setObjectName("sectionHeading")
        settings_layout.addWidget(self.settings_group_lbl)

        video_row = QHBoxLayout()
        video_row.setSpacing(12)
        video_left = QVBoxLayout()
        video_left.setSpacing(2)

        self.video_checkbox = QCheckBox()
        self.video_checkbox.setChecked(True)
        self.video_checkbox.toggled.connect(self._on_video_toggled)

        video_left.addWidget(self.video_checkbox)

        self.video_codec_combo = QComboBox()
        self.video_codec_combo.setMinimumWidth(205)
        self.video_codec_combo.currentIndexChanged.connect(self._on_option_changed)

        video_row.addLayout(video_left, 1)
        video_row.addWidget(self.video_codec_combo)
        settings_layout.addLayout(video_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setObjectName("cardSeparator")
        settings_layout.addWidget(sep)

        audio_row = QHBoxLayout()
        audio_row.setSpacing(12)
        self.audio_codec_label = QLabel()
        self.audio_codec_combo = QComboBox()
        self.audio_codec_combo.setMinimumWidth(205)
        self.audio_codec_combo.currentIndexChanged.connect(self._on_option_changed)

        audio_row.addWidget(self.audio_codec_label, 1)
        audio_row.addWidget(self.audio_codec_combo)
        settings_layout.addLayout(audio_row)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setObjectName("cardSeparator")
        settings_layout.addWidget(sep2)

        output_row = QHBoxLayout()
        output_row.setSpacing(12)
        self.output_label = QLabel()
        self.output_mode_combo = QComboBox()
        self.output_mode_combo.setMinimumWidth(205)
        self.output_mode_combo.currentIndexChanged.connect(self._on_output_mode_changed)
        output_row.addWidget(self.output_label, 1)
        output_row.addWidget(self.output_mode_combo)
        settings_layout.addLayout(output_row)

        self.output_custom_widget = QWidget()
        custom_row = QHBoxLayout(self.output_custom_widget)
        custom_row.setContentsMargins(0, 0, 0, 0)
        custom_row.setSpacing(8)
        self.output_path_edit = QLineEdit()
        self.output_path_edit.setReadOnly(True)
        self.browse_btn = QPushButton()
        self.browse_btn.setObjectName("secondaryBtn")
        self.browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse_btn.clicked.connect(self._on_browse_output_dir)
        custom_row.addWidget(self.output_path_edit, 1)
        custom_row.addWidget(self.browse_btn)
        self.output_custom_widget.setVisible(False)
        settings_layout.addWidget(self.output_custom_widget)

        content.addWidget(settings_card)

        queue_header = QHBoxLayout()
        self.queue_title_lbl = QLabel()
        self.queue_title_lbl.setObjectName("sectionHeading")

        self.clear_btn = QPushButton()
        self.clear_btn.setObjectName("secondaryBtn")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self._on_clear_list)

        queue_header.addWidget(self.queue_title_lbl, 1)
        queue_header.addWidget(self.clear_btn)
        content.addLayout(queue_header)

        queue_card = QFrame()
        queue_card.setObjectName("queueCard")
        queue_layout = QVBoxLayout(queue_card)
        queue_layout.setContentsMargins(0, 0, 0, 0)

        self.list_widget = QListWidget()
        self.list_widget.setObjectName("queueList")
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        self.list_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.empty_label = QLabel()
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setObjectName("emptyLabel")

        queue_layout.addWidget(self.empty_label)
        queue_layout.addWidget(self.list_widget)
        self.list_widget.setVisible(False)

        content.addWidget(queue_card, 1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%p%")
        self.progress_bar.setTextVisible(True)
        content.addWidget(self.progress_bar)

        actions = QHBoxLayout()
        actions.setSpacing(10)

        self.convert_btn = QPushButton()
        self.convert_btn.setObjectName("primaryPillBtn")
        self.convert_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.convert_btn.setMinimumHeight(42)
        self.convert_btn.clicked.connect(self._on_start_conversion)

        self.stop_btn = QPushButton()
        self.stop_btn.setObjectName("destructivePillBtn")
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setMinimumHeight(42)
        self.stop_btn.setMinimumWidth(116)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._on_stop_conversion)

        actions.addWidget(self.convert_btn, 1)
        actions.addWidget(self.stop_btn)
        content.addLayout(actions)

        root.addLayout(content, 1)

    def _apply_resolve_style(self):
        if self.is_dark_theme:
            bg = "#29282E"
            header_bg = "#222126"
            card_bg = "#222126"
            card_border = "#3E3D46"
            fg = "#ECEBEF"
            muted = "#A6A4B0"
            sep = "#27262C"
            hover = "#34333B"
            accent = "#3D7AD6"
            accent_hover = "#548EE6"
            danger = "#C93B3B"
            danger_hover = "#DF4F4F"
            drop_bg = "#1D1C21"
            drop_hover_bg = "rgba(61, 122, 214, 0.14)"
            video_badge_bg = "rgba(224, 150, 38, 0.16)"
            video_badge_border = "rgba(224, 150, 38, 0.38)"
            audio_badge_bg = "rgba(56, 176, 108, 0.16)"
            audio_badge_border = "rgba(56, 176, 108, 0.38)"
        else:
            bg = "#F1F0F4"
            header_bg = "#E5E4E8"
            card_bg = "#D6D5DA"
            card_border = "#AEACB6"
            fg = "#18191D"
            muted = "#54525D"
            sep = "#C3C2C8"
            hover = "#C7C5CE"
            accent = "#2F6BC4"
            accent_hover = "#2458A6"
            danger = "#C23636"
            danger_hover = "#A82A2A"
            drop_bg = "#DCDCE1"
            drop_hover_bg = "rgba(47, 107, 196, 0.11)"
            video_badge_bg = "rgba(196, 126, 20, 0.14)"
            video_badge_border = "rgba(196, 126, 20, 0.34)"
            audio_badge_bg = "rgba(37, 148, 86, 0.14)"
            audio_badge_border = "rgba(37, 148, 86, 0.34)"

        self.theme_btn.setText("☀️" if self.is_dark_theme else "🌙")
        self.theme_btn.setToolTip(
            self.t["theme_tooltip_dark"] if self.is_dark_theme else self.t["theme_tooltip_light"]
        )

        self.colors = {
            "fg": fg,
            "muted": muted,
            "ok": "#4ADE80" if self.is_dark_theme else "#15803D",
            "run": "#60A5FA" if self.is_dark_theme else "#2458A6",
            "err": "#F87171" if self.is_dark_theme else "#B91C1C",
        }

        check_white = ensure_check_icon("check_white.png", "#FFFFFF")
        check_accent = ensure_check_icon("check_accent.png", accent)

        self.setStyleSheet(
            f"""
            QWidget#centralRoot {{
                background-color: {bg};
                color: {fg};
                font-size: 13px;
            }}
            QLabel {{
                color: {fg};
            }}
            QFrame#headerBar {{
                background-color: {header_bg};
                border-bottom: 1px solid {card_border};
            }}
            QFrame#modeBadge[mode="video"] {{
                background-color: {video_badge_bg};
                border: 1px solid {video_badge_border};
                border-radius: 6px;
            }}
            QFrame#modeBadge[mode="audio"] {{
                background-color: {audio_badge_bg};
                border: 1px solid {audio_badge_border};
                border-radius: 6px;
            }}
            QLabel#modeDot[mode="video"] {{
                color: #f59e0b;
                font-size: 8px;
            }}
            QLabel#modeDot[mode="audio"] {{
                color: #22c55e;
                font-size: 8px;
            }}
            QLabel#modeLabel[mode="video"] {{
                font-size: 11.5px;
                font-weight: 600;
                color: #f59e0b;
            }}
            QLabel#modeLabel[mode="audio"] {{
                font-size: 11.5px;
                font-weight: 600;
                color: #22c55e;
            }}
            QToolButton#headerIconBtn {{
                background: transparent;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 5px 8px;
                font-size: 15px;
                color: {fg};
            }}
            QToolButton#headerIconBtn:hover {{
                background-color: {hover};
                border-color: {card_border};
            }}
            QToolButton#headerIconBtn::menu-indicator {{
                image: none;
            }}
            QFrame#dropCard {{
                background-color: {drop_bg};
                border: 1px dashed {card_border};
                border-radius: 8px;
            }}
            QFrame#dropCard:hover, QFrame#dropCard[dragActive="true"] {{
                border: 1px dashed {accent};
                background-color: {drop_hover_bg};
            }}
            QLabel#dropIcon {{
                font-size: 28px;
            }}
            QLabel#dropTitle {{
                font-size: 15px;
                font-weight: 700;
                color: {fg};
            }}
            QLabel#dropSubtitle, QLabel#captionLabel, QLabel#rowStatus, QLabel#emptyLabel {{
                font-size: 12px;
                color: {muted};
            }}
            QFrame#card, QFrame#queueCard {{
                background-color: {card_bg};
                border: 1px solid {card_border};
                border-radius: 8px;
            }}
            QFrame#cardSeparator {{
                color: {sep};
                background-color: {sep};
                max-height: 1px;
                border: none;
            }}
            QLabel#sectionHeading {{
                font-size: 13px;
                font-weight: 700;
                color: {fg};
            }}
            QCheckBox {{
                font-weight: 500;
                color: {fg};
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border: 1px solid {muted};
                border-radius: 4px;
                background-color: {bg};
            }}
            QCheckBox::indicator:hover {{
                border-color: {accent};
            }}
            QCheckBox::indicator:checked {{
                background-color: {accent};
                border-color: {accent_hover};
                image: url({check_white});
            }}
            QCheckBox::indicator:disabled {{
                border-color: {card_border};
                background-color: {card_bg};
            }}
            QCheckBox::indicator:checked:disabled {{
                background-color: {muted};
                border-color: {muted};
                image: url({check_white});
            }}
            QComboBox {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {card_border};
                border-radius: 6px;
                padding: 6px 10px;
            }}
            QComboBox:hover {{
                border-color: {accent};
            }}
            QComboBox:disabled {{
                color: {muted};
            }}
            QLineEdit {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {card_border};
                border-radius: 6px;
                padding: 5px 8px;
            }}
            QLineEdit:disabled {{
                color: {muted};
            }}
            QListWidget#queueList {{
                background: transparent;
                border: none;
                outline: none;
            }}
            QListWidget#queueList::item {{
                border-bottom: 1px solid {sep};
            }}
            QListWidget#queueList::item:last {{
                border-bottom: none;
            }}
            QLabel#rowTitle {{
                font-weight: 600;
                font-size: 13px;
                color: {fg};
            }}
            QLabel#rowDetails {{
                font-size: 11.5px;
                color: {muted};
            }}
            QToolButton#rowRemoveBtn {{
                background: transparent;
                border: none;
                border-radius: 6px;
                width: 28px;
                height: 28px;
                color: {muted};
                font-size: 13px;
            }}
            QToolButton#rowRemoveBtn:hover {{
                background-color: {hover};
                color: {danger_hover};
            }}
            QPushButton#secondaryBtn {{
                background-color: {drop_bg};
                color: {fg};
                border: 1px solid {card_border};
                border-radius: 6px;
                padding: 5px 12px;
                font-weight: 600;
            }}
            QPushButton#secondaryBtn:hover {{
                background-color: {drop_hover_bg};
                border-color: {accent};
                color: {accent_hover};
            }}
            QPushButton#secondaryBtn:disabled {{
                background-color: {card_bg};
                color: {muted};
                border-color: {card_border};
            }}
            QProgressBar {{
                background-color: {card_bg};
                border: 1px solid {card_border};
                border-radius: 6px;
                height: 18px;
                text-align: center;
                font-size: 11px;
                font-weight: 600;
                color: {fg};
            }}
            QProgressBar::chunk {{
                background-color: {accent};
                border-radius: 5px;
            }}
            QPushButton#primaryPillBtn {{
                background-color: {accent};
                color: #ffffff;
                border: 1px solid {accent_hover};
                border-radius: 8px;
                font-weight: 700;
                font-size: 14px;
                padding: 0 20px;
            }}
            QPushButton#primaryPillBtn:hover {{
                background-color: {accent_hover};
            }}
            QPushButton#primaryPillBtn:disabled {{
                background-color: {card_bg};
                color: {muted};
                border-color: {card_border};
            }}
            QPushButton#destructivePillBtn {{
                background-color: {danger};
                color: #ffffff;
                border: 1px solid {danger_hover};
                border-radius: 8px;
                font-weight: 700;
                font-size: 14px;
                padding: 0 18px;
            }}
            QPushButton#destructivePillBtn:hover {{
                background-color: {danger_hover};
            }}
            QPushButton#destructivePillBtn:disabled {{
                background-color: {card_bg};
                color: {muted};
                border-color: {card_border};
            }}
            QMenu#langMenu {{
                background-color: {card_bg};
                color: {fg};
                border: 1px solid {card_border};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu#langMenu::item {{
                padding: 6px 24px 6px 12px;
                border-radius: 4px;
            }}
            QMenu#langMenu::item:selected {{
                background-color: {drop_hover_bg};
                color: {accent_hover};
            }}
            QMenu#langMenu::indicator {{
                width: 14px;
                height: 14px;
            }}
            QMenu#langMenu::indicator:checked {{
                image: url({check_accent});
            }}
            """
        )
        self._restyle_queue()

    def dragEnterEvent(self, event: QDragEnterEvent):
        if not self.is_running and event.source() is None and event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent):
        self.drop_card.dropEvent(event)

    def _apply_saved_options(self):
        convert_video = bool(self.settings_data.get("convert_video", True))
        saved_v_codec = self.settings_data.get("video_codec", "mpeg4")
        saved_a_codec = self.settings_data.get("audio_codec", "pcm_24")

        self.video_checkbox.setChecked(convert_video)
        self._populate_combos()

        v_idx = next((i for i, (_, code) in enumerate(self.video_codecs) if code == saved_v_codec), 0)
        a_idx = next((i for i, (_, code) in enumerate(self.audio_codecs) if code == saved_a_codec), 0)
        self.video_codec_combo.setCurrentIndex(v_idx)
        self.audio_codec_combo.setCurrentIndex(a_idx)
        self._update_mode_ui(convert_video)
        self._update_output_custom_row()

    def _populate_combos(self):
        v_idx = max(0, self.video_codec_combo.currentIndex())
        a_idx = max(0, self.audio_codec_combo.currentIndex())

        self.video_codec_combo.blockSignals(True)
        self.audio_codec_combo.blockSignals(True)

        self.video_codec_combo.clear()
        for key, _ in self.video_codecs:
            self.video_codec_combo.addItem(self.t[key])
        self.video_codec_combo.setCurrentIndex(min(v_idx, len(self.video_codecs) - 1))

        self.audio_codec_combo.clear()
        for key, _ in self.audio_codecs:
            self.audio_codec_combo.addItem(self.t[key])
        self.audio_codec_combo.setCurrentIndex(min(a_idx, len(self.audio_codecs) - 1))

        self.video_codec_combo.blockSignals(False)
        self.audio_codec_combo.blockSignals(False)

        self.output_mode_combo.blockSignals(True)
        self.output_mode_combo.clear()
        for key, _ in OUTPUT_MODES:
            self.output_mode_combo.addItem(self.t[key])
        self.output_mode_combo.setCurrentIndex(OUTPUT_MODE_IDS.index(self.output_mode))
        self.output_mode_combo.blockSignals(False)

    def _refresh_language_checks(self):
        for code, action in self.lang_actions.items():
            action.setChecked(code == self.lang)

    def _update_mode_ui(self, video_enabled: bool):
        self.video_codec_combo.setEnabled(video_enabled and not self.is_running)
        mode = "video" if video_enabled else "audio"
        mode_text = self.t["mode_video"] if video_enabled else self.t["mode_audio"]
        self.mode_label.setText(mode_text)

        for widget in (self.mode_badge, self.mode_dot, self.mode_label):
            widget.setProperty("mode", mode)
            widget.style().unpolish(widget)
            widget.style().polish(widget)

    def _update_queue_count(self):
        count = len(self.files_list)
        if count > 0:
            self.queue_title_lbl.setText(f"{self.t['queue_title']} ({count})")
            self.empty_label.setVisible(False)
            self.list_widget.setVisible(True)
        else:
            self.queue_title_lbl.setText(self.t["queue_title"])
            self.empty_label.setVisible(True)
            self.list_widget.setVisible(False)

    def _state_from_status(self, status: str) -> tuple[str, str]:
        for key in ("converting", "completed", "skipped", "cancelled"):
            if status == self.t[key]:
                return key, ""
        prefix = self.t["error_prefix"]
        if status.startswith(prefix):
            return "error", status[len(prefix):]
        return "waiting", ""

    def _restyle_queue(self):
        for _item, row_widget in self.row_map.values():
            row_widget.apply_theme(self.colors)

    def _retranslate_queue(self):
        for _item, row_widget in self.row_map.values():
            row_widget.update_language(self.lang)
        self._update_queue_count()

    def _set_queue_locked(self, locked: bool):
        for _item, row_widget in self.row_map.values():
            row_widget.set_remove_enabled(not locked)

    def _clear_output_refs(self):
        for _item, row_widget in self.row_map.values():
            row_widget.set_output_path(None)

    def _output_mode_index(self) -> int:
        return OUTPUT_MODE_IDS.index(self.output_mode)

    def _update_output_custom_row(self):
        self.output_custom_widget.setVisible(self.output_mode == "custom")
        self.output_path_edit.setText(self.output_custom_dir)
        self.output_path_edit.setPlaceholderText(self.t["output_no_folder"])

    def _choose_output_dir(self) -> bool:
        start = self.output_custom_dir or os.path.expanduser("~")
        path = QFileDialog.getExistingDirectory(self, self.t["output_choose_title"], start)
        if not path:
            return False
        self.output_custom_dir = path
        return True

    def _on_output_mode_changed(self, index: int):
        if not (0 <= index < len(OUTPUT_MODES)):
            return
        new_mode = OUTPUT_MODES[index][1]
        if new_mode == "custom" and not self.output_custom_dir:
            if not self._choose_output_dir():
                # User cancelled the folder picker: go back to the previous mode.
                self.output_mode_combo.blockSignals(True)
                self.output_mode_combo.setCurrentIndex(self._output_mode_index())
                self.output_mode_combo.blockSignals(False)
                return
        self.output_mode = new_mode
        self._update_output_custom_row()
        self._save_settings()

    def _on_browse_output_dir(self):
        if self.is_running:
            return
        if self._choose_output_dir():
            self._update_output_custom_row()
            self._save_settings()

    def _on_video_toggled(self, checked: bool):
        self._update_mode_ui(checked)
        self._save_settings()

    def _on_option_changed(self, _index: int):
        self._save_settings()

    def _on_toggle_theme(self):
        self.is_dark_theme = not self.is_dark_theme
        self._apply_resolve_style()
        self._save_settings()

    def _on_select_language(self, lang_code: str):
        if lang_code not in TRANSLATIONS or lang_code == self.lang:
            return
        self.lang = lang_code
        self.t = TRANSLATIONS[self.lang]
        self._save_settings()
        self._refresh_language_checks()
        self._retranslate_ui()

    def _retranslate_ui(self):
        self.setWindowTitle(self.t["window_title"])
        self.lang_btn.setToolTip(self.t["lang_tooltip"])
        self.theme_btn.setToolTip(
            self.t["theme_tooltip_dark"] if self.is_dark_theme else self.t["theme_tooltip_light"]
        )
        self.drop_card.title_label.setText(self.t["drop_title"])
        self.drop_card.subtitle_label.setText(self.t["drop_subtitle"])
        self.settings_group_lbl.setText(self.t["settings_group"])
        self.video_checkbox.setText(self.t["video_checkbox"])
        self.audio_codec_label.setText(self.t["audio_codec_label"])
        self.clear_btn.setText(self.t["clear_list"])
        self.empty_label.setText(self.t["empty_queue"])
        self.convert_btn.setText(self.t["convert_btn"])
        self.stop_btn.setText(self.t["stop_btn"])
        self.output_label.setText(self.t["output_group"])
        self.browse_btn.setText(self.t["output_browse"])

        self._populate_combos()
        self._update_output_custom_row()
        self._update_mode_ui(self.video_checkbox.isChecked())
        self._update_queue_count()
        self._retranslate_queue()

    def _on_open_file_dialog(self):
        if self.is_running:
            return
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            self.t["select_files"],
            os.path.expanduser("~"),
            "Video Files (*.mp4 *.mov *.mkv *.MP4 *.MOV *.MKV);;All Files (*)",
        )
        if paths:
            self._add_files(paths)

    def _file_details(self, path: str) -> str:
        video_codec, audio_codec = probe_codecs(path)
        size = format_size(file_size_or_none(path))
        return f"{display_folder(path)}  •  {size}  •  {video_codec}  •  {audio_codec}"

    def _add_files(self, paths: list[str]):
        added = False
        for path in paths:
            if path in self.row_map or not os.path.isfile(path):
                continue
            self.files_list.append(path)
            item = QListWidgetItem(self.list_widget)
            row_widget = FileRowWidget(path, self.lang, self._file_details(path))
            row_widget.remove_requested.connect(self._remove_file)
            row_widget.apply_theme(self.colors)
            item.setSizeHint(row_widget.sizeHint())
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, row_widget)
            self.row_map[path] = (item, row_widget)
            added = True
        if added:
            self._update_queue_count()

    def _remove_file(self, file_path: str):
        if self.is_running:
            return
        entry = self.row_map.pop(file_path, None)
        if entry is not None:
            item, _row_widget = entry
            row = self.list_widget.row(item)
            if row >= 0:
                self.list_widget.takeItem(row)
        if file_path in self.files_list:
            self.files_list.remove(file_path)
        self._update_queue_count()

    def _on_clear_list(self):
        if self.is_running:
            QMessageBox.warning(self, self.t["warning"], self.t["clear_running_warning"])
            return
        self.files_list.clear()
        self.row_map.clear()
        self.list_widget.clear()
        self._update_queue_count()
        self.progress_bar.setValue(0)

    def _on_start_conversion(self):
        if self.is_running:
            return
        ffmpeg_bin = find_ffmpeg()
        if not ffmpeg_bin:
            QMessageBox.warning(self, self.t["warning"], self.t["ffmpeg_missing"])
            return
        if not self.files_list:
            QMessageBox.information(self, self.t["info"], self.t["add_files_prompt"])
            return

        convert_video = self.video_checkbox.isChecked()
        v_idx = self.video_codec_combo.currentIndex()
        a_idx = self.audio_codec_combo.currentIndex()
        video_codec = self.video_codecs[v_idx][1] if 0 <= v_idx < len(self.video_codecs) else "mpeg4"
        audio_codec = self.audio_codecs[a_idx][1] if 0 <= a_idx < len(self.audio_codecs) else "pcm_24"
        ext = ".mp4" if video_codec == "mpeg4" else ".mov"

        existing_files = []
        for path in self.files_list:
            out_p = compute_output_path(path, ext, self.output_mode, self.output_custom_dir)
            if os.path.exists(out_p) and os.path.getsize(out_p) > 0:
                existing_files.append(out_p)

        overwrite = False
        if existing_files:
            msg = f"{len(existing_files)} {self.t['output_exists_msg']}\n\n" + "\n".join(existing_files[:5])
            if len(existing_files) > 5:
                msg += self.t["more_files"].format(count=len(existing_files) - 5)

            box = QMessageBox(self)
            box.setWindowTitle(self.t["output_exists_title"])
            box.setText(msg)
            yes_btn = box.addButton(self.t["overwrite_yes"], QMessageBox.ButtonRole.AcceptRole)
            no_btn = box.addButton(self.t["overwrite_no"], QMessageBox.ButtonRole.RejectRole)
            cancel_btn = box.addButton(self.t["cancel"], QMessageBox.ButtonRole.DestructiveRole)
            box.setDefaultButton(no_btn)
            box.exec()

            clicked = box.clickedButton()
            if clicked == cancel_btn:
                return
            overwrite = clicked == yes_btn

        self._launch_worker(ffmpeg_bin, convert_video, video_codec, audio_codec, overwrite)

    def _launch_worker(self, ffmpeg_bin, convert_video, video_codec, audio_codec, overwrite):
        self.is_running = True
        self._set_queue_locked(True)
        self._clear_output_refs()

        self.convert_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.clear_btn.setEnabled(False)
        self.theme_btn.setEnabled(False)
        self.lang_btn.setEnabled(False)
        self.drop_card.setEnabled(False)
        self.video_checkbox.setEnabled(False)
        self.video_codec_combo.setEnabled(False)
        self.audio_codec_combo.setEnabled(False)
        self.output_mode_combo.setEnabled(False)
        self.browse_btn.setEnabled(False)
        self.progress_bar.setValue(0)

        self.worker = ConversionWorker(
            file_queue=list(enumerate(self.files_list)),
            ffmpeg_bin=ffmpeg_bin,
            convert_video=convert_video,
            video_codec=video_codec,
            audio_codec=audio_codec,
            overwrite=overwrite,
            lang=self.lang,
            output_mode=self.output_mode,
            custom_dir=self.output_custom_dir,
        )
        self.worker.progress.connect(self._on_worker_progress)
        self.worker.finished_all.connect(self._on_worker_finished)
        self.worker.start()

    def _on_stop_conversion(self):
        if self.worker and self.worker.isRunning():
            self.stop_btn.setEnabled(False)
            self.worker.cancel()

    def _on_worker_progress(self, idx: int, file_path: str, status: str, output_path: str):
        entry = self.row_map.get(file_path)
        if entry is not None:
            item, row_widget = entry
            state, detail = self._state_from_status(status)
            row_widget.set_status(state, detail)
            if output_path:
                row_widget.set_output_path(output_path)
            self.list_widget.scrollToItem(item)

        total = max(1, len(self.files_list))
        percent = int(round((min(total, idx + 1) / total) * 100))
        self.progress_bar.setValue(percent)

    def _on_worker_finished(self):
        self.is_running = False
        self.worker = None

        self._set_queue_locked(False)

        self.convert_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.clear_btn.setEnabled(True)
        self.theme_btn.setEnabled(True)
        self.lang_btn.setEnabled(True)
        self.drop_card.setEnabled(True)
        self.video_checkbox.setEnabled(True)
        self.audio_codec_combo.setEnabled(True)
        self.output_mode_combo.setEnabled(True)
        self.browse_btn.setEnabled(True)
        self._update_mode_ui(self.video_checkbox.isChecked())


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Media Converter for Resolve")
    app.setDesktopFileName("media-converter-for-resolve")

    appdir = os.environ.get("APPDIR")
    if appdir:
        icon_path = os.path.join(appdir, "media-converter-for-resolve.svg")
        if os.path.isfile(icon_path):
            app.setWindowIcon(QIcon(icon_path))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
