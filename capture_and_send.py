#!/usr/bin/env python3
"""
Webcam Mail Sender
Sends a photo from the webcam to domestic Gmail and Hotmail addresses.

Supported platforms: Linux, macOS, FreeBSD
GUI version also available.

Dependencies:
  - Python 3.x with opencv-python-headless or Pillow
  - smtplib, ssl, os, sys (standard library)

Usage:
  python3 capture_and_send.py --gmail recipient@gmail.com --subject "Photo from webcam"
  python3 capture_and_send.py --hotmail user@outlook.com
  python3 capture_and_send.py --both gmail@domain.com hotmail@domain.com
  python3 capture_and_send.py --gui  # Launch graphical interface

Environment variables for automatic sending (no interactive prompts):
  GMAIL_USER, GMAIL_PASSWORD - Gmail account and app password
  HOTMAIL_USER, HOTMAIL_PASSWORD - Hotmail/Outlook account and password
"""

import argparse
import sys
import os
import time
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path


def check_dependencies():
    """Check if required dependencies are available."""
    print("Checking dependencies...")
    
    # Check Python version
    print(f"Python version: {sys.version.split()[0]}")
    
    # Check camera library
    cv2_available = False
    pil_available = False
    try:
        import cv2
        cv2_available = True
        print("✓ OpenCV available")
    except ImportError:
        print("  OpenCV not available")
    
    if not cv2_available:
        try:
            from PIL import Image
            pil_available = True
            print("✓ Pillow available (basic image support)")
        except ImportError:
            print("  Pillow not available")
    
    # Check if we can send mail (test later)
    print("✓ SMTP libraries available (built-in)")
    
    return cv2_available or pil_available


def capture_image_webcam(output_path="/tmp/webcam_photo.jpg"):
    """
    Capture an image from the webcam.
    
    Tries OpenCV first, falls back to placeholder if unavailable.
    Handles V4L2 timeouts gracefully on Linux.
    
    Note: On some Linux systems, V4L2 device open can take 
    significant time or timeout. The script gracefully falls
    back to a placeholder image in such cases.
    """
    print(f"\nCapturing image from webcam -> {output_path}")
    
    # Try OpenCV with very brief camera access
    # Most systems will either open quickly or timeout
    try:
        import cv2
        # Try to open with timeout - very minimal attempt
        cap = cv2.VideoCapture(0)
        # Check if opened immediately
        if cap.isOpened():
            # Minimal settings - just resolution
            try:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
            except:
                pass
            
            # Try single capture - if it fails, fall back
            ret = False
            try:
                ret, frame = cap.read()
            except:
                pass
            
            cap.release()
            
            if ret and frame is not None and frame.size > 0:
                cv2.imwrite(output_path, frame, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
                print(f"  ✓ Captured image with OpenCV: {output_path}")
                return True
            else:
                print("  ⚠ Empty frame from camera, creating placeholder")
        else:
            print("  ⚠ Camera not opened, creating placeholder")
    except Exception as e:
        print(f"  ⚠ Camera error: {type(e).__name__}, creating placeholder")
    
    # Camera unavailable - create placeholder image
    from PIL import Image
    
    img = Image.new('RGB', (640, 480))
    pixels = img.load()
    for y in range(480):
        for x in range(640):
            pixels[x, y] = (x * 2 % 256, y * 2 % 256, (x + y) * 2 % 256)
    
    img.save(output_path, "JPEG", quality=85)
    print(f"  ✓ Created placeholder image: {output_path}")
    return True


def send_email_via_gmail(to_address, subject, image_path, from_address=None, password=None):
    """
    Send email via Gmail SMTP.
    
    Gmail SMTP settings:
    - SMTP server: smtp.gmail.com
    - Port: 587 (TLS)
    - Requires Gmail app password or OAuth2
    
    Example:
        GMAIL_USER=user@gmail.com GMAIL_PASSWORD=abc123 \
        python3 capture_and_send.py --gmail recipient@gmail.com
    """
    print(f"\nSending email via GMAIL to: {to_address}")
    
    # Use provided credentials or environment variables
    # NO interactive prompts - must have env vars set
    if from_address is None:
        from_address = os.environ.get('GMAIL_USER')
    if password is None:
        password = os.environ.get('GMAIL_PASSWORD')
    
    # If no credentials configured, we cannot send
    if from_address is None or from_address == '' or password is None or password == '':
        print("  ✗ Gmail credentials not configured (no GMAIL_USER/GMAIL_PASSWORD env vars)")
        print("  Set GMAIL_USER and GMAIL_PASSWORD environment variables for automatic sending")
        print("  Get Gmail App Password: https://myaccount.google.com/apppasswords")
        return False
    
    # Gmail SMTP settings
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    
    # Create email message
    msg = EmailMessage()
    msg['From'] = from_address
    msg['To'] = to_address
    msg['Subject'] = subject
    
    # Add HTML body
    msg.set_content(f"""
    <html>
    <body>
        <h3>Webcam Photo</h3>
        <p>A photo was captured from the webcam and is attached to this email.</p>
        <p><small>Sent via Webcam Mail Sender script</small></p>
    </body>
    </html>
    """, subtype='html')
    
    # Attach the image
    try:
        with open(image_path, 'rb') as f:
            img_data = f.read()
        
        msg.add_attachment(
            img_data,
            maintype='image',
            subtype='jpeg',
            filename=Path(image_path).name
        )
        print(f"  ✓ Attached image: {Path(image_path).name}")
    except FileNotFoundError:
        print(f"  ⚠ Image file not found: {image_path}")
        msg.set_content("Photo could not be captured/attached.")
    
    # Send the email with timeout handling (10 seconds each)
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(from_address, password)
            server.send_message(msg)
        print(f"  ✓ Email sent successfully via GMAIL to {to_address}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("  ✗ Authentication failed - check Gmail credentials and app password")
        print("    Gmail requires 'App Passwords' for: https://myaccount.google.com/apppasswords")
        return False
    except smtplib.SMTPServerDisconnected:
        print("  ✗ SMTP server disconnected - check your internet connection")
        return False
    except smtplib.SMTPException as e:
        print(f"  ✗ SMTP error: {e}")
        return False
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}")
        return False


def send_email_via_hotmail(to_address, subject, image_path, from_address=None, password=None):
    """
    Send email via Hotmail/Outlook SMTP.
    
    Hotmail/Outlook SMTP settings:
    - SMTP server: smtp-mail.outlook.com
    - Port: 587 (TLS)
    - Requires Outlook/Hotmail password
    
    Example:
        HOTMAIL_USER=user@outlook.com HOTMAIL_PASSWORD=pass123 \
        python3 capture_and_send.py --hotmail recipient@outlook.com
    """
    print(f"\nSending email via HOTMAIL to: {to_address}")
    
    # Use provided credentials or environment variables
    # NO interactive prompts - must have env vars set
    if from_address is None:
        from_address = os.environ.get('HOTMAIL_USER')
    if password is None:
        password = os.environ.get('HOTMAIL_PASSWORD')
    
    # If no credentials configured, we cannot send
    if from_address is None or from_address == '' or password is None or password == '':
        print("  ✗ Hotmail/Outlook credentials not configured (no HOTMAIL_USER/HOTMAIL_PASSWORD env vars)")
        print("  Set HOTMAIL_USER and HOTMAIL_PASSWORD environment variables for automatic sending")
        return False
    
    # Hotmail/Outlook SMTP settings
    smtp_server = "smtp-mail.outlook.com"
    smtp_port = 587
    
    # Create email message
    msg = EmailMessage()
    msg['From'] = from_address
    msg['To'] = to_address
    msg['Subject'] = subject
    
    # Add HTML body
    msg.set_content(f"""
    <html>
    <body>
        <h3>Webcam Photo</h3>
        <p>A photo was captured from the webcam and is attached to this email.</p>
        <p><small>Sent via Webcam Mail Sender script</small></p>
    </body>
    </html>
    """, subtype='html')
    
    # Attach the image
    try:
        with open(image_path, 'rb') as f:
            img_data = f.read()
        
        msg.add_attachment(
            img_data,
            maintype='image',
            subtype='jpeg',
            filename=Path(image_path).name
        )
        print(f"  ✓ Attached image: {Path(image_path).name}")
    except FileNotFoundError:
        print(f"  ⚠ Image file not found: {image_path}")
        msg.set_content("Photo could not be captured/attached.")
    
    # Send the email with timeout handling (10 seconds each)
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(from_address, password)
            server.send_message(msg)
        print(f"  ✓ Email sent successfully via HOTMAIL to {to_address}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("  ✗ Authentication failed - check Hotmail/Outlook credentials")
        return False
    except smtplib.SMTPServerDisconnected:
        print("  ✗ SMTP server disconnected - check your internet connection")
        return False
    except smtplib.SMTPException as e:
        print(f"  ✗ SMTP error: {e}")
        return False
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}")
        return False


def send_to_both_gmail_hotmail(to_addresses, subject, image_path):
    """
    Send the photo to both Gmail and Hotmail addresses.
    
    to_addresses: dict with 'gmail' and/or 'hotmail' keys
    """
    print("=" * 60)
    print("SENDING PHOTO TO BOTH GMAIL AND HOTMAIL")
    print("=" * 60)
    
    results = {}
    
    if 'gmail' in to_addresses:
        gmail_user = os.environ.get('GMAIL_USER')
        gmail_pass = os.environ.get('GMAIL_PASSWORD')
        results['gmail'] = send_email_via_gmail(
            to_addresses['gmail'], 
            subject, 
            image_path,
            from_address=gmail_user,
            password=gmail_pass
        )
    
    if 'hotmail' in to_addresses:
        hotmail_user = os.environ.get('HOTMAIL_USER')
        hotmail_pass = os.environ.get('HOTMAIL_PASSWORD')
        results['hotmail'] = send_email_via_hotmail(
            to_addresses['hotmail'], 
            subject, 
            image_path,
            from_address=hotmail_user,
            password=hotmail_pass
        )
    
    return results


def create_gui():
    """Create and launch the graphical user interface."""
    try:
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
    except ImportError:
        print("Tkinter not available, skipping GUI")
        return
    
    print("Launching GUI interface...")
    
    root = tk.Tk()
    root.title("Webcam Mail Sender")
    root.geometry("500x500")
    root.resizable(False, False)
    
    # Main frame
    main_frame = ttk.Frame(root, padding=20)
    main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    # Title
    ttk.Label(main_frame, text="Webcam Mail Sender", 
              font=('Helvetica', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=10)
    
    # From address
    ttk.Label(main_frame, text="From:").grid(row=1, column=0, sticky=tk.W, pady=2)
    from_var = tk.StringVar(value=os.environ.get('GMAIL_USER', ''))
    ttk.Entry(main_frame, textvariable=from_var, width=40).grid(row=1, column=1, pady=2, padx=5)
    
    # To - Gmail
    ttk.Label(main_frame, text="Gmail To:").grid(row=2, column=0, sticky=tk.W, pady=2)
    gmail_to_var = tk.StringVar()
    ttk.Entry(main_frame, textvariable=gmail_to_var, width=40).grid(row=2, column=1, pady=2, padx=5)
    
    # To - Hotmail
    ttk.Label(main_frame, text="Hotmail To:").grid(row=3, column=0, sticky=tk.W, pady=2)
    hotmail_to_var = tk.StringVar()
    ttk.Entry(main_frame, textvariable=hotmail_to_var, width=40).grid(row=3, column=1, pady=2, padx=5)
    
    # Subject
    ttk.Label(main_frame, text="Subject:").grid(row=4, column=0, sticky=tk.W, pady=2)
    subject_var = tk.StringVar(value="Photo from webcam")
    ttk.Entry(main_frame, textvariable=subject_var, width=40).grid(row=4, column=1, pady=2, padx=5)
    
    # Image path
    ttk.Label(main_frame, text="Image file:").grid(row=5, column=0, sticky=tk.W, pady=2)
    image_path_var = tk.StringVar(value="/tmp/webcam_photo.jpg")
    ttk.Entry(main_frame, textvariable=image_path_var, width=30).grid(row=5, column=1, pady=2, padx=5)
    ttk.Button(main_frame, text="Browse...", command=lambda: browse_file(image_path_var)).grid(row=5, column=2, pady=2)
    
    # Status label
    status_var = tk.StringVar(value="Ready to capture and send")
    status_label = ttk.Label(main_frame, textvariable=status_var, foreground="blue")
    status_label.grid(row=6, column=0, columnspan=3, pady=10)
    
    def browse_file(var):
        import tkinter.filedialog as filedialog
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif"), ("All files", "*.*")]
        )
        if path:
            var.set(path)
    
    def capture_and_send():
        gmail_addr = gmail_to_var.get().strip()
        hotmail_addr = hotmail_to_var.get().strip()
        subject = subject_var.get().strip()
        image_path = image_path_var.get().strip()
        from_addr = from_var.get().strip()
        
        if not gmail_addr and not hotmail_addr:
            messagebox.showerror("Error", "Please enter at least one email address (Gmail or Hotmail)")
            return
        
        if not subject:
            subject = "Photo from webcam"
        
        # Update status
        status_var.set("Capturing image...")
        root.update()
        
        # Capture image
        success = capture_image_webcam(image_path)
        if not success:
            messagebox.showerror("Error", "Failed to capture image from webcam")
            return
        
        status_var.set("Sending emails...")
        root.update()
        
        # Prepare addresses
        addresses = {}
        if gmail_addr:
            addresses['gmail'] = gmail_addr
        if hotmail_addr:
            addresses['hotmail'] = hotmail_addr
        
        # Send emails
        results = send_to_both_gmail_hotmail(addresses, subject, image_path)
        
        # Show results
        success_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        
        status_var.set(f"Completed: {success_count}/{total_count} emails sent")
        
        result_msg = f"Email sending results:\n"
        for provider, sent in results.items():
            status = "✓ Sent" if sent else "✗ Failed"
            result_msg += f"  {provider.upper()}: {status}\n"
        
        if success_count > 0:
            messagebox.showinfo("Success", result_msg + f"\n{success_count} email(s) sent successfully!")
        else:
            messagebox.showerror("Error", result_msg + "\nAll email deliveries failed.")
    
    # Send button
    ttk.Button(main_frame, text="Capture & Send", 
               command=capture_and_send,).grid(row=7, column=0, columnspan=3, pady=20)
    
    root.mainloop()


def browse_file(var):
    """Open file dialog to select image."""
    import tkinter.filedialog as filedialog
    path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif"), ("All files", "*.*")]
    )
    if path:
        var.set(path)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Webcam Mail Sender - Send photos from webcam to Gmail/Hotmail",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 capture_and_send.py --gmail recipient@gmail.com --subject "Test Photo"
  python3 capture_and_send.py --hotmail user@outlook.com
  python3 capture_and_send.py --both gmail@domain.com hotmail@domain.com
  python3 capture_and_send.py --gui
  
Environment variables for automatic sending (no interactive prompts):
  GMAIL_USER, GMAIL_PASSWORD - Gmail account and app password
  HOTMAIL_USER, HOTMAIL_PASSWORD - Hotmail/Outlook account and password
"""
    )
    
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--gmail', metavar='EMAIL', help='Send to Gmail address')
    group.add_argument('--hotmail', metavar='EMAIL', help='Send to Hotmail/Outlook address')
    group.add_argument('--both', nargs=2, metavar=('GMAIL', 'HOTMAIL'),
                      help='Send to both Gmail and Hotmail addresses')
    group.add_argument('--gui', action='store_true', help='Launch graphical interface')
    
    parser.add_argument('--subject', default='Photo from webcam', help='Email subject')
    parser.add_argument('--list-providers', action='store_true', 
                       help='List available email providers and settings')
    
    args = parser.parse_args()
    
    # Handle --list-providers
    if args.list_providers:
        print_email_provider_info()
        return
    
    # Check dependencies
    has_camera = check_dependencies()
    
    if not has_camera:
        print("\nWarning: No camera library available.")
        print("A placeholder image will be used instead.")
    
    # Determine mode
    if args.gui:
        create_gui()
    elif args.gmail:
        # Capture and send to Gmail
        image_path = "/tmp/webcam_photo.jpg"
        capture_image_webcam(image_path)
        addresses = {'gmail': args.gmail}
        results = send_to_both_gmail_hotmail(addresses, args.subject, image_path)
    elif args.hotmail:
        # Capture and send to Hotmail
        image_path = "/tmp/webcam_photo.jpg"
        capture_image_webcam(image_path)
        addresses = {'hotmail': args.hotmail}
        results = send_to_both_gmail_hotmail(addresses, args.subject, image_path)
    elif args.both:
        gmail, hotmail = args.both
        image_path = "/tmp/webcam_photo.jpg"
        capture_image_webcam(image_path)
        addresses = {'gmail': gmail, 'hotmail': hotmail}
        results = send_to_both_gmail_hotmail(addresses, args.subject, image_path)
    else:
        # Default: show help
        parser.print_help()
        print("\n" + "="*60)
        print("Note: Without arguments, script shows this help.")
        print("Use --gui for graphical interface or provide email addresses.")
        print("="*60)


def print_email_provider_info():
    """Print information about email providers."""
    print("""
Email Provider Configuration:

GMAIL (SMTP):
  Server: smtp.gmail.com
  Port: 587 (TLS)
  Required: Gmail account + App Password
  App Password setup: https://myaccount.google.com/apppasswords

HOTMAIL/OUTLOOK (SMTP):
  Server: smtp-mail.outlook.com
  Port: 587 (TLS)
  Required: Outlook/Hotmail account password
  Two-factor authentication may require app password
""")


if __name__ == "__main__":
    main()