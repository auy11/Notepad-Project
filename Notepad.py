import tkinter as tk
from tkinter import filedialog, messagebox, font
import os

class TextEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Text Editor")
        self.root.geometry("800x600")
        
        self.current_file = None
        self.text_changed = False
        
        self.setup_menu()
        self.setup_toolbar()
        self.setup_text_area()
        self.setup_statusbar()
        
        # Bind Ctrl+S for save
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-n>", lambda e: self.new_file())
        
        # Track text changes
        self.text_widget.bind("<<Modified>>", self.on_text_change)
    
    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_app)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Cut", command=self.cut_text, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy_text, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste_text, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Select All", command=self.select_all, accelerator="Ctrl+A")
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Zoom In", command=self.zoom_in)
        view_menu.add_command(label="Zoom Out", command=self.zoom_out)
        view_menu.add_command(label="Reset Zoom", command=self.reset_zoom)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def setup_toolbar(self):
        toolbar = tk.Frame(self.root, relief="raised", bd=1)
        toolbar.pack(side="top", fill="x")
        
        buttons = [
            ("📄 New", self.new_file),
            ("📂 Open", self.open_file),
            ("💾 Save", self.save_file),
            ("✂️ Cut", self.cut_text),
            ("📋 Copy", self.copy_text),
            ("📝 Paste", self.paste_text),
            ("🔍 Find", self.find_text),
            ("📊 Word Count", self.word_count)
        ]
        
        for text, command in buttons:
            btn = tk.Button(toolbar, text=text, command=command,
                           relief="flat", padx=5, pady=2)
            btn.pack(side="left", padx=2, pady=2)
        
        # Font size selector
        font_frame = tk.Frame(toolbar)
        font_frame.pack(side="right", padx=10)
        
        tk.Label(font_frame, text="Font Size:").pack(side="left")
        self.font_size = tk.StringVar(value="12")
        font_spinbox = tk.Spinbox(font_frame, from_=8, to=72,
                                 textvariable=self.font_size,
                                 width=5, command=self.change_font_size)
        font_spinbox.pack(side="left", padx=5)
    
    def setup_text_area(self):
        # Text widget with scrollbars
        text_frame = tk.Frame(self.root)
        text_frame.pack(fill="both", expand=True)
        
        # Vertical scrollbar
        v_scrollbar = tk.Scrollbar(text_frame)
        v_scrollbar.pack(side="right", fill="y")
        
        # Horizontal scrollbar
        h_scrollbar = tk.Scrollbar(text_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Text widget
        self.text_widget = tk.Text(text_frame,
                                  wrap="word",
                                  yscrollcommand=v_scrollbar.set,
                                  xscrollcommand=h_scrollbar.set,
                                  font=("Consolas", 12),
                                  undo=True,
                                  maxundo=-1)
        self.text_widget.pack(fill="both", expand=True)
        
        # Configure scrollbars
        v_scrollbar.config(command=self.text_widget.yview)
        h_scrollbar.config(command=self.text_widget.xview)
        
        # Line numbers
        self.line_numbers = tk.Text(text_frame, width=4, padx=3,
                                   takefocus=0, border=0,
                                   background="lightgray",
                                   state="disabled")
        self.line_numbers.pack(side="left", fill="y")
        
        # Update line numbers
        self.text_widget.bind("<<Modified>>", self.update_line_numbers)
        self.text_widget.bind("<KeyRelease>", self.update_line_numbers)
    
    def setup_statusbar(self):
        self.statusbar = tk.Label(self.root, text="Ready", 
                                 relief="sunken", anchor="w")
        self.statusbar.pack(side="bottom", fill="x")
        
        # Update cursor position
        self.text_widget.bind("<KeyRelease>", self.update_statusbar)
        self.text_widget.bind("<ButtonRelease>", self.update_statusbar)
    
    def update_line_numbers(self, event=None):
        # Get current line count
        line_count = self.text_widget.index("end-1c").split('.')[0]
        
        # Configure line numbers
        self.line_numbers.config(state="normal")
        self.line_numbers.delete(1.0, tk.END)
        
        for i in range(1, int(line_count) + 1):
            self.line_numbers.insert(tk.END, f"{i}\n")
        
        self.line_numbers.config(state="disabled")
    
    def update_statusbar(self, event=None):
        # Get cursor position
        cursor_pos = self.text_widget.index(tk.INSERT)
        line, col = cursor_pos.split('.')
        
        # Get word count
        content = self.text_widget.get(1.0, tk.END)
        words = len(content.split())
        chars = len(content)
        
        # Update status bar
        status_text = f"Line: {line}, Column: {col} | Words: {words} | Characters: {chars}"
        
        if self.current_file:
            filename = os.path.basename(self.current_file)
            status_text = f"{filename} | {status_text}"
        
        if self.text_changed:
            status_text += " | Modified"
        
        self.statusbar.config(text=status_text)
    
    def new_file(self):
        if self.text_changed:
            if not self.confirm_unsaved_changes():
                return
        
        self.text_widget.delete(1.0, tk.END)
        self.current_file = None
        self.text_changed = False
        self.root.title("Simple Text Editor - New File")
        self.update_statusbar()
        self.text_widget.focus()
    
    def open_file(self):
        if self.text_changed:
            if not self.confirm_unsaved_changes():
                return
        
        file_path = filedialog.askopenfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("HTML Files", "*.html;*.htm"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_widget.delete(1.0, tk.END)
                    self.text_widget.insert(1.0, content)
                
                self.current_file = file_path
                self.text_changed = False
                self.root.title(f"Simple Text Editor - {os.path.basename(file_path)}")
                self.update_statusbar()
                self.text_widget.edit_modified(False)
            
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file:\n{str(e)}")
    
    def save_file(self):
        if self.current_file:
            try:
                content = self.text_widget.get(1.0, tk.END)
                with open(self.current_file, 'w', encoding='utf-8') as file:
                    file.write(content)
                
                self.text_changed = False
                self.update_statusbar()
                self.statusbar.config(text=f"File saved: {self.current_file}")
                return True
            
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{str(e)}")
                return False
        else:
            return self.save_as_file()
    
    def save_as_file(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("HTML Files", "*.html"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            try:
                content = self.text_widget.get(1.0, tk.END)
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(content)
                
                self.current_file = file_path
                self.text_changed = False
                self.root.title(f"Simple Text Editor - {os.path.basename(file_path)}")
                self.update_statusbar()
                return True
            
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{str(e)}")
                return False
        
        return False
    
    def confirm_unsaved_changes(self):
        if self.text_changed:
            response = messagebox.askyesnocancel(
                "Unsaved Changes",
                "You have unsaved changes. Do you want to save them?"
            )
            
            if response is None:  # Cancel
                return False
            elif response:  # Yes
                return self.save_file()
            else:  # No
                return True
        
        return True
    
    def cut_text(self):
        self.text_widget.event_generate("<<Cut>>")
    
    def copy_text(self):
        self.text_widget.event_generate("<<Copy>>")
    
    def paste_text(self):
        self.text_widget.event_generate("<<Paste>>")
    
    def select_all(self):
        self.text_widget.tag_add("sel", "1.0", tk.END)
    
    def find_text(self):
        # Create find dialog
        find_dialog = tk.Toplevel(self.root)
        find_dialog.title("Find")
        find_dialog.geometry("400x150")
        find_dialog.transient(self.root)
        find_dialog.grab_set()
        
        tk.Label(find_dialog, text="Find:").pack(pady=10)
        
        find_entry = tk.Entry(find_dialog, width=40)
        find_entry.pack(pady=5)
        find_entry.focus()
        
        result_label = tk.Label(find_dialog, text="", fg="blue")
        result_label.pack(pady=5)
        
        def find_next():
            search_text = find_entry.get()
            if search_text:
                # Remove previous tags
                self.text_widget.tag_remove("found", "1.0", tk.END)
                
                # Search for text
                start_pos = self.text_widget.index(tk.INSERT)
                idx = self.text_widget.search(search_text, start_pos,
                                             nocase=1, stopindex=tk.END)
                
                if idx:
                    end_idx = f"{idx}+{len(search_text)}c"
                    self.text_widget.tag_add("found", idx, end_idx)
                    self.text_widget.tag_config("found", background="yellow")
                    
                    # Scroll to found text
                    self.text_widget.see(idx)
                    
                    # Update result label
                    result_label.config(text=f"Found at {idx}")
                    
                    # Update insert position
                    self.text_widget.mark_set(tk.INSERT, end_idx)
                else:
                    # Wrap around to beginning
                    idx = self.text_widget.search(search_text, "1.0",
                                                 nocase=1, stopindex=tk.END)
                    if idx:
                        end_idx = f"{idx}+{len(search_text)}c"
                        self.text_widget.tag_add("found", idx, end_idx)
                        self.text_widget.tag_config("found", background="yellow")
                        self.text_widget.see(idx)
                        result_label.config(text=f"Found at {idx} (wrapped)")
                        self.text_widget.mark_set(tk.INSERT, end_idx)
                    else:
                        result_label.config(text="Text not found", fg="red")
        
        tk.Button(find_dialog, text="Find Next", command=find_next,
                 width=15).pack(pady=10)
    
    def word_count(self):
        content = self.text_widget.get(1.0, tk.END)
        words = len(content.split())
        chars = len(content)
        lines = content.count('\n')
        
        messagebox.showinfo("Word Count",
                          f"Words: {words}\n"
                          f"Characters: {chars}\n"
                          f"Lines: {lines}")
    
    def change_font_size(self):
        try:
            size = int(self.font_size.get())
            current_font = font.Font(font=self.text_widget["font"])
            new_font = (current_font.actual()["family"], size)
            self.text_widget.config(font=new_font)
            self.line_numbers.config(font=("Arial", size))
        except:
            pass
    
    def zoom_in(self):
        try:
            current_size = int(self.font_size.get())
            self.font_size.set(str(current_size + 2))
            self.change_font_size()
        except:
            pass
    
    def zoom_out(self):
        try:
            current_size = int(self.font_size.get())
            if current_size > 6:
                self.font_size.set(str(current_size - 2))
                self.change_font_size()
        except:
            pass
    
    def reset_zoom(self):
        self.font_size.set("12")
        self.change_font_size()
    
    def on_text_change(self, event=None):
        self.text_changed = True
        self.update_statusbar()
        self.text_widget.edit_modified(False)
    
    def exit_app(self):
        if self.text_changed:
            if not self.confirm_unsaved_changes():
                return
        
        self.root.quit()
    
    def show_about(self):
        messagebox.showinfo("About Simple Text Editor",
                          "Simple Text Editor v1.0\n\n"
                          "A basic text editor built with Tkinter\n"
                          "Features:\n"
                          "• Open/Save files\n"
                          "• Cut/Copy/Paste\n"
                          "• Find text\n"
                          "• Word count\n"
                          "• Line numbers\n"
                          "• Undo/Redo\n\n"
                          "Built with Python and Tkinter")

# Run the editor
if __name__ == "__main__":
    root = tk.Tk()
    editor = TextEditor(root)
    root.mainloop()
