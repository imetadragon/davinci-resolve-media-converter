#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DaVinci Resolve Medya Dönüştürücü (PyQt6 - Modern Libadwaita/GTK4 Esintili Arayüz)
"""

import json
import os
import shutil
import subprocess
import sys
import time

from PyQt6.QtCore import (
    QLocale,
    QStandardPaths,
    Qt,
    QThread,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QAction,
    QActionGroup,
    QColor,
    QDragEnterEvent,
    QDropEvent,
    QIcon,
    QPalette,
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
    app_dir = os.path.join(base_dir, "davinci-resolve-media-converter")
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
    progress = pyqtSignal(int, str, str)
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
    ):
        super().__init__()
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

            folder, filename = os.path.split(file_path)
            name, _ = os.path.splitext(filename)

            output_dir = os.path.join(folder, "output")
            os.makedirs(output_dir, exist_ok=True)

            ext = ".mp4" if self.video_codec == "mpeg4" else ".mov"
            output_path = os.path.join(output_dir, f"{name}{ext}")

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0 and not self.overwrite:
                self.progress.emit(idx, file_path, self.t["skipped"])
                continue

            self.progress.emit(idx, file_path, self.t["converting"])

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
                        self.progress.emit(idx, file_path, self.t["cancelled"])
                        self.finished_all.emit()
                        return
                    time.sleep(0.1)

                if self.process.returncode == 0 and os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    self.progress.emit(idx, file_path, self.t["completed"])
                else:
                    if os.path.exists(output_path):
                        try:
                            os.remove(output_path)
                        except Exception:
                            pass
                    _, stderr_data = self.process.communicate()
                    err_msg = stderr_data.splitlines()[-1] if stderr_data else self.t["error_ffmpeg"]
                    self.progress.emit(idx, file_path, f"{self.t['error_prefix']}{err_msg[:40]}")
            except Exception as e:
                if os.path.exists(output_path):
                    try:
                        os.remove(output_path)
                    except Exception:
                        pass
                self.progress.emit(idx, file_path, f"{self.t['error_prefix']}{str(e)[:40]}")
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
        if self.isEnabled() and event.mimeData().hasUrls():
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
        self.setProperty("dragActive", False)
        self.style().unpolish(self)
        self.style().polish(event and self)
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

    def __init__(self, file_path: str, lang: str, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self.current_status = self.t["waiting"]
        self.is_initial_waiting = True

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 10, 10)
        layout.setSpacing(12)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        self.title_label = QLabel(os.path.basename(file_path))
        self.title_label.setObjectName("rowTitle")
        self.title_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        self.status_label = QLabel(f"⏳ {self.current_status}")
        self.status_label.setObjectName("rowStatus")

        text_col.addWidget(self.title_label)
        text_col.addWidget(self.status_label)

        self.remove_btn = QToolButton()
        self.remove_btn.setText("✕")
        self.remove_btn.setObjectName("rowRemoveBtn")
        self.remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.remove_btn.setToolTip(self.t["remove_tooltip"])
        self.remove_btn.clicked.connect(lambda: self.remove_requested.emit(self.file_path))

        layout.addLayout(text_col, 1)
        layout.addWidget(self.remove_btn)

    def set_status(self, status_text: str):
        self.is_initial_waiting = False
        self.current_status = status_text
        self.status_label.setText(status_text)

    def set_remove_enabled(self, enabled: bool):
        self.remove_btn.setEnabled(enabled)

    def update_language(self, lang: str):
        self.t = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        self.remove_btn.setToolTip(self.t["remove_tooltip"])
        if self.is_initial_waiting:
            self.current_status = self.t["waiting"]
            self.status_label.setText(f"⏳ {self.current_status}")
        else:
            self.status_label.setText(self.current_status)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings_data = self._load_settings_file()
        saved_lang = _normalize_lang_code(self.settings_data.get("language"))
        self.lang = saved_lang if saved_lang else detect_system_language()
        self.t = TRANSLATIONS[self.lang]

        self.files_list: list[str] = []
        self.row_map: dict[str, tuple[QListWidgetItem, FileRowWidget]] = {}
        self.lang_actions: dict[str, QAction] = {}
        self.worker: ConversionWorker | None = None
        self.is_running = False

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
        self.resize(660, 700)
        self.setMinimumSize(540, 560)
        self.setAcceptDrops(True)

        self._build_ui()
        self._apply_adwaita_style()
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
            "convert_video": self.video_checkbox.isChecked(),
            "video_codec": self.video_codecs[v_idx][1] if 0 <= v_idx < len(self.video_codecs) else "mpeg4",
            "audio_codec": self.audio_codecs[a_idx][1] if 0 <= a_idx < len(self.audio_codecs) else "pcm_24",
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

        # Libadwaita tarzı üst bar
        header = QFrame()
        header.setObjectName("headerBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(18, 12, 14, 12)
        header_layout.setSpacing(10)

        header_spacer = QWidget()
        header_spacer.setFixedWidth(34)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.header_title = QLabel()
        self.header_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_title.setObjectName("headerTitle")

        self.header_subtitle = QLabel()
        self.header_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_subtitle.setObjectName("headerSubtitle")

        title_col.addWidget(self.header_title)
        title_col.addWidget(self.header_subtitle)

        # Dil menüsü butonu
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

        header_layout.addWidget(header_spacer)
        header_layout.addLayout(title_col, 1)
        header_layout.addWidget(self.lang_btn)
        root.addWidget(header)

        # İçerik alanı
        content = QVBoxLayout()
        content.setContentsMargins(20, 18, 20, 20)
        content.setSpacing(14)

        # Sürükle-bırak kartı
        self.drop_card = DropCard()
        self.drop_card.clicked.connect(self._on_open_file_dialog)
        self.drop_card.files_dropped.connect(self._add_files)
        content.addWidget(self.drop_card)

        # Ayarlar kartı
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

        self.video_sub_lbl = QLabel()
        self.video_sub_lbl.setObjectName("captionLabel")
        self.video_sub_lbl.setContentsMargins(26, 0, 0, 0)

        video_left.addWidget(self.video_checkbox)
        video_left.addWidget(self.video_sub_lbl)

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

        content.addWidget(settings_card)

        # Kuyruk başlığı
        queue_header = QHBoxLayout()
        self.queue_title_lbl = QLabel()
        self.queue_title_lbl.setObjectName("sectionHeading")

        self.clear_btn = QPushButton()
        self.clear_btn.setObjectName("flatBtn")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self._on_clear_list)

        queue_header.addWidget(self.queue_title_lbl, 1)
        queue_header.addWidget(self.clear_btn)
        content.addLayout(queue_header)

        # Kuyruk kartı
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

        # İlerleme çubuğu
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%p%")
        self.progress_bar.setTextVisible(True)
        content.addWidget(self.progress_bar)

        # Alt aksiyon butonları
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

    def _apply_adwaita_style(self):
        # Sistem koyu temasına göre Libadwaita esintili palet
        palette = self.palette()
        is_dark = palette.color(QPalette.ColorRole.Window).lightness() < 128

        if is_dark:
            bg = "#242424"
            header_bg = "#303030"
            card_bg = "#303030"
            card_border = "#424242"
            fg = "#ffffff"
            muted = "#b0b0b0"
            sep = "#454545"
            hover = "#3a3a3a"
            accent = "#3584e4"
            accent_hover = "#4d94e8"
            danger = "#c01c28"
            danger_hover = "#e01b24"
            drop_bg = "#2b2b2b"
            drop_hover_bg = "rgba(53, 132, 228, 0.14)"
        else:
            bg = "#fafafa"
            header_bg = "#ebebeb"
            card_bg = "#ffffff"
            card_border = "#e0e0e0"
            fg = "#242424"
            muted = "#6e6e6e"
            sep = "#e6e6e6"
            hover = "#f2f2f2"
            accent = "#3584e4"
            accent_hover = "#1c71d8"
            danger = "#e01b24"
            danger_hover = "#c01c28"
            drop_bg = "#f4f4f4"
            drop_hover_bg = "rgba(53, 132, 228, 0.08)"

        self.setStyleSheet(
            f"""
            QWidget#centralRoot {{
                background-color: {bg};
                color: {fg};
                font-size: 13px;
            }}
            QFrame#headerBar {{
                background-color: {header_bg};
                border-bottom: 1px solid {card_border};
            }}
            QLabel#headerTitle {{
                font-size: 14px;
                font-weight: 700;
                color: {fg};
            }}
            QLabel#headerSubtitle[mode="video"] {{
                font-size: 11px;
                font-weight: 600;
                color: #e08600;
            }}
            QLabel#headerSubtitle[mode="audio"] {{
                font-size: 11px;
                font-weight: 600;
                color: #26a269;
            }}
            QToolButton#headerIconBtn {{
                background: transparent;
                border: none;
                border-radius: 8px;
                padding: 6px 8px;
                font-size: 15px;
                color: {fg};
            }}
            QToolButton#headerIconBtn:hover {{
                background-color: {hover};
            }}
            QToolButton#headerIconBtn::menu-indicator {{
                image: none;
            }}
            QFrame#dropCard {{
                background-color: {drop_bg};
                border: 1px dashed {muted};
                border-radius: 14px;
            }}
            QFrame#dropCard:hover, QFrame#dropCard[dragActive="true"] {{
                border: 1.5px dashed {accent};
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
                border-radius: 12px;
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
            QComboBox {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {card_border};
                border-radius: 8px;
                padding: 6px 10px;
            }}
            QComboBox:disabled {{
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
            QToolButton#rowRemoveBtn {{
                background: transparent;
                border: none;
                border-radius: 14px;
                width: 28px;
                height: 28px;
                color: {muted};
                font-size: 13px;
            }}
            QToolButton#rowRemoveBtn:hover {{
                background-color: {hover};
                color: {danger};
            }}
            QPushButton#flatBtn {{
                background: transparent;
                border: none;
                border-radius: 8px;
                padding: 5px 10px;
                font-weight: 600;
                color: {accent};
            }}
            QPushButton#flatBtn:hover {{
                background-color: {drop_hover_bg};
            }}
            QProgressBar {{
                background-color: {card_bg};
                border: 1px solid {card_border};
                border-radius: 9px;
                height: 18px;
                text-align: center;
                font-size: 11px;
                font-weight: 600;
                color: {fg};
            }}
            QProgressBar::chunk {{
                background-color: {accent};
                border-radius: 8px;
            }}
            QPushButton#primaryPillBtn {{
                background-color: {accent};
                color: #ffffff;
                border: none;
                border-radius: 21px;
                font-weight: 700;
                font-size: 14px;
                padding: 0 20px;
            }}
            QPushButton#primaryPillBtn:hover {{
                background-color: {accent_hover};
            }}
            QPushButton#primaryPillBtn:disabled {{
                opacity: 0.55;
            }}
            QPushButton#destructivePillBtn {{
                background-color: {danger};
                color: #ffffff;
                border: none;
                border-radius: 21px;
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
                border: 1px solid {card_border};
            }}
            QMenu#langMenu {{
                background-color: {card_bg};
                color: {fg};
                border: 1px solid {card_border};
                border-radius: 10px;
                padding: 4px;
            }}
            QMenu#langMenu::item {{
                padding: 6px 24px 6px 12px;
                border-radius: 6px;
            }}
            QMenu#langMenu::item:selected {{
                background-color: {drop_hover_bg};
                color: {accent};
            }}
            """
        )

    def dragEnterEvent(self, event: QDragEnterEvent):
        if not self.is_running and event.mimeData().hasUrls():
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

    def _refresh_language_checks(self):
        for code, action in self.lang_actions.items():
            action.setChecked(code == self.lang)

    def _update_mode_ui(self, video_enabled: bool):
        self.video_codec_combo.setEnabled(video_enabled and not self.is_running)
        mode_text = self.t["mode_video"] if video_enabled else self.t["mode_audio"]
        self.header_subtitle.setText(mode_text)
        self.header_subtitle.setProperty("mode", "video" if video_enabled else "audio")
        self.header_subtitle.style().unpolish(self.header_subtitle)
        self.header_subtitle.style().polish(self.header_subtitle)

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

    def _on_video_toggled(self, checked: bool):
        self._update_mode_ui(checked)
        self._save_settings()

    def _on_option_changed(self, _index: int):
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
        self.header_title.setText(self.t["window_title"])
        self.lang_btn.setToolTip(self.t["lang_tooltip"])
        self.drop_card.title_label.setText(self.t["drop_title"])
        self.drop_card.subtitle_label.setText(self.t["drop_subtitle"])
        self.settings_group_lbl.setText(self.t["settings_group"])
        self.video_checkbox.setText(self.t["video_checkbox"])
        self.video_sub_lbl.setText(self.t["video_subtitle"])
        self.audio_codec_label.setText(self.t["audio_codec_label"])
        self.clear_btn.setText(self.t["clear_list"])
        self.empty_label.setText(self.t["empty_queue"])
        self.convert_btn.setText(self.t["convert_btn"])
        self.stop_btn.setText(self.t["stop_btn"])

        self._populate_combos()
        self._update_mode_ui(self.video_checkbox.isChecked())
        self._update_queue_count()
        for _item, row_widget in self.row_map.values():
            row_widget.update_language(self.lang)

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

    def _add_files(self, paths: list[str]):
        added = False
        for path in paths:
            if path not in self.files_list and os.path.isfile(path):
                self.files_list.append(path)
                item = QListWidgetItem(self.list_widget)
                row_widget = FileRowWidget(path, self.lang)
                row_widget.remove_requested.connect(self._remove_file)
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
            folder, filename = os.path.split(path)
            name, _ = os.path.splitext(filename)
            out_p = os.path.join(folder, "output", f"{name}{ext}")
            if os.path.exists(out_p) and os.path.getsize(out_p) > 0:
                existing_files.append(f"./output/{name}{ext}")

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
        for _item, row_widget in self.row_map.values():
            row_widget.set_remove_enabled(False)

        self.convert_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.clear_btn.setEnabled(False)
        self.lang_btn.setEnabled(False)
        self.drop_card.setEnabled(False)
        self.video_checkbox.setEnabled(False)
        self.video_codec_combo.setEnabled(False)
        self.audio_codec_combo.setEnabled(False)
        self.progress_bar.setValue(0)

        self.worker = ConversionWorker(
            file_queue=list(enumerate(self.files_list)),
            ffmpeg_bin=ffmpeg_bin,
            convert_video=convert_video,
            video_codec=video_codec,
            audio_codec=audio_codec,
            overwrite=overwrite,
            lang=self.lang,
        )
        self.worker.progress.connect(self._on_worker_progress)
        self.worker.finished_all.connect(self._on_worker_finished)
        self.worker.start()

    def _on_stop_conversion(self):
        if self.worker and self.worker.isRunning():
            self.stop_btn.setEnabled(False)
            self.worker.cancel()

    def _on_worker_progress(self, idx: int, file_path: str, status: str):
        entry = self.row_map.get(file_path)
        if entry is not None:
            item, row_widget = entry
            row_widget.set_status(status)
            self.list_widget.scrollToItem(item)

        total = max(1, len(self.files_list))
        percent = int(round((min(total, idx + 1) / total) * 100))
        self.progress_bar.setValue(percent)

    def _on_worker_finished(self):
        self.is_running = False
        self.worker = None

        for _item, row_widget in self.row_map.values():
            row_widget.set_remove_enabled(True)

        self.convert_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.clear_btn.setEnabled(True)
        self.lang_btn.setEnabled(True)
        self.drop_card.setEnabled(True)
        self.video_checkbox.setEnabled(True)
        self.audio_codec_combo.setEnabled(True)
        self._update_mode_ui(self.video_checkbox.isChecked())


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("DaVinci Resolve Media Converter")
    app.setDesktopFileName("davinci-converter")

    appdir = os.environ.get("APPDIR")
    if appdir:
        icon_path = os.path.join(appdir, "davinci-converter.svg")
        if os.path.isfile(icon_path):
            app.setWindowIcon(QIcon(icon_path))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
