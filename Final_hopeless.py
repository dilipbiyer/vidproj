import tkinter as tk
from tkinter import filedialog, messagebox
import os
import pandas as pd
from gtts import gTTS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
from mutagen.mp3 import MP3

def select_excel_file():
    app.excel_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
    excel_label.config(text=f"Excel: {app.excel_path}")
    gen_audio_btn.config(state="normal")

def generate_audio():
    try:
        df = pd.read_excel(app.excel_path)
        script_column = df.columns[0]  # Assumes scripts are in the first column

        audio_output_folder = filedialog.askdirectory(title="Select folder to save audio files")
        for i, text in enumerate(df[script_column]):
            tts = gTTS(str(text))
            audio_path = os.path.join(audio_output_folder, f"audio{i+1}.mp3")
            tts.save(audio_path)
        messagebox.showinfo("Done", "Audio files generated successfully.")

    except Exception as e:
        messagebox.showerror("Error", f"Audio generation failed:\n{e}")

def select_images_folder():
    app.img_folder = filedialog.askdirectory()
    img_label.config(text=f"Images: {app.img_folder}")

def select_audio_folder():
    app.audio_folder = filedialog.askdirectory()
    audio_label.config(text=f"Audio: {app.audio_folder}")
    build_btn.config(state="normal")

def build_video():
    try:
        img_files = sorted([f for f in os.listdir(app.img_folder) if f.lower().endswith(".png")])
        audio_files = sorted([f for f in os.listdir(app.audio_folder) if f.lower().endswith(".mp3")])

        if len(img_files) != len(audio_files):
            messagebox.showerror("Mismatch", "Number of images and audio files must be equal.")
            return

        clips = []
        for i in range(len(img_files)):
            img_path = os.path.join(app.img_folder, img_files[i])
            audio_path = os.path.join(app.audio_folder, audio_files[i])
            audio = MP3(audio_path)
            duration = audio.info.length

            img_clip = ImageClip(img_path).set_duration(duration)
            audio_clip = AudioFileClip(audio_path)
            video_clip = img_clip.set_audio(audio_clip)
            clips.append(video_clip)

        final = concatenate_videoclips(clips, method="compose")
        output_path = os.path.join(os.getcwd(), "final_video.mp4")
        final.write_videofile(output_path, fps=24)

        messagebox.showinfo("Success", f"Video created: {output_path}")

    except Exception as e:
        messagebox.showerror("Error", f"Something went wrong:\n{e}")

# === GUI Setup ===
app = tk.Tk()
app.title("Excel-to-Audio & Slide Video Builder")
app.geometry("600x400")

app.excel_path = ""
app.img_folder = ""
app.audio_folder = ""

tk.Label(app, text="1️⃣ Select Excel Sheet with Audio Script", font=("Helvetica", 12)).pack(pady=5)
excel_label = tk.Label(app, text="No Excel file selected", fg="gray")
excel_label.pack()
tk.Button(app, text="Browse Excel", command=select_excel_file).pack(pady=5)

gen_audio_btn = tk.Button(app, text="2️⃣ Generate Audio Files", command=generate_audio, state="disabled")
gen_audio_btn.pack(pady=10)

tk.Label(app, text="3️⃣ Select Folder with Images (PNG)", font=("Helvetica", 12)).pack(pady=5)
img_label = tk.Label(app, text="No folder selected", fg="gray")
img_label.pack()
tk.Button(app, text="Browse Images", command=select_images_folder).pack(pady=5)

tk.Label(app, text="4️⃣ Select Folder with Audio Files", font=("Helvetica", 12)).pack(pady=10)
audio_label = tk.Label(app, text="No folder selected", fg="gray")
audio_label.pack()
tk.Button(app, text="Browse Audio", command=select_audio_folder).pack(pady=5)

build_btn = tk.Button(app, text="5️⃣ Build Final Video", command=build_video, state="disabled")
build_btn.pack(pady=20)

app.mainloop()
