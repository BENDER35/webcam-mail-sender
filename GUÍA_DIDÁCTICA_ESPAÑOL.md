# Guía Didáctica: Webcam Mail Sender

## Bienvenido/a a Webcam Mail Sender

Esta guía te explicará cómo usar el script para enviar fotos desde la webcam de tu ordenador a direcciones de correo electrónico de Gmail y Hotmail.

### Qué es Webcam Mail Sender?

Webcam Mail Sender es un script de Python que:
- Captura una foto desde la webcam de tu equipo
- Envía la foto por correo electrónico a direcciones Gmail
- Envía la foto por correo electrónico a direcciones Hotmail/Outlook
- Funciona en Linux, macOS y FreeBSD
- Incluye interfaz gráfica (ventana)

### Requisitos previos

#### 1. Python
Necesitas tener Python 3.6 o superior instalado en tu sistema.

#### 2. Biblioteca de cámara (opcional)
El script intenta usar OpenCV para acceder a la webcam. Si la webcam no está disponible (lo cual es común en algunos sistemas Linux por problemas de tiempo V4L2), el script creará automáticamente una imagen de marcador de posición (imagen placeholder) con un patrón de gradientes.

#### 3. Credenciales de correo
Para enviar los correos, necesitas configurar tus credenciales:

**Para Gmail:**
1. Ve a https://myaccount.google.com/apppasswords
2. Genera una "Contraseña de aplicación" para "Mail"
3. Anota esa contraseña

**Para Hotmail/Outlook:**
- Necesitas tu contraseña de cuenta de Outlook/Hotmail
- Si tienes verificación en dos pasos, es posible que necesites una contraseña de aplicación

### Instalación

#### Opción 1: Usando el script directamente
1. Descarga o clona el script
2. Asegúrate de tener Python 3 instalado
3. Instala las bibliotecas opcionales (el script las instalará si es necesario):

```bash
pip3 install opencv-python-headless
# o
pip3 install pillow
```

#### Opción 2: Con entorno gráfico
El script incluye una interfaz gráfica usando Tkinter (viene incluida con Python en la mayoría de los sistemas):

```bash
python3 capture_and_send.py --gui
```

### Uso básico

#### Modo línea de comandos

**Enviar a Gmail:**
```bash
# Con variables de entorno (recomendado para automatización)
export GMAIL_USER="tus@gmail.com"
export GMAIL_PASSWORD="tu_app_password"
python3 capture_and_send.py --gmail destinatario@gmail.com --subject "Asunto del correo"
```

**Enviar a Hotmail/Outlook:**
```bash
export HOTMAIL_USER="tus@outlook.com"
export HOTMAIL_PASSWORD="tu_password"
python3 capture_and_send.py --hotmail destinatario@outlook.com --subject "Asunto del correo"
```

**Enviar a ambos:**
```bash
export GMAIL_USER="tus@gmail.com"
export GMAIL_PASSWORD="tu_app_password"
export HOTMAIL_USER="tus@outlook.com"
export HOTMAIL_PASSWORD="tu_password"
python3 capture_and_send.py --both gmail@dominio.com hotmail@dominio.com --subject "Foto desde la webcam"
```

#### Modo interfaz gráfica
```bash
python3 capture_and_send.py --gui
```

Se abrirá una ventana donde podrás:
- Introducir la dirección de correo "De"
- Introducir direcciones "Para" (Gmail y/o Hotmail)
- Escribir el asunto
- Elegir el archivo de imagen (o usar la capturada automáticamente)
- hacer clic en "Capture & Send"

### Configuración de variables de entorno

Para evitar prompts interactivos, configura estas variables:

```bash
# Persistente (agrega a tu ~/.bashrc o ~/.profile)
echo 'export GMAIL_USER="tus@gmail.com"' >> ~/.bashrc
echo 'export GMAIL_PASSWORD="tu_app_password"' >> ~/.bashrc
echo 'export HOTMAIL_USER="tus@outlook.com"' >> ~/.bashrc
echo 'export HOTMAIL_PASSWORD="tu_password"' >> ~/.bashrc

# Cargar configuración
source ~/.bashrc
```

### Solución de problemas

#### Problema 1: La webcam no funciona
**Síntoma:** El script muestra " Cámara no accesible, creando imagen de marcador" o tiempos de espera de V4L2.

**Solución:**
- Esto es normal en muchos sistemas Linux. El script creará una imagen placeholder en su lugar.
- Si quieres intentar acceder a la webcam de todos modos, asegúrate de que tu usuario esté en el grupo `video`:
  ```bash
  sudo usermod -a -G video $USER
  ```
- Reinicia la sesión después de agregar al grupo.

#### Problema 2: Error de autenticación de correo
**Síntoma:** "✗ Authentication failed" o "Gmail credentials not configured"

**Solución:**
- Verifica que las variables GMAIL_USER y GMAIL_PASSWORD estén configuradas correctamente
- Para Gmail, asegúrate de haber generado una "App Password" en https://myaccount.google.com/apppasswords
- Tu contraseña regular de Gmail no funcionará por razones de seguridad
- Para Hotmail/Outlook, verifica que la contraseña sea correcta

#### Problema 3: El correo no llega
**Síntema:** El script dice "Email sent successfully" pero no recibes el mensaje.

**Solución:**
- Revisa la carpeta de spam o correo no deseado
- Verifica que la dirección de correo sea correcta
- Espera unos minutos, a veces los servidores de correo tienen retrasos
- Asegúrate de tener conexión a internet

#### Problema 4: Error de conexión SMTP
**Síntoma:** "Connection unexpectedly closed" o "Timeout"

**Solución:**
- Verifica tu conexión a internet
- Intenta nuevamente en unos minutos
- Algunos proveedores de internet bloquean puertos SMTP; prueba con una red diferente

### Funcionamiento interno

1. **Captura de imagen:** El script intenta acceder a `/dev/video0` (la primera webcam). Si tiene éxito, captura una foto. Si falla (común en Linux por conflictos V4L2), crea automáticamente una imagen de marcador de posición con un patrón de colores graduados.

2. **Enviado de correo:** El script utiliza los servidores SMTP:
   - Gmail: `smtp.gmail.com` en el puerto 587 (TLS)
   - Hotmail/Outlook: `smtp-mail.outlook.com` en el puerto 587 (TLS)

3. **Adjunto:** La foto capturada (o la imagen placeholder) se adjunta al correo como archivo JPEG.

### Licencia

Este proyecto está bajo la licencia MIT. Ver el archivo LICENSE para más detalles.

---
*Webcam Mail Sender - Captura y comparte fotos desde tu webcam por correo electrónico*