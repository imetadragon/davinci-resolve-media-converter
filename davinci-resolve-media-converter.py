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
    "pt": {
        "window_title": "Conversor de Mídia DaVinci Resolve",
        "drop_title": "Arraste os arquivos de mídia aqui",
        "drop_subtitle": "ou clique para selecionar (.mp4, .mov, .mkv)",
        "select_files": "Selecionar Vídeos",
        "mode_video": "Vídeo + Áudio Recodificados",
        "mode_audio": "Apenas Áudio (Cópia de Fluxo)",
        "clear_list": "Limpar Lista",
        "queue_title": "Fila de Conversão",
        "empty_queue": "Nenhum arquivo adicionado ainda",
        "settings_group": "Configurações de Codificação",
        "video_checkbox": "Recodificar Vídeo",
        "video_subtitle": "Recodifica o fluxo de vídeo para o formato escolhido",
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
        "output_exists_msg": "arquivos de saída já existem em ./output/:\n\nDeseja sobrescrever os arquivos existentes?",
        "output_exists_title": "Arquivos de Saída Existentes",
        "remove_tooltip": "Remover da lista",
        "overwrite_yes": "Sobrescrever",
        "overwrite_no": "Pular",
        "cancel": "Cancelar",
        "ok": "OK",
        "more_files": "\n...e mais {count} arquivos.",
    },
    "it": {
        "window_title": "Convertitore Media DaVinci Resolve",
        "drop_title": "Trascina qui i file multimediali",
        "drop_subtitle": "oppure clicca per sfogliare (.mp4, .mov, .mkv)",
        "select_files": "Seleziona file video",
        "mode_video": "Video + Audio ricodificati",
        "mode_audio": "Solo audio (Copia flusso)",
        "clear_list": "Svuota elenco",
        "queue_title": "Coda di conversione",
        "empty_queue": "Nessun file aggiunto",
        "settings_group": "Impostazioni di codifica",
        "video_checkbox": "Ricodifica video",
        "video_subtitle": "Ricodifica il flusso video nel formato scelto",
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
        "output_exists_msg": "file di output esistono già in ./output/:\n\nVuoi sovrascrivere i file esistenti?",
        "output_exists_title": "File di output esistenti",
        "remove_tooltip": "Rimuovi dall'elenco",
        "overwrite_yes": "Sovrascrivi",
        "overwrite_no": "Salta",
        "cancel": "Annulla",
        "ok": "OK",
        "more_files": "\n...e altri {count} file.",
    },
    "pl": {
        "window_title": "Konwerter Mediów DaVinci Resolve",
        "drop_title": "Upuść pliki multimedialne tutaj",
        "drop_subtitle": "lub kliknij, aby wybrać (.mp4, .mov, .mkv)",
        "select_files": "Wybierz pliki wideo",
        "mode_video": "Wideo + Audio (ponowne kodowanie)",
        "mode_audio": "Tylko audio (kopia strumienia)",
        "clear_list": "Wyczyść listę",
        "queue_title": "Kolejka konwersji",
        "empty_queue": "Nie dodano jeszcze plików",
        "settings_group": "Ustawienia kodowania",
        "video_checkbox": "Koduj ponownie wideo",
        "video_subtitle": "Koduje strumień wideo do wybranego formatu",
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
        "output_exists_msg": "plików wyjściowych już istnieje w katalogach ./output/:\n\nCzy chcesz nadpisać istniejące pliki?",
        "output_exists_title": "Pliki wyjściowe już istnieją",
        "remove_tooltip": "Usuń z listy",
        "overwrite_yes": "Nadpisz",
        "overwrite_no": "Pomiń",
        "cancel": "Anuluj",
        "ok": "OK",
        "more_files": "\n...i jeszcze {count} plików.",
    },
    "ru": {
        "window_title": "Медиаконвертер DaVinci Resolve",
        "drop_title": "Перетащите медиафайлы сюда",
        "drop_subtitle": "или нажмите для выбора (.mp4, .mov, .mkv)",
        "select_files": "Выбрать видеофайлы",
        "mode_video": "Перекодирование видео и аудио",
        "mode_audio": "Только аудио (копия видеопотока)",
        "clear_list": "Очистить список",
        "queue_title": "Очередь конвертации",
        "empty_queue": "Файлы ещё не добавлены",
        "settings_group": "Параметры кодирования",
        "video_checkbox": "Перекодировать видео",
        "video_subtitle": "Перекодирует видеопоток в выбранный формат",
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
        "output_exists_msg": "выходных файлов уже существуют в папках ./output/:\n\nПерезаписать существующие файлы?",
        "output_exists_title": "Файлы уже существуют",
        "remove_tooltip": "Удалить из списка",
        "overwrite_yes": "Перезаписать",
        "overwrite_no": "Пропустить",
        "cancel": "Отмена",
        "ok": "ОК",
        "more_files": "\n...и ещё {count} файлов.",
    },
    "uk": {
        "window_title": "Медіаконвертер DaVinci Resolve",
        "drop_title": "Перетягніть медіафайли сюди",
        "drop_subtitle": "або натисніть для вибору (.mp4, .mov, .mkv)",
        "select_files": "Вибрати відеофайли",
        "mode_video": "Перекодування відео та аудіо",
        "mode_audio": "Лише аудіо (копіювання відео)",
        "clear_list": "Очистити список",
        "queue_title": "Черга конвертації",
        "empty_queue": "Файли ще не додано",
        "settings_group": "Параметри кодування",
        "video_checkbox": "Перекодувати відео",
        "video_subtitle": "Перекодовує відеопотік у вибраний формат",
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
        "output_exists_msg": "вихідних файлів уже існують у теках ./output/:\n\nПерезаписати наявні файли?",
        "output_exists_title": "Вихідні файли вже існують",
        "remove_tooltip": "Видалити зі списку",
        "overwrite_yes": "Перезаписати",
        "overwrite_no": "Пропустити",
        "cancel": "Скасувати",
        "ok": "Гаразд",
        "more_files": "\n...і ще {count} файлів.",
    },
    "zh": {
        "window_title": "DaVinci Resolve 媒体转换器",
        "drop_title": "将媒体文件拖放到此处",
        "drop_subtitle": "或点击选择文件 (.mp4, .mov, .mkv)",
        "select_files": "选择视频文件",
        "mode_video": "视频 + 音频重新编码",
        "mode_audio": "仅音频（视频流直接复制）",
        "clear_list": "清空列表",
        "queue_title": "转换队列",
        "empty_queue": "尚未添加文件",
        "settings_group": "编码设置",
        "video_checkbox": "重新编码视频",
        "video_subtitle": "将视频流重新编码为所选格式",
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
        "output_exists_msg": "个输出文件已存在于 ./output/ 目录中：\n\n是否覆盖现有文件？",
        "output_exists_title": "输出文件已存在",
        "remove_tooltip": "从列表中移除",
        "overwrite_yes": "覆盖",
        "overwrite_no": "跳过",
        "cancel": "取消",
        "ok": "确定",
        "more_files": "\n...还有 {count} 个文件。",
    },
    "ja": {
        "window_title": "DaVinci Resolve メディアコンバーター",
        "drop_title": "ここにメディアファイルをドロップ",
        "drop_subtitle": "またはクリックして選択 (.mp4, .mov, .mkv)",
        "select_files": "動画ファイルを選択",
        "mode_video": "映像 + 音声を再エンコード",
        "mode_audio": "音声のみ（映像はストリームコピー）",
        "clear_list": "リストをクリア",
        "queue_title": "変換キュー",
        "empty_queue": "ファイルが追加されていません",
        "settings_group": "エンコード設定",
        "video_checkbox": "映像も再エンコードする",
        "video_subtitle": "選択した形式で映像ストリームを再エンコードします",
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
        "output_exists_msg": "個の出力ファイルが ./output/ に既に存在します：\n\n既存のファイルを上書きしますか？",
        "output_exists_title": "出力ファイルが既に存在します",
        "remove_tooltip": "リストから削除",
        "overwrite_yes": "上書き",
        "overwrite_no": "スキップ",
        "cancel": "キャンセル",
        "ok": "OK",
        "more_files": "\n...他 {count} 件のファイル。",
    },
    "ko": {
        "window_title": "DaVinci Resolve 미디어 변환기",
        "drop_title": "여기에 미디어 파일을 끌어다 놓으세요",
        "drop_subtitle": "또는 클릭하여 파일 선택 (.mp4, .mov, .mkv)",
        "select_files": "비디오 파일 선택",
        "mode_video": "비디오 + 오디오 재인코딩",
        "mode_audio": "오디오만 변환 (비디오 스트림 복사)",
        "clear_list": "목록 지우기",
        "queue_title": "변환 대기열",
        "empty_queue": "추가된 파일이 없습니다",
        "settings_group": "인코딩 설정",
        "video_checkbox": "비디오도 재인코딩",
        "video_subtitle": "선택한 형식으로 비디오 스트림을 다시 인코딩합니다",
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
        "output_exists_msg": "개의 출력 파일이 ./output/ 폴더에 이미 존재합니다:\n\n기존 파일을 덮어쓰시겠습니까?",
        "output_exists_title": "출력 파일이 이미 존재함",
        "remove_tooltip": "목록에서 제거",
        "overwrite_yes": "덮어쓰기",
        "overwrite_no": "건너뛰기",
        "cancel": "취소",
        "ok": "확인",
        "more_files": "\n...외 {count}개 파일.",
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

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_propagate_natural_height(True)
        scrolled.set_propagate_natural_width(True)
        scrolled.set_max_content_height(320)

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

        scrolled.set_child(menu_box)
        popover.set_child(scrolled)

        menu_btn = Gtk.MenuButton()
        menu_btn.set_icon_name("preferences-desktop-locale-symbolic")
        menu_btn.set_popover(popover)
        menu_btn.add_css_class("flat")
        menu_btn.set_tooltip_text(self.t["lang_tooltip"])
        return menu_btn

    def _refresh_language_menu_selection(self):
        for code, (_btn, lbl, check_icon) in self.lang_menu_buttons.items():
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
                # Gtk.ListBox, GtkListBoxRow olmayan çocukları örtük olarak sarar.
                # Bu sarma işlemini açıkça yapıyoruz ki silme/scroll_to işlemleri
                # gerçek listbox çocuğu üzerinden çalışsın.
                list_row = Gtk.ListBoxRow()
                list_row.set_child(row_widget)
                list_row.set_activatable(False)
                self.list_box.append(list_row)
                self.row_map[path] = row_widget
                added = True
        if added:
            self._update_queue_count()

    def _remove_file(self, file_path: str):
        if self.is_running:
            return
        row_widget = self.row_map.pop(file_path, None)
        if row_widget is not None:
            parent = row_widget.get_parent()
            if parent is self.list_box:
                # Parent zaten ListBox ise (sarma yoksa) doğrudan widget'ı sil.
                self.list_box.remove(row_widget)
            elif parent is not None:
                # Normal durum: parent, GtkListBoxRow sarmalayıcısıdır.
                self.list_box.remove(parent)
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
            # Gtk.ListBox.scroll_to, GtkListBoxRow bekler.
            list_row = row_widget.get_parent()
            if isinstance(list_row, Gtk.ListBoxRow):
                self.list_box.scroll_to(list_row, Gtk.ListScrollFlags.NONE, None)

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
