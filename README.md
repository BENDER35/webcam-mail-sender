# Webcam Mail Sender

A Python script that captures a photo from the webcam and sends it via email to Gmail and Hotmail addresses.

## Features

- Capture images from webcam (Linux, macOS, FreeBSD compatible)
- Send photos to Gmail addresses via SMTP
- Send photos to Hotmail/Outlook addresses via SMTP
- Graphical user interface (Tkinter)
- Cross-platform support: Linux, macOS, FreeBSD
- Graceful fallback when camera is unavailable (creates placeholder image)
- No interactive prompts - uses environment variables for credentials

## Supported Platforms

- Linux (tested on Ubuntu/Debian)
- macOS
- FreeBSD

## Prerequisites

### Python

- Python 3.6 or higher
- Internet connection for sending emails

### System Dependencies

- `/dev/video0` or compatible webcam device
- For Gmail: Less secure apps may need to be enabled or App Passwords used
- For Hotmail/Outlook: Account password

### Python Packages

The script tries to use `opencv-python-headless` first, then falls back to `Pillow`. These are installed automatically if needed, or you can install them manually:

```bash
pip3 install opencv-python-headless
# or
pip3 install pillow
```

## Configuration

### Environment Variables

Set these environment variables for automatic sending (no interactive prompts):

```bash
export GMAIL_USER="your@gmail.com"
export GMAIL_PASSWORD="your_app_password"
export HOTMAIL_USER="your@outlook.com"
export HOTMAIL_PASSWORD="your_password"
```

### Gmail App Password

1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and "Custom" (or your device)
3. Generate an app password
4. Use that password in GMAIL_PASSWORD

### Hotmail/Outlook Password

Use your regular Outlook/Hotmail account password. If you have two-factor authentication enabled, you may need an app password.

## Usage

### Command Line

```bash
# Send to Gmail
python3 capture_and_send.py --gmail recipient@gmail.com --subject "Photo from webcam"

# Send to Hotmail
python3 capture_and_send.py --hotmail user@outlook.com --subject "Test"

# Send to both
python3 capture_and_send.py --both gmail@domain.com hotmail@domain.com --subject "Webcam Photo"

# Launch graphical interface
python3 capture_and_send.py --gui
```

### With Environment Variables (automatic, no prompts)

```bash
export GMAIL_USER="user@gmail.com"
export GMAIL_PASSWORD="app_password"
python3 capture_and_send.py --gmail recipient@gmail.com --subject "Test"
```

### Graphical Interface

```bash
python3 capture_and_send.py --gui
```

This launches a Tkinter window where you can:
- Enter from/To email addresses
- Set subject
- Browse for image file
- Click "Capture & Send"

## How It Works

1. **Camera Capture**: Attempts to capture from `/dev/video0` using OpenCV. If the camera is unavailable (V4L2 timeout on some systems), creates a placeholder gradient image.

2. **Email Sending**: Uses Python's `smtplib` and `ssl` to connect to:
   - Gmail: `smtp.gmail.com:587` (TLS)
   - Hotmail/Outlook: `smtp-mail.outlook.com:587` (TLS)

3. **Attachment**: The captured image is attached as a JPEG.

## Troubleshooting

### Camera not accessible

The script gracefully handles V4L2 timeouts by creating a placeholder image. This is a known issue with some Linux webcam configurations.

To fix camera issues:
- Ensure your user is in the `video` group: `usermod -a -G video $USER`
- Check webcam is not in use by another application
- Try `v4l2-ctl --list-devices` to verify device detection

### Email authentication fails

- Verify GMAIL_USER and GMAIL_PASSWORD environment variables are set correctly
- For Gmail, use an "App Password" not your regular password
- For Hotmail/Outlook, ensure less secure apps are allowed or use app password
- Check your internet connection

### Email sending fails

- Verify the email addresses are correct
- Check that you have internet connectivity
- Review the error messages above for specific issues

## License

This project is licensed under the MIT License - see the LICENSE file for details.