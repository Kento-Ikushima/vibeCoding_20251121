"""
Main GUI application for Auto Operation Guide Generator.
"""
import tkinter as tk
from tkinter import messagebox, ttk
import os
import webbrowser
from recorder import ClickRecorder
from image_processor import ImageProcessor
from report_generator import ReportGenerator


class AutoGuideApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Operation Guide Generator")
        self.root.geometry("480x420")
        self.root.resizable(False, False)
        
        # Make window always on top
        self.root.attributes('-topmost', True)
        
        # Initialize components
        self.recorder = ClickRecorder()
        self.image_processor = ImageProcessor()
        self.report_generator = ReportGenerator()
        
        self.is_recording = False
        
        # Setup UI
        self._setup_ui()
        
    def _setup_ui(self):
        """Create the user interface."""
        # Main frame with gradient-like background
        main_frame = tk.Frame(self.root, bg="#667eea", padx=30, pady=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="📋 操作ガイド生成ツール",
            font=("Segoe UI", 18, "bold"),
            bg="#667eea",
            fg="white"
        )
        title_label.pack(pady=(0, 20))
        
        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="準備完了",
            font=("Segoe UI", 11),
            bg="#667eea",
            fg="white"
        )
        self.status_label.pack(pady=(0, 10))
        
        # Click counter
        self.counter_label = tk.Label(
            main_frame,
            text="キャプチャ数: 0",
            font=("Segoe UI", 10),
            bg="#667eea",
            fg="white"
        )
        self.counter_label.pack(pady=(0, 20))
        
        # Button frame with flexible layout
        button_frame = tk.Frame(main_frame, bg="#667eea")
        button_frame.pack(fill=tk.BOTH, expand=True, pady=15, padx=5)
        button_frame.grid_columnconfigure(0, weight=1)
        
        # Start/Stop button
        self.record_button = tk.Button(
            button_frame,
            text="🔴 録画開始",
            font=("Segoe UI", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            activebackground="#45a049",
            activeforeground="white",
            relief=tk.FLAT,
            pady=15,
            cursor="hand2",
            command=self._toggle_recording
        )
        self.record_button.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        # Generate button
        self.generate_button = tk.Button(
            button_frame,
            text="📄 HTML生成",
            font=("Segoe UI", 12, "bold"),
            bg="#2196F3",
            fg="white",
            activebackground="#0b7dda",
            activeforeground="white",
            relief=tk.FLAT,
            pady=15,
            cursor="hand2",
            state=tk.DISABLED,
            command=self._generate_html
        )
        self.generate_button.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        
        # Clear button
        self.clear_button = tk.Button(
            button_frame,
            text="🗑️ クリア",
            font=("Segoe UI", 10),
            bg="#f44336",
            fg="white",
            activebackground="#da190b",
            activeforeground="white",
            relief=tk.FLAT,
            pady=12,
            cursor="hand2",
            command=self._clear_data
        )
        self.clear_button.grid(row=2, column=0, sticky="ew", padx=5, pady=5)
        
        # Update counter periodically
        self._update_counter()
        
    def _toggle_recording(self):
        """Toggle recording on/off."""
        if not self.is_recording:
            # Start recording
            self.recorder.start_recording()
            self.is_recording = True
            self.record_button.config(
                text="⏹️ 録画停止",
                bg="#f44336",
                activebackground="#da190b"
            )
            self.status_label.config(text="録画中... クリックを検出しています")
            self.generate_button.config(state=tk.DISABLED)
        else:
            # Stop recording
            self.recorder.stop_recording()
            self.is_recording = False
            self.record_button.config(
                text="🔴 録画開始",
                bg="#4CAF50",
                activebackground="#45a049"
            )
            
            # Remove first and last clicks (start/stop button clicks)
            click_count = self.recorder.get_click_count()
            if click_count > 0:
                # Remove the first click (start button)
                if len(self.recorder.clicks) > 0:
                    self.recorder.clicks.pop(0)
                    print("Removed first click (start button)")
                
                # Remove the last click (stop button)
                if len(self.recorder.clicks) > 0:
                    self.recorder.clicks.pop()
                    print("Removed last click (stop button)")
            
            remaining_clicks = self.recorder.get_click_count()
            self.status_label.config(text=f"録画停止 ({remaining_clicks}ステップ)")
            
            # Enable generate button if we have clicks
            if remaining_clicks > 0:
                self.generate_button.config(state=tk.NORMAL)
            else:
                messagebox.showinfo("情報", "有効なクリックが記録されませんでした。\n開始・停止ボタン以外のクリックを記録してください。")
                
    def _update_counter(self):
        """Update the click counter display."""
        count = self.recorder.get_click_count()
        self.counter_label.config(text=f"キャプチャ数: {count}")
        
        # Schedule next update
        self.root.after(500, self._update_counter)
        
    def _generate_html(self):
        """Generate the HTML operation guide."""
        clicks = self.recorder.get_clicks()
        
        if not clicks:
            messagebox.showwarning("警告", "キャプチャされた操作がありません。")
            return
        
        try:
            self.status_label.config(text="HTML生成中...")
            self.root.update()
            
            # Process images
            image_filenames = []
            for i, click in enumerate(clicks, 1):
                filename = self.image_processor.process_and_save(
                    click['image'],
                    click['x'],
                    click['y'],
                    i
                )
                image_filenames.append(filename)
            
            # Generate HTML
            output_path = self.report_generator.generate_html(clicks, image_filenames)
            
            self.status_label.config(text="生成完了！")
            
            # Show success message
            result = messagebox.askyesno(
                "成功",
                f"操作ガイドを生成しました！\n\n保存先: {os.path.abspath(output_path)}\n\nブラウザで開きますか？"
            )
            
            if result:
                webbrowser.open(os.path.abspath(output_path))
                
        except Exception as e:
            messagebox.showerror("エラー", f"HTML生成中にエラーが発生しました:\n{str(e)}")
            self.status_label.config(text="エラー発生")
            
    def _clear_data(self):
        """Clear all recorded data."""
        if self.is_recording:
            messagebox.showwarning("警告", "録画を停止してからクリアしてください。")
            return
        
        if self.recorder.get_click_count() == 0:
            messagebox.showinfo("情報", "クリアするデータがありません。")
            return
        
        result = messagebox.askyesno("確認", "記録されたデータをすべてクリアしますか？")
        if result:
            self.recorder.clicks = []
            self.image_processor.clear_output_dir()
            self.generate_button.config(state=tk.DISABLED)
            self.status_label.config(text="データをクリアしました")
            

def main():
    root = tk.Tk()
    app = AutoGuideApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
