set shell := ["bash", "-uc"]

app_name     := "media-converter-for-resolve"
appdir       := "AppDir"
src          := "media-converter-for-resolve.py"
out_appimage := "Media_Converter_for_Resolve-x86_64.AppImage"
appimagetool := "./appimagetool-x86_64.AppImage"
ffmpeg_src   := "./vendor/ffmpeg"
venv_py      := ".venv/bin/python"
pyinstaller  := ".venv/bin/pyinstaller"

default: appimage
    @echo "✔ PyQt6 AppImage hazır → ./{{out_appimage}}"

venv:
    @uv venv --python 3.12 .venv
    @uv pip install --python {{venv_py}} pyinstaller pyqt6

build-bin:
    @test -x "{{ffmpeg_src}}" || (echo "Hata: ./vendor/ffmpeg bulunamadı" >&2; exit 1)
    @test -x "{{pyinstaller}}" || (echo "Hata: .venv bulunamadı; önce 'just venv' çalıştırın" >&2; exit 1)
    @{{pyinstaller}} --noconfirm --onefile --windowed --name {{app_name}} {{src}}

prepare: build-bin
    @mkdir -p {{appdir}}/usr/bin {{appdir}}/usr/share/applications
    @cp -f dist/{{app_name}} {{appdir}}/usr/bin/{{app_name}}
    @cp -f {{ffmpeg_src}} {{appdir}}/usr/bin/ffmpeg
    @cp -f {{appdir}}/media-converter-for-resolve.desktop {{appdir}}/usr/share/applications/media-converter-for-resolve.desktop
    @chmod +x {{appdir}}/usr/bin/{{app_name}} {{appdir}}/usr/bin/ffmpeg {{appdir}}/AppRun {{appimagetool}}

appimage: prepare
    @ARCH=x86_64 {{appimagetool}} --no-appstream {{appdir}} {{out_appimage}}

clean:
    @rm -rf build dist __pycache__ {{appdir}}/usr/bin/{{app_name}} {{appdir}}/usr/bin/ffmpeg {{out_appimage}}
