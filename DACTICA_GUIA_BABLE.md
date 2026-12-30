# DACTICA GUÍA BÁBULA

## Benvinguts a Webcam Mail Sender

Esta guía explicará como utilizar o script para enviar fotos desde a webcam do teu ordenador a direións de correo electrónico de Gmail e Hotmail.

###Qué é Webcam Mail Sender?

Webcam Mail Sender é un script de Python que:
- Captura unha foto desde a webcam do teu equipo
- Envia a foto por correu electrónico a dirs de Gmail
- Envia a foto por correu electrónico a dirs de Hotmail/Outlook
- Funciona en Linux, macOS e FreeBSD
- Inclúe unha interfaz gráfica (ventana)

###Requisitos previos

#### 1. Python
Necesitas tenerPython 3.6 ou superior instalado no teu sistema.

#### 2. Biblioteca de cámara (opcional)
O script intenta usar OpenCV para acceder á webcam. Se a webcam non está dispoñible (o que é común nuns sistemas Linux por problemas de tempo V4L2), o script creará automáticamente unha imaxe de marcador de posición.

#### 3. Credenciais de correo
Para enviar os correos, necesitas configurar as túaas credenciais:

**Para Gmail:**
1. Ve a https://myaccount.google.com/apppasswords
2. Xera unha "Contraseña de aplicación" para "Mail"
3. Anota esa contraseña

**Para Hotmail/Outlook:**
- Necesitas a contraseña da túa conta de Hotmail/Outlook
- Se ten verificación en dous pasos, perhaps necesitas unha contraseña de aplicación

###Instalación

#### Opción 1: Usando o script directamente
1. Descarga ou clona o script
2. Asegúrate de ter Python 3 instalado
3. Instala as bibliotecas opcionais (o script las installerá se é necesario):

```bash
pip3 install opencv-python-headless
# ou
pip3 install pillow
```

#### Opción 2: Co entorno gráfico
O script inclúe unha interfaz gráfica usando Tkinter (vinde incluída co Python na maioría dos sistemas):

```bash
python3 capture_and_send.py --gui
```

###Uso básico

#### Modo liña de comandos

**Enviar a Gmail:**
```bash
# Con variables de entorno (recomendado para automatización)
export GMAIL_USER="tus@gmail.com"
export GMAIL_PASSWORD="tu_app_password"
python3 capture_and_send.py --gmail destinatario@gmail.com --subject "Assunto do correo"
```

**Enviar a Hotmail/Outlook:**
```bash
export HOTMAIL_USER="tus@outlook.com"
export HOTMAIL_PASSWORD="tu_password"
python3 capture_and_send.py --hotmail destinatario@outlook.com --subject "Assunto do correo"
```

**Enviar a ambos:**
```bash
export GMAIL_USER="tus@gmail.com"
export GMAIL_PASSWORD="tu_app_password"
export HOTMAIL_USER="tus@outlook.com"
export HOTMAIL_PASSWORD="tu_password"
python3 capture_and_send.py --both gmail@dominio.com hotmail@dominio.com --subject "Foto desde a webcam"
```

#### Modo interfaz gráfica
```bash
python3 capture_and_send.py --gui
```

Abrirase unha xanelaonde podrás:
- Introducir a dirección de Correo "De"
- Introducir dirs "Para" (Gmail e/ou Hotmail)
- Escribir o assunto
- Elegir o ficheiro de imaxe (ou usar a capturada automáticamente)
- Clicar en "Capture & Send"

###Configuración de variables de entorno

Para evitar prompts interactivos, configuraestas variables:

```bash
# Persistente (anha a túa ~/.bashrc ou ~/.profile)
echo 'export GMAIL_USER="tus@gmail.com"' >> ~/.bashrc
echo 'export GMAIL_PASSWORD="tu_app_password"' >> ~/.bashrc
echo 'export HOTMAIL_USER="tus@outlook.com"' >> ~/.bashrc
echo 'export HOTMAIL_PASSWORD="tu_password"' >> ~/.bashrc

# Cargar configuración
source ~/.bashrc
```

###Resolución de problemas

#### Problema 1: A webcam non funciona
**Sintoma:** O script mostrou " Cámara non accesible, creando imaxe de marcador" ou tempos de espera de V4L2.

**Solución:**
- Esto é normal nun moitos sistemas Linux. O script creará unha imaxe de marcador en seu lugar.
- Se quer tentar acceder á webcam de calquera forma, asegúrate de que o teu usuario está no grupo `video`:
  ```bash
  sudo usermod -a -G video $USER
  ```
- Remar e remar despois de engadir ao grupo.

#### Problema 2: Error de autorización de correo
**Sintoma:** "✗ Authentication failed" ou "Gmail credentials not configured"

**Solución:**
- Verifica que as variables de entorno GMAIL_USER e GMAIL_PASSWORD están configuradas correctamente
- Para Gmail, asegúrate de haber xerado unha "App Password" en https://myaccount.google.com/apppasswords
- A contraseña regular de Gmail non funcionará por razóns de seguridade
- Para Hotmail/Outlook, verifica que a contraseña é correcta

#### Problema 3: O correo non chega
**Sintoma:** O script dic "Email sent successfully" pero non recibes o mensaxe.

**Solución:**
- Revisa a carpeta de spam ou correo no deseado
- Verifica que a dirección de correo sea correcta
- Espere uns minutos; às veces os servidos de correo tienen retrasos
- Asúmrate de ter conexión a internet

#### Problema 4: Erro de conexión SMTP
**Sintoma:** "Connection unexpectedly closed" ou "Timeout"

**Solución:**
- Verifica a túa conexión a internet
- Inténtalo de novo uns minutos después
- Alguns proveedores de internet bloquean os ports SMTP; prova co proxecto de rede diferente

### Funcionamento interno

1. **Captura de imaxe:** O script intenta acceder a `/dev/video0` (a primeira webcam). Se ten éxito, fai unha foto. Se falla (común en Linux por conflictos V4L2), crea automáticamente unha imaxe de marcador de posición con un patrón de colores graduados.

2. **Envoi de correo:** O script utiliza servidores SMTP:
   - Gmail: `smtp.gmail.com` no porto 587 (TLS)
   - Hotmail/Outlook: `smtp-mail.outlook.com` no porto 587 (TLS)

3. **Adxelado:** A foto captada (ou a imaxe de marcador) adjáñase ao correo como ficheiro JPEG.

###Licenza

Este proxy está baixo a licenza MIT. Ver o archivo LICENSE para máis detalles.

---
*Webcam Mail Sender - Captura e comparte fotos desde a túa webcam por correu electrónico*