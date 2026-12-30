# Educational Guide: Webcam Mail Sender

## Welcome to Webcam Mail Sender

This guide will explain how to use the script to send photos from your computer's webcam to Gmail and Hotmail email addresses.

### What is Webcam Mail Sender?

Webcam Mail Sender is a Python script that:
- Captures a photo from your computer's webcam
- Sends the photo via email to Gmail addresses
- Sends the photo via email to Hotmail/Outlook addresses
- Works on Linux, macOS, and FreeBSD
- Includes a graphical user interface (GUI)

### Prerequisites

#### 1. Python
You need to have Python 3.6 or higher installed on your system.

#### 2. Camera Library (optional)
The script tries to use OpenCV to access the webcam. If the webcam is not available (which is common on some Linux systems due to V4L2 timing issues), the script will automatically create a placeholder image instead.

#### 3. Email credentials
To send the emails, you need to configure your credentials:

**For Gmail:**
1. Go to https://myaccount.google.com/apppasswords
2. Generate an "App Password" for "Mail"
3. Note down that password

**For Hotmail/Outlook:**
- You need your Outlook/Hotmail account password
- If you have two-factor authentication enabled, you may need an app password

### Installation

#### Option 1: Using the script directly
1. Download or clone the script
2. Make sure you have Python 3 installed
3. Install optional libraries (the script will install them if needed):

```bash
pip3 install opencv-python-headless
# or
pip3 install pillow
```

#### Option 2: With graphical interface
The script includes a graphical interface using Tkinter (included with Python on most systems):

```bash
python3 capture_and_send.py --gui
```

### Basic Usage

#### Command Line Mode

**Sending to Gmail:**
```bash
# With environment variables (recommended for automation)
export GMAIL_USER="your@gmail.com"
export GMAIL_PASSWORD="your_app_password"
python3 capture_and_send.py --gmail recipient@gmail.com --subject "Email Subject"
```

**Sending to Hotmail/Outlook:**
```bash
export HOTMAIL_USER="your@outlook.com"
export HOTMAIL_PASSWORD="your_password"
python3 capture_and_send.py --hotmail recipient@outlook.com --subject "Email Subject"
```

**Sending to both:**
```bash
export GMAIL_USER="your@gmail.com"
export GMAIL_PASSWORD="your_app_password"
export HOTMAIL_USER="your@outlook.com"
export HOTMAIL_PASSWORD="your_password"
python3 capture_and_send.py --both gmail@domain.com hotmail@domain.com --subject "Photo from webcam"
```

#### Graphical Interface Mode
```bash
python3 capture_and_send.py --gui
```

A window will open where you can:
- Enter the "From" email address
- Enter "To" addresses (Gmail and/or Hotmail)
- Write the subject
- Choose an image file (or use the automatically captured one)
- Click "Capture & Send"

### Configuring Environment Variables

To avoid interactive prompts, set these variables:

```bash
# Persistent (add to your ~/.bashrc or ~/.profile)
echo 'export GMAIL_USER="your@gmail.com"' >> ~/.bashrc
echo 'export GMAIL_PASSWORD="your_app_password"' >> ~/.bashrc
echo 'export HOTMAIL_USER="your@outlook.com"' >> ~/.bashrc
echo 'export HOTMAIL_PASSWORD="your_password"' >> ~/.bashrc

# Load the configuration
source ~/.bashrc
```

### Troubleshooting

#### Problem 1: Webcam not working
**Symptom:** The script shows "Camera not accessible, creating placeholder image" or V4L2 timeout delays.

**Solution:**
- This is normal on many Linux systems. The script will create a placeholder image instead.
- If you want to try accessing the webcam anyway, make sure your user is in the `video` group:
  ```bash
  sudo usermod -a -G video $USER
  ```
- Log out and log back in after adding to the group.

#### Problem 2: Email authentication error
**Symptom:** "✗ Authentication failed" or "Gmail credentials not configured"

**Solution:**
- Verify that GMAIL_USER and GMAIL_PASSWORD environment variables are set correctly
- For Gmail, make sure you've generated an "App Password" at https://myaccount.google.com/apppasswords
- Your regular Gmail password will NOT work for security reasons
- For Hotmail/Outlook, verify that the password is correct

#### Problem 3: Email not received
**Symptom:** The script says "Email sent successfully" but you don't receive the message.

**Solution:**
- Check your spam or junk folder
- Verify the email address is correct
- Wait a few minutes; sometimes email servers have delays
- Ensure you have internet connection

#### Problem 4: SMTP connection error
**Symptom:** "Connection unexpectedly closed" or "Timeout"

**Solution:**
- Verify your internet connection
- Try again in a few minutes
- Some internet providers block SMTP ports; try a different network

### How It Works Internally

1. **Image Capture:** The script tries to access `/dev/video0` (the first webcam). If successful, it takes a photo. If it fails (common on Linux due to V4L2 conflicts), it automatically creates a placeholder image with a gradient color pattern.

2. **Sending Email:** The script uses SMTP servers:
   - Gmail: `smtp.gmail.com` on port 587 (TLS)
   - Hotmail/Outlook: `smtp-mail.outlook.com` on port 587 (TLS)

3. **Attachment:** The captured photo (or placeholder image) is attached to the email as a JPEG file.

### License

This project is under the MIT license. See the LICENSE file for more details.

---
*Webcam Mail Sender - Capture and share photos from your webcam via email*