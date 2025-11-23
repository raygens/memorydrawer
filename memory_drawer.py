# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import datetime
import os
from PIL import Image, ImageTk
import threading
import pygame
import pyaudio
import wave
import cv2  # 用于摄像头拍照
import speech_recognition as sr  # 用于语音识别

class MemoryDrawerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("记忆抽屉 - Memory Drawer")
        self.root.geometry("1000x800")
        self.root.minsize(800, 600)
        
        # Configure styles
        self.setup_styles()
        
        # Initialize database
        self.init_database()
        
        # Initialize pygame for audio playback
        pygame.mixer.init()
        
        # Create GUI
        self.create_widgets()
        
        # Note: We no longer load items here as the list is in a separate window
        # self.load_items_by_type()
        
    def setup_styles(self):
        """Setup custom styles for the application"""
        self.style = ttk.Style()
        
        # Configure frame styles
        self.style.configure("Main.TFrame", background="#f0f0f0")
        self.style.configure("Form.TLabelframe", background="#f0f0f0", foreground="#333333")
        self.style.configure("List.TLabelframe", background="#f0f0f0", foreground="#333333")
        self.style.configure("Details.TLabelframe", background="#f0f0f0", foreground="#333333")
        
        # Configure label styles
        self.style.configure("Title.TLabel", background="#f0f0f0", foreground="#2c3e50", 
                           font=("Arial", 18, "bold"))
        self.style.configure("Form.TLabel", background="#f0f0f0", foreground="#34495e",
                           font=("Arial", 10))
        
        # Configure button styles with improved text visibility
        self.style.configure("Action.TButton", 
                           foreground="#2c3e50",  # Darker text color
                           background="#3498db",
                           font=("Arial", 9, "bold"))
        self.style.map("Action.TButton", 
                      background=[('active', '#2980b9')],
                      foreground=[('active', '#ffffff')])  # White text on hover
        
        self.style.configure("Delete.TButton", 
                           foreground="#2c3e50",  # Darker text color
                           background="#e74c3c",
                           font=("Arial", 9, "bold"))
        self.style.map("Delete.TButton",
                      background=[('active', '#c0392b')],
                      foreground=[('active', '#ffffff')])  # White text on hover
        
        self.style.configure("Accent.TButton", 
                           foreground="#2c3e50",  # Darker text color
                           background="#27ae60",
                           font=("Arial", 9, "bold"))
        self.style.map("Accent.TButton",
                      background=[('active', '#229954')],
                      foreground=[('active', '#ffffff')])  # White text on hover
        
        # Configure combobox styles
        self.style.configure("Form.TCombobox", foreground="#34495e")
        
        # Configure treeview styles with improved text visibility
        self.style.configure("Treeview", 
                           font=("Arial", 10),  # Slightly larger font
                           background="#ffffff",
                           foreground="#000000",  # Pure black text for maximum visibility
                           fieldbackground="#ffffff",
                           rowheight=28)  # Increased row height for better readability
        
        self.style.configure("Treeview.Heading", 
                           font=("Arial", 11, "bold"),  # Larger and bolder font for headings
                           background="#2980b9",  # Darker blue background
                           foreground="#ffffff",  # White text
                           relief="flat",
                           padding=5)  # Add padding for better appearance
        
        self.style.map("Treeview.Heading",
                      background=[('active', '#1f618d')],  # Slightly lighter on hover
                      foreground=[('active', '#ffffff')])
        
        # Configure selection colors for better contrast
        self.style.map("Treeview",
                      background=[('selected', '#3498db')],
                      foreground=[('selected', '#ffffff')])
        
    def init_database(self):
        """Initialize the SQLite database for storing item information"""
        self.conn = sqlite3.connect('memory_drawer.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                photo_path TEXT,
                location_photo_path TEXT,
                audio_path TEXT,
                location TEXT,
                item_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        
    def create_widgets(self):
        """Create the GUI widgets"""
        # Main frame with background color
        main_frame = ttk.Frame(self.root, style="Main.TFrame", padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for responsive design
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=2)  # Give more weight to the list area
        
        # Title with improved styling
        title_label = ttk.Label(main_frame, text="记忆抽屉 - Memory Drawer", style="Title.TLabel")
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20), sticky=tk.W)
        
        # Item form with improved styling
        form_frame = ttk.LabelFrame(main_frame, text="添加新物品", style="Form.TLabelframe", padding="15")
        form_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        form_frame.columnconfigure(1, weight=1)
        
        # Item name
        ttk.Label(form_frame, text="物品名称:", style="Form.TLabel").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(form_frame, textvariable=self.name_var, width=35, font=("Arial", 10))
        name_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        
        # Item type
        ttk.Label(form_frame, text="物品类型:", style="Form.TLabel").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.item_type_var = tk.StringVar()
        item_types = ["照片", "证件", "工具", "药品", "用户自定义"]
        self.item_type_combo = ttk.Combobox(form_frame, textvariable=self.item_type_var, values=item_types, 
                                          width=32, state="readonly", style="Form.TCombobox", font=("Arial", 10))
        self.item_type_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        self.item_type_combo.set("照片")  # Default value
        
        # Location
        ttk.Label(form_frame, text="存放位置:", style="Form.TLabel").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.location_var = tk.StringVar()
        location_entry = ttk.Entry(form_frame, textvariable=self.location_var, width=35, font=("Arial", 10))
        location_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        
        # Description
        ttk.Label(form_frame, text="文字描述:", style="Form.TLabel").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar()
        description_entry = ttk.Entry(form_frame, textvariable=self.description_var, width=35, font=("Arial", 10))
        description_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        
        # Photo
        ttk.Label(form_frame, text="物品照片:", style="Form.TLabel").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.photo_path_var = tk.StringVar()
        photo_frame = ttk.Frame(form_frame)
        photo_frame.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        photo_frame.columnconfigure(0, weight=1)
        photo_entry = ttk.Entry(photo_frame, textvariable=self.photo_path_var, width=25, state="readonly", font=("Arial", 9))
        photo_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(photo_frame, text="浏览", command=self.browse_photo, style="Action.TButton").grid(row=0, column=1, padx=(5, 0))
        
        # Location Photo
        ttk.Label(form_frame, text="位置照片:", style="Form.TLabel").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.location_photo_path_var = tk.StringVar()
        location_photo_frame = ttk.Frame(form_frame)
        location_photo_frame.grid(row=5, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        location_photo_entry = ttk.Entry(location_photo_frame, textvariable=self.location_photo_path_var, width=25, state="readonly", font=("Arial", 9))
        location_photo_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        location_photo_frame.columnconfigure(0, weight=1)
        ttk.Button(location_photo_frame, text="浏览", command=self.browse_location_photo, style="Action.TButton").grid(row=0, column=1, padx=(5, 0))
        ttk.Button(location_photo_frame, text="拍照", command=self.take_location_photo, style="Accent.TButton").grid(row=0, column=2, padx=(5, 0))

        # Audio
        ttk.Label(form_frame, text="录音:", style="Form.TLabel").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.audio_path_var = tk.StringVar()
        audio_frame = ttk.Frame(form_frame)
        audio_frame.grid(row=6, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        audio_entry = ttk.Entry(audio_frame, textvariable=self.audio_path_var, width=25, state="readonly", font=("Arial", 9))
        audio_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        audio_frame.columnconfigure(0, weight=1)
        ttk.Button(audio_frame, text="浏览", command=self.browse_audio, style="Action.TButton").grid(row=0, column=1, padx=(5, 0))
        ttk.Button(audio_frame, text="录制", command=self.record_audio, style="Accent.TButton").grid(row=0, column=2, padx=(5, 0))
        
        # Buttons with improved styling
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="添加物品", command=self.add_item, style="Accent.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="清空表单", command=self.clear_form, style="Action.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="查看物品列表", command=self.show_items_window, style="Action.TButton").pack(side=tk.LEFT)
        
        # Item details with improved styling
        details_frame = ttk.LabelFrame(main_frame, text="物品详情", style="Details.TLabelframe", padding="15")
        details_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        details_frame.columnconfigure(1, weight=1)
        details_frame.rowconfigure(0, weight=1)
        
        # Photo display with border
        photo_frame = ttk.Frame(details_frame, relief="solid", borderwidth=1)
        photo_frame.grid(row=0, column=0, rowspan=4, padx=(0, 20))
        self.photo_label = ttk.Label(photo_frame)
        self.photo_label.pack(padx=5, pady=5)
        
        # Item details text with improved styling
        self.details_text = tk.Text(details_frame, height=12, width=60, state="disabled", 
                                  font=("Arial", 10), bg="#ffffff", fg="#000000")
        self.details_text.grid(row=0, column=1, rowspan=4, sticky=(tk.W, tk.E, tk.N, tk.S))
        details_frame.rowconfigure(0, weight=1)
        details_frame.columnconfigure(1, weight=1)
        
        # Scrollbar for details text
        details_scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)
        details_scrollbar.grid(row=0, column=2, rowspan=4, sticky=(tk.N, tk.S))
        
        # Action buttons with improved styling
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=3, column=0, columnspan=3, pady=(0, 10))
        
        ttk.Button(action_frame, text="播放音频", command=self.play_audio, style="Action.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(action_frame, text="删除物品", command=self.delete_item, style="Delete.TButton").pack(side=tk.LEFT)
        
    def browse_photo(self):
        """Browse for a photo file"""
        file_path = filedialog.askopenfilename(
            title="选择物品照片",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp"), ("All files", "*.*")]
        )
        if file_path:
            self.photo_path_var.set(file_path)
            
    def browse_location_photo(self):
        """Browse for a location photo file"""
        file_path = filedialog.askopenfilename(
            title="选择位置照片",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp"), ("All files", "*.*")]
        )
        if file_path:
            self.location_photo_path_var.set(file_path)

    def take_location_photo(self):
        """Take a photo using the webcam"""
        try:
            # 创建摄像头窗口
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("错误", "无法打开摄像头")
                return

            # 创建预览窗口
            preview_window = tk.Toplevel(self.root)
            preview_window.title("拍照预览")
            preview_window.geometry("800x600")
            preview_window.transient(self.root)
            preview_window.grab_set()

            # 预览标签
            preview_label = ttk.Label(preview_window)
            preview_label.pack(pady=10)

            # 拍照按钮
            button_frame = ttk.Frame(preview_window)
            button_frame.pack(pady=10)

            photo_taken = False
            photo_saved = False

            def update_preview():
                nonlocal photo_taken
                if not photo_taken:
                    ret, frame = cap.read()
                    if ret:
                        # 转换颜色从BGR到RGB
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        # 创建PhotoImage对象
                        img = Image.fromarray(frame_rgb)
                        # 调整图像大小以适应窗口
                        img = img.resize((640, 480), Image.LANCZOS)
                        img_tk = ImageTk.PhotoImage(image=img)
                        preview_label.configure(image=img_tk)
                        preview_label.image = img_tk
                        preview_window.after(10, update_preview)

            def take_photo():
                nonlocal photo_taken, current_frame
                ret, frame = cap.read()
                if ret:
                    photo_taken = True
                    current_frame = frame
                    # 显示拍摄的照片
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(frame_rgb)
                    img = img.resize((640, 480), Image.LANCZOS)
                    img_tk = ImageTk.PhotoImage(image=img)
                    preview_label.configure(image=img_tk)
                    preview_label.image = img_tk
                    # 更新按钮状态
                    retake_btn.state(['!disabled'])
                    save_btn.state(['!disabled'])

            def retake_photo():
                nonlocal photo_taken
                photo_taken = False
                retake_btn.state(['disabled'])
                save_btn.state(['disabled'])
                update_preview()

            def save_photo():
                nonlocal photo_saved, current_frame
                if current_frame is not None:
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"location_photo_{timestamp}.jpg"
                    # 确保photos目录存在
                    os.makedirs("photos", exist_ok=True)
                    filepath = os.path.join("photos", filename)
                    # 保存图片
                    cv2.imwrite(filepath, current_frame)
                    self.location_photo_path_var.set(filepath)
                    photo_saved = True
                    messagebox.showinfo("成功", "位置照片已保存")
                    cleanup()

            def cleanup():
                cap.release()
                preview_window.destroy()

            # 创建按钮
            ttk.Button(button_frame, text="拍照", command=take_photo, style="Accent.TButton").pack(side=tk.LEFT, padx=5)
            retake_btn = ttk.Button(button_frame, text="重拍", command=retake_photo, style="Action.TButton")
            retake_btn.pack(side=tk.LEFT, padx=5)
            retake_btn.state(['disabled'])
            save_btn = ttk.Button(button_frame, text="保存", command=save_photo, style="Accent.TButton")
            save_btn.pack(side=tk.LEFT, padx=5)
            save_btn.state(['disabled'])

            current_frame = None
            update_preview()

            # 处理窗口关闭
            preview_window.protocol("WM_DELETE_WINDOW", cleanup)

        except Exception as e:
            messagebox.showerror("错误", f"拍照时出错: {str(e)}")
            if 'cap' in locals():
                cap.release()

    def browse_audio(self):
        """Browse for an audio file"""
        file_path = filedialog.askopenfilename(
            title="选择录音",
            filetypes=[("Audio files", "*.wav *.mp3 *.ogg"), ("All files", "*.*")]
        )
        if file_path:
            self.audio_path_var.set(file_path)
            
    def record_audio(self):
        """Record audio for the item"""
        # Create a new window for recording
        self.record_window = tk.Toplevel(self.root)
        self.record_window.title("录音")
        self.record_window.geometry("350x200")
        self.record_window.transient(self.root)
        self.record_window.grab_set()
        self.record_window.configure(bg="#f0f0f0")
        
        # Center the dialog on the main window
        self.record_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (self.record_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (self.record_window.winfo_height() // 2)
        self.record_window.geometry(f"+{x}+{y}")
        
        # Main frame
        record_frame = ttk.Frame(self.record_window, style="Main.TFrame")
        record_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(record_frame, text="录音功能", font=("Arial", 14, "bold"), background="#f0f0f0", foreground="#333333").pack(pady=(0, 15))
        ttk.Label(record_frame, text="点击下方按钮开始录音，最长录音时长为5分钟", 
                 font=("Arial", 10), background="#f0f0f0", foreground="#555555").pack(pady=(0, 20))
        
        self.record_button = tk.Button(record_frame, text="开始录音", 
                                      bg="#27ae60", fg="#2c3e50", font=("Arial", 11, "bold"),
                                      activebackground="#229954", activeforeground="white",
                                      command=self.start_recording, width=15, height=2)
        self.record_button.pack(pady=10)
        
        self.recording = False
        self.record_thread = None
        
    def on_filter_change(self, event=None):
        """Handle filter selection change"""
        selected_type = self.filter_var.get()
        self.load_items_by_type(selected_type)
        
    def start_recording(self):
        """Start recording audio"""
        if not self.recording:
            self.recording = True
            self.record_button.config(text="录制开始...松开停止", 
                                    bg="#e74c3c", fg="#2c3e50", activebackground="#c0392b", activeforeground="white")
            # Start recording in a separate thread
            self.record_thread = threading.Thread(target=self.record_audio_thread)
            self.record_thread.start()
        else:
            self.recording = False
            self.record_button.config(text="开始录音", 
                                    bg="#27ae60", fg="#2c3e50", activebackground="#229954", activeforeground="white")
            
    def record_audio_thread(self):
        """Thread function for recording audio"""
        # Generate a unique filename for the recording
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        audio_filename = f"recording_{timestamp}.wav"
        
        # Audio recording parameters
        chunk = 1024
        sample_format = pyaudio.paInt16
        channels = 1
        fs = 44100
        seconds = 10
        
        p = pyaudio.PyAudio()
        
        stream = p.open(format=sample_format,
                        channels=channels,
                        rate=fs,
                        frames_per_buffer=chunk,
                        input=True)
        
        frames = []
        
        # Record for the specified seconds while recording flag is True
        for i in range(0, int(fs / chunk * seconds)):
            if not self.recording:
                break
            data = stream.read(chunk)
            frames.append(data)
        
        # Stop and close the stream
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        # Save the recorded data as a WAV file
        wf = wave.open(audio_filename, 'wb')
        wf.setnchannels(channels)
        wf.setsampwidth(p.get_sample_size(sample_format))
        wf.setframerate(fs)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        # Update the audio path in the main thread
        self.root.after(0, lambda: self.audio_path_var.set(audio_filename))
        self.root.after(0, self.record_window.destroy)
        
    def add_item(self):
        """Add a new item to the database"""
        name = self.name_var.get().strip()
        item_type = self.item_type_var.get().strip()
        location = self.location_var.get().strip()
        description = self.description_var.get().strip()
        photo_path = self.photo_path_var.get().strip()
        audio_path = self.audio_path_var.get().strip()
        
        if not name:
            messagebox.showerror("错误", "请提供物品名称")
            return
            
        try:
            location_photo_path = self.location_photo_path_var.get().strip()
            self.cursor.execute('''
                INSERT INTO items (name, description, photo_path, location_photo_path, audio_path, location, item_type)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, description, photo_path, location_photo_path, audio_path, location, item_type))
            self.conn.commit()
            messagebox.showinfo("成功", "物品已添加")
            self.clear_form()
            # We no longer automatically refresh the list here as it's in a separate window
            # self.load_items_by_type(self.filter_var.get())  # Refresh the list with current filter
        except Exception as e:
            messagebox.showerror("错误", f"添加物品时间: {str(e)}")
            
    def clear_form(self):
        """Clear the input form"""
        self.name_var.set("")
        self.item_type_var.set("照片")  # Reset to default
        self.location_var.set("")
        self.description_var.set("")
        self.photo_path_var.set("")
        self.location_photo_path_var.set("")
        self.audio_path_var.set("")
        self.photo_label.configure(image="")
        
    def search_items(self, tree, search_text):
        """Search items in the treeview"""
        # Clear existing items
        for item in tree.get_children():
            tree.delete(item)
            
        if not search_text:
            # If search is empty, show all items
            self.load_items_by_type(tree=tree)
            return
            
        # Search in database with case-insensitive LIKE
        search_term = f"%{search_text}%"
        self.cursor.execute("""
            SELECT id, name, item_type, location, description, created_at 
            FROM items 
            WHERE name LIKE ? OR description LIKE ? OR location LIKE ?
            ORDER BY created_at DESC
        """, (search_term, search_term, search_term))
        
        items = self.cursor.fetchall()
        
        # Add items with sequential numbers
        for index, item in enumerate(items, 1):
            # Replace the ID with a sequential number for display
            display_item = (index,) + item[1:]
            # Alternate row colors for better readability
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            tree.insert("", tk.END, values=display_item, tags=(tag,))
            
    def voice_search(self, tree, search_entry):
        """Perform voice search"""
        try:
            # Create a dialog to show recording status
            status_window = tk.Toplevel(self.root)
            status_window.title("语音识别")
            status_window.geometry("300x150")
            status_window.transient(self.root)
            status_window.grab_set()
            
            # Center the dialog
            status_window.update_idletasks()
            x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (status_window.winfo_width() // 2)
            y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (status_window.winfo_height() // 2)
            status_window.geometry(f"+{x}+{y}")
            
            status_label = ttk.Label(status_window, text="正在听...\n请说出要搜索的内容",
                                   font=("Arial", 12))
            status_label.pack(pady=20)
            
            # Initialize recognizer
            r = sr.Recognizer()
            
            def perform_recognition():
                try:
                    with sr.Microphone() as source:
                        # Adjust for ambient noise
                        r.adjust_for_ambient_noise(source)
                        # Listen for audio input
                        audio = r.listen(source, timeout=5)
                        
                        # Update status
                        status_label.config(text="正在识别...")
                        
                        try:
                            # Recognize speech using Google Speech Recognition
                            text = r.recognize_google(audio, language='zh-CN')
                            # Set the recognized text to search entry
                            search_entry.delete(0, tk.END)
                            search_entry.insert(0, text)
                            # Perform search
                            self.search_items(tree, text)
                            # Close status window
                            status_window.destroy()
                        except sr.UnknownValueError:
                            messagebox.showwarning("提示", "无法识别语音")
                            status_window.destroy()
                        except sr.RequestError as e:
                            messagebox.showerror("错误", f"无法连接到语音识别服务：{str(e)}")
                            status_window.destroy()
                except Exception as e:
                    messagebox.showerror("错误", f"录音时出错：{str(e)}")
                    status_window.destroy()
            
            # Run recognition in a separate thread
            threading.Thread(target=perform_recognition, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("错误", f"初始化语音识别时出错：{str(e)}")
            
    def clear_search(self, tree, search_entry):
        """Clear search results and show all items"""
        search_entry.delete(0, tk.END)
        self.load_items_by_type(tree=tree)
        # We no longer automatically refresh the list here as it's in a separate window
        # self.load_items_by_type(self.filter_var.get())  # Refresh the list
            
    def load_items(self):
        """Load items from the database into the treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Load items from database
        self.cursor.execute("SELECT id, name, location, description, created_at FROM items ORDER BY created_at DESC")
        items = self.cursor.fetchall()
        
        for item in items:
            self.tree.insert("", tk.END, values=item)
            
    def load_items_by_type(self, item_type=None, tree=None):
        """Load items from the database into the treeview, optionally filtered by type"""
        # Use provided tree or self.tree
        target_tree = tree if tree is not None else self.tree
        
        # Clear existing items
        for item in target_tree.get_children():
            target_tree.delete(item)
            
        if item_type and item_type != "全部":
            self.cursor.execute("SELECT id, name, item_type, location, description, created_at FROM items WHERE item_type=? ORDER BY created_at DESC", (item_type,))
        else:
            self.cursor.execute("SELECT id, name, item_type, location, description, created_at FROM items ORDER BY created_at DESC")
            
        items = self.cursor.fetchall()
        
        # Update treeview columns
        columns = ("序号", "名称", "类型", "位置", "描述", "创建时间")
        target_tree["columns"] = columns
        for col in columns:
            target_tree.heading(col, text=col)
            target_tree.column(col, width=120)
        
        # Add items with sequential numbers and alternating row colors
        for index, item in enumerate(items, 1):
            # Replace the ID with a sequential number for display
            display_item = (index,) + item[1:]  # Replace ID with sequential number
            
            # Alternate row colors for better readability
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            target_tree.insert("", tk.END, values=display_item, tags=(tag,))
            
    def on_item_select(self, event):
        """Handle item selection in the treeview"""
        selection = self.tree.selection()
        if selection:
            # Get items based on current filter
            item_type = self.filter_var.get()
            if item_type and item_type != "全部":
                all_items = self.cursor.execute("SELECT * FROM items WHERE item_type=? ORDER BY created_at DESC", (item_type,)).fetchall()
            else:
                all_items = self.cursor.execute("SELECT * FROM items ORDER BY created_at DESC").fetchall()
                
            selected_index = self.tree.index(selection[0])  # Get the position of selected item
            if selected_index < len(all_items):
                item = all_items[selected_index]
                
                if item:
                    # Display photo if available
                    if item[3]:  # photo_path
                        try:
                            image = Image.open(item[3])
                            image = image.resize((150, 150), Image.LANCZOS)
                            photo = ImageTk.PhotoImage(image)
                            self.photo_label.configure(image=photo)
                            self.photo_label.image = photo  # Keep a reference
                        except Exception as e:
                            self.photo_label.configure(image="")
                            print(f"Error loading image: {e}")
                    else:
                        self.photo_label.configure(image="")
                    
                    # Display details with better formatting
                    details = f"{'='*40}\n"
                    details += f"  物品详情\n"
                    details += f"{'='*40}\n"
                    details += f"  ID:          {item[0]}\n"
                    details += f"  名称:        {item[1]}\n"
                    details += f"  类型:        {item[6]}\n"
                    details += f"  存放位置:    {item[5]}\n"
                    details += f"  描述:        {item[2]}\n"
                    details += f"  照片路径:    {item[3] or '无'}\n"
                    details += f"  音频路径:    {item[4] or '无'}\n"
                    details += f"  创建时间:    {item[7]}\n"
                    details += f"{'='*40}\n"
                    
                    self.details_text.configure(state="normal")
                    self.details_text.delete(1.0, tk.END)
                    self.details_text.insert(tk.END, details)
                    self.details_text.configure(state="disabled")
                
    def play_audio(self):
        """Play the selected item's audio"""
        # Show a message to the user to open the items window first
        messagebox.showinfo("提示", "请先点击'查看物品列表'按钮，在弹出的窗口中选择物品并播放音频")
        
    def delete_item(self):
        """Delete the selected item"""
        # We no longer check selection in the main window as the list is in a separate window
        # Selection check is now in the items window
        
        # Show a message to the user to open the items window first
        messagebox.showinfo("提示", "请先点击'查看物品列表'按钮，在弹出的窗口中选择要删除的物品")
        
    def show_delete_confirmation_dialog(self):
        """Show custom delete confirmation dialog with Delete and Cancel buttons"""
        dialog = tk.Toplevel(self.root)
        dialog.title("确认删除")
        dialog.geometry("350x150")
        dialog.transient(self.root)  # Set to be on top of the main window
        dialog.grab_set()  # Make the dialog modal
        dialog.configure(bg="#f0f0f0")
        
        # Center the dialog on the main window
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Add dialog content with improved styling
        message_frame = ttk.Frame(dialog, style="Main.TFrame")
        message_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(message_frame, text="确定要删除这件物品吗?", font=("Arial", 12), bg="#f0f0f0", fg="#333333").pack(pady=(0, 20))
        
        # Button frame
        button_frame = ttk.Frame(message_frame, style="Main.TFrame")
        button_frame.pack(pady=10)
        
        # Result variable to store user choice
        result = tk.StringVar(value="cancel")
        
        # Delete button with improved styling
        delete_btn = tk.Button(button_frame, text="删除", width=12, 
                              bg="#e74c3c", fg="#2c3e50", font=("Arial", 10, "bold"),
                              activebackground="#c0392b", activeforeground="white",
                              command=lambda: [result.set("delete"), dialog.destroy()])
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Cancel button with improved styling
        cancel_btn = tk.Button(button_frame, text="取消", width=12,
                              bg="#3498db", fg="#2c3e50", font=("Arial", 10, "bold"),
                              activebackground="#2980b9", activeforeground="white",
                              command=lambda: [result.set("cancel"), dialog.destroy()])
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Focus on cancel button by default
        cancel_btn.focus()
        
        # Handle window close event
        dialog.protocol("WM_DELETE_WINDOW", lambda: [result.set("cancel"), dialog.destroy()])
        
        # Wait for the dialog to be closed
        self.root.wait_window(dialog)
        
        return result.get()
    
    def show_items_window(self):
        """Show items in a separate window as a popup"""
        # Create a new window
        items_window = tk.Toplevel(self.root)
        items_window.title("物品列表 - Memory Drawer")
        items_window.geometry("900x600")
        items_window.minsize(800, 500)
        
        # Center the window on the main window
        items_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (items_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (items_window.winfo_height() // 2)
        items_window.geometry(f"+{x}+{y}")
        
        # Make the window modal
        items_window.transient(self.root)
        items_window.grab_set()
        
        # Configure styles for this window
        items_style = ttk.Style()
        
        # Main frame
        main_frame = ttk.Frame(items_window, style="Main.TFrame", padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="物品列表", style="Title.TLabel")
        title_label.pack(pady=(0, 20))
        
        # Search frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Search entry
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, 
                               width=40, font=("Arial", 10))
        search_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        # Search buttons
        ttk.Button(search_frame, text="搜索", 
                  command=lambda: self.search_items(tree, self.search_var.get()), 
                  style="Action.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(search_frame, text="语音搜索",
                  command=lambda: self.voice_search(tree, search_entry),
                  style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(search_frame, text="清除搜索",
                  command=lambda: self.clear_search(tree, search_entry),
                  style="Action.TButton").pack(side=tk.LEFT, padx=5)
        
        # Items list frame
        list_frame = ttk.LabelFrame(main_frame, text="所有物品", style="List.TLabelframe", padding="15")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for items with improved styling
        columns = ("序号", "名称", "类型", "位置", "描述", "创建时间")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15, style="Treeview")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Configure treeview styles
        items_style.configure("Treeview", 
                           font=("Arial", 10),
                           background="#ffffff",
                           foreground="#000000",
                           fieldbackground="#ffffff",
                           rowheight=28)
        
        items_style.configure("Treeview.Heading", 
                           font=("Arial", 11, "bold"),
                           background="#2980b9",
                           foreground="#ffffff",
                           relief="flat",
                           padding=5)
        
        items_style.map("Treeview.Heading",
                      background=[('active', '#1f618d')],
                      foreground=[('active', '#ffffff')])
        
        items_style.map("Treeview",
                      background=[('selected', '#3498db')],
                      foreground=[('selected', '#ffffff')])
        
        # Add alternating row colors
        tree.tag_configure('oddrow', background='#f9f9f9')
        tree.tag_configure('evenrow', background='#ffffff')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(xscrollcommand=h_scrollbar.set)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Add filter by type
        filter_frame = ttk.Frame(list_frame)
        filter_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Label(filter_frame, text="筛选:", style="Form.TLabel").pack(side=tk.LEFT)
        
        filter_var = tk.StringVar(value="全部")
        filter_options = ["全部", "照片", "证件", "工具", "药品", "用户自定义"]
        filter_combo = ttk.Combobox(filter_frame, textvariable=filter_var, values=filter_options, 
                                   width=15, state="readonly", style="Form.TCombobox", font=("Arial", 10))
        filter_combo.pack(side=tk.LEFT, padx=(10, 15))
        
        def load_items_by_type(item_type=None):
            """Load items from the database into the treeview, optionally filtered by type"""
            # Clear existing items
            for item in tree.get_children():
                tree.delete(item)
                
            if item_type and item_type != "全部":
                self.cursor.execute("SELECT id, name, item_type, location, description, created_at FROM items WHERE item_type=? ORDER BY created_at DESC", (item_type,))
            else:
                self.cursor.execute("SELECT id, name, item_type, location, description, created_at FROM items ORDER BY created_at DESC")
                
            items = self.cursor.fetchall()
            
            # Add items with sequential numbers and alternating row colors
            for index, item in enumerate(items, 1):
                # Replace the ID with a sequential number for display
                display_item = (index,) + item[1:]  # Replace ID with sequential number
                
                # Alternate row colors for better readability
                tag = 'evenrow' if index % 2 == 0 else 'oddrow'
                tree.insert("", tk.END, values=display_item, tags=(tag,))
        
        def delete_item():
            """Delete the selected item"""
            selection = tree.selection()
            if not selection:
                messagebox.showinfo("提示", "请先选择一个物品")
                return
                
            # Create custom dialog for delete confirmation
            dialog = tk.Toplevel(items_window)
            dialog.title("确认删除")
            dialog.geometry("350x150")
            dialog.transient(items_window)  # Set to be on top of the items window
            dialog.grab_set()  # Make the dialog modal
            dialog.configure(bg="#f0f0f0")
            
            # Center the dialog on the items window
            dialog.update_idletasks()
            x = items_window.winfo_x() + (items_window.winfo_width() // 2) - (dialog.winfo_width() // 2)
            y = items_window.winfo_y() + (items_window.winfo_height() // 2) - (dialog.winfo_height() // 2)
            dialog.geometry(f"+{x}+{y}")
            
            # Add dialog content with improved styling
            message_frame = ttk.Frame(dialog, style="Main.TFrame")
            message_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            tk.Label(message_frame, text="确定要删除这件物品吗?", font=("Arial", 12), bg="#f0f0f0", fg="#333333").pack(pady=(0, 20))
            
            # Button frame
            button_frame = ttk.Frame(message_frame, style="Main.TFrame")
            button_frame.pack(pady=10)
            
            # Result variable to store user choice
            result = tk.StringVar(value="cancel")
            
            # Delete button with improved styling
            delete_btn = tk.Button(button_frame, text="删除", width=12, 
                                  bg="#e74c3c", fg="#2c3e50", font=("Arial", 10, "bold"),
                                  activebackground="#c0392b", activeforeground="white",
                                  command=lambda: [result.set("delete"), dialog.destroy()])
            delete_btn.pack(side=tk.LEFT, padx=5)
            
            # Cancel button with improved styling
            cancel_btn = tk.Button(button_frame, text="取消", width=12,
                                  bg="#3498db", fg="#2c3e50", font=("Arial", 10, "bold"),
                                  activebackground="#2980b9", activeforeground="white",
                                  command=lambda: [result.set("cancel"), dialog.destroy()])
            cancel_btn.pack(side=tk.LEFT, padx=5)
            
            # Focus on cancel button by default
            cancel_btn.focus()
            
            # Handle window close event
            dialog.protocol("WM_DELETE_WINDOW", lambda: [result.set("cancel"), dialog.destroy()])
            
            # Wait for the dialog to be closed
            items_window.wait_window(dialog)
            
            if result.get() == "delete":
                # Get items based on current filter
                item_type = filter_var.get()
                if item_type and item_type != "全部":
                    all_items = self.cursor.execute("SELECT * FROM items WHERE item_type=? ORDER BY created_at DESC", (item_type,)).fetchall()
                else:
                    all_items = self.cursor.execute("SELECT * FROM items ORDER BY created_at DESC").fetchall()
                    
                selected_index = tree.index(selection[0])  # Get the position of selected item
                if selected_index < len(all_items):
                    item_id = all_items[selected_index][0]  # Get the actual ID from the database record
                    
                    try:
                        self.cursor.execute("DELETE FROM items WHERE id=?", (item_id,))
                        self.conn.commit()
                        messagebox.showinfo("成功", "物品已删除")
                        load_items_by_type(filter_var.get())  # Refresh the list
                        
                        # Clear details in main window
                        self.details_text.configure(state="normal")
                        self.details_text.delete(1.0, tk.END)
                        self.details_text.configure(state="disabled")
                        self.photo_label.configure(image="")
                    except Exception as e:
                        messagebox.showerror("错误", f"删除物品时出错: {str(e)}")
        
        def play_audio():
            """Play the selected item's audio"""
            selection = tree.selection()
            if not selection:
                messagebox.showinfo("提示", "请先选择一个物品")
                return
                
            # Get items based on current filter
            item_type = filter_var.get()
            if item_type and item_type != "全部":
                all_items = self.cursor.execute("SELECT * FROM items WHERE item_type=? ORDER BY created_at DESC", (item_type,)).fetchall()
            else:
                all_items = self.cursor.execute("SELECT * FROM items ORDER BY created_at DESC").fetchall()
                
            selected_index = tree.index(selection[0])  # Get the position of selected item
            if selected_index < len(all_items):
                item = all_items[selected_index]
                
                if item[4]:  # audio_path
                    try:
                        pygame.mixer.music.load(item[4])
                        pygame.mixer.music.play()
                        messagebox.showinfo("提示", "正在播放音频...\n点击确定停止播放")
                        pygame.mixer.music.stop()  # Stop after user acknowledges
                    except Exception as e:
                        messagebox.showerror("错误", f"播放音频时出错: {str(e)}")
                else:
                    messagebox.showinfo("提示", "该物品没有关联的音频文件")
        
        # Bind filter change event
        filter_combo.bind("<<ComboboxSelected>>", lambda e: load_items_by_type(filter_var.get(), tree))
        
        refresh_btn = ttk.Button(filter_frame, text="刷新", 
                                command=lambda: load_items_by_type(filter_var.get(), tree), 
                                style="Action.TButton")
        refresh_btn.pack(side=tk.LEFT)
        
        # Action buttons frame
        action_frame = ttk.Frame(list_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(action_frame, text="播放音频", command=play_audio, style="Action.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(action_frame, text="删除物品", command=delete_item, style="Delete.TButton").pack(side=tk.LEFT)
        
        # Load initial items
        load_items_by_type()
        
        # Bind selection event
        def on_item_select(event):
            """Handle item selection in the treeview"""
            selection = tree.selection()
            if selection:
                # Get items based on current filter
                item_type = filter_var.get()
                if item_type and item_type != "全部":
                    all_items = self.cursor.execute("SELECT * FROM items WHERE item_type=? ORDER BY created_at DESC", (item_type,)).fetchall()
                else:
                    all_items = self.cursor.execute("SELECT * FROM items ORDER BY created_at DESC").fetchall()
                    
                selected_index = tree.index(selection[0])  # Get the position of selected item
                if selected_index < len(all_items):
                    item = all_items[selected_index]
                    
                    if item:
                        # Display photo if available
                        if item[3]:  # photo_path
                            try:
                                image = Image.open(item[3])
                                image = image.resize((150, 150), Image.LANCZOS)
                                photo = ImageTk.PhotoImage(image)
                                self.photo_label.configure(image=photo)
                                self.photo_label.image = photo  # Keep a reference
                            except Exception as e:
                                self.photo_label.configure(image="")
                                print(f"Error loading image: {e}")
                        else:
                            self.photo_label.configure(image="")
                        
                        # Display details with better formatting
                        details = f"{'='*40}\n"
                        details += f"  物品详情\n"
                        details += f"{'='*40}\n"
                        details += f"  ID:          {item[0]}\n"
                        details += f"  名称:        {item[1]}\n"
                        details += f"  类型:        {item[6]}\n"
                        details += f"  存放位置:    {item[5]}\n"
                        details += f"  描述:        {item[2]}\n"
                        details += f"  照片路径:    {item[3] or '无'}\n"
                        details += f"  音频路径:    {item[4] or '无'}\n"
                        details += f"  创建时间:    {item[7]}\n"
                        details += f"{'='*40}\n"
                        
                        self.details_text.configure(state="normal")
                        self.details_text.delete(1.0, tk.END)
                        self.details_text.insert(tk.END, details)
                        self.details_text.configure(state="disabled")
        
        tree.bind("<<TreeviewSelect>>", on_item_select)
        
        # Close button
        close_btn = ttk.Button(main_frame, text="关闭", command=items_window.destroy, style="Action.TButton")
        close_btn.pack(pady=(15, 0))
        
        # Focus on the window
        items_window.focus_set()

def main():
    root = tk.Tk()
    app = MemoryDrawerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()