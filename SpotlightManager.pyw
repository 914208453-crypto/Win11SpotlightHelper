# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox
import winreg
import ctypes
import sys
import os

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Explorer\HideDesktopIcons\NewStartPanel"
ICON_GUID = "{2cc5ca98-6485-489a-920e-b3e88a6ccce3}"

def get_status():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH)
        value, _ = winreg.QueryValueEx(key, ICON_GUID)
        winreg.CloseKey(key)
        return "hidden" if value == 1 else "visible"
    except:
        return "visible"

def refresh_desktop():
    """强力刷新桌面 - 多种方法确保生效"""
    try:
        # 方法1: SystemParametersInfo - 更新桌面设置
        ctypes.windll.user32.SystemParametersInfoW(0x0014, 0, None, 0)
        
        # 方法2: SHChangeNotify - 通知资源管理器更新
        SHCNE_ASSOCCHANGED = 0x08000000
        ctypes.windll.shell32.SHChangeNotify(SHCNE_ASSOCCHANGED, 0, None, None)
        
        # 方法3: 发送 F5 键到桌面窗口
        def send_f5_to_desktop():
            # 查找桌面窗口
            desktop_hwnd = ctypes.windll.user32.FindWindowW("Progman", "Program Manager")
            if desktop_hwnd == 0:
                desktop_hwnd = ctypes.windll.user32.FindWindowW("WorkerW", None)
            
            if desktop_hwnd != 0:
                # 发送 F5 (刷新键)
                WM_KEYDOWN = 0x0100
                WM_KEYUP = 0x0101
                VK_F5 = 0x74
                ctypes.windll.user32.PostMessageW(desktop_hwnd, WM_KEYDOWN, VK_F5, 0)
                ctypes.windll.user32.PostMessageW(desktop_hwnd, WM_KEYUP, VK_F5, 0)
        
        send_f5_to_desktop()
        
        # 方法4: 刷新图标缓存
        try:
            # 更新图标缓存区域
            ctypes.windll.user32.SystemParametersInfoW(0x0014, 0, None, 0x01)
        except:
            pass
            
        return True
    except Exception as e:
        return False

def set_status(hide=True):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, ICON_GUID, 0, winreg.REG_DWORD, 1 if hide else 0)
        winreg.CloseKey(key)
        
        # 强力刷新桌面
        refresh_desktop()
        
        return True
    except Exception as e:
        messagebox.showerror("错误", f"修改注册表失败:\n{str(e)}\n\n请以管理员身份运行！")
        return False

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Win11 Desktop Spotlight Tool")
        self.root.geometry("520x400")
        self.root.resizable(False, False)

        # Colors
        bg = '#1e1e2e'
        card = '#2d2d44'
        text = '#cdd6f4'
        text2 = '#a6adc8'
        accent = '#89b4fa'
        self.btn_hide = '#f38ba8'
        self.btn_show = '#a6e3a1'

        self.root.configure(bg=bg)

        # Center window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 520) // 2
        y = (self.root.winfo_screenheight() - 400) // 2
        self.root.geometry(f'+{x}+{y}')

        # Title
        tk.Label(root, text="Win11 Spotlight Tool", bg=bg, fg=text,
                font=('Microsoft YaHei UI', 18, 'bold')).pack(pady=(25, 5))

        tk.Label(root, text="Manage Windows Desktop Spotlight Icon", bg=bg, fg=text2,
                font=('Microsoft YaHei UI', 11)).pack(pady=(0, 20))

        # Status card
        card_frame = tk.Frame(root, bg=card, highlightthickness=2, highlightbackground=accent, bd=0)
        card_frame.pack(fill=tk.X, padx=50, pady=10)

        tk.Label(card_frame, text="Current Status", bg=card, fg=text2,
                font=('Microsoft YaHei UI', 12)).pack(pady=(20, 8))

        self.status_label = tk.Label(card_frame, text="Checking...", bg=card, fg=accent,
                                    font=('Microsoft YaHei UI', 16, 'bold'))
        self.status_label.pack(pady=5)

        self.status_desc = tk.Label(card_frame, text="", bg=card, fg=text2,
                                   font=('Microsoft YaHei UI', 10))
        self.status_desc.pack(pady=(5, 20))

        # Buttons
        btn_frame = tk.Frame(root, bg=bg)
        btn_frame.pack(pady=30)

        self.hide_btn = tk.Button(btn_frame, text="Hide Icon", bg=self.btn_hide, fg='#1e1e2e',
                                 font=('Microsoft YaHei UI', 12, 'bold'),
                                 relief=tk.FLAT, cursor='hand2',
                                 command=self.hide, width=12, height=2)
        self.hide_btn.pack(side=tk.LEFT, padx=20)

        self.show_btn = tk.Button(btn_frame, text="Show Icon", bg=self.btn_show, fg='#1e1e2e',
                                 font=('Microsoft YaHei UI', 12, 'bold'),
                                 relief=tk.FLAT, cursor='hand2',
                                 command=self.show, width=12, height=2)
        self.show_btn.pack(side=tk.LEFT, padx=20)

        # Footer
        tk.Label(root, text="Tip: Hiding icon won't affect wallpaper rotation",
                bg=bg, fg=text2, font=('Microsoft YaHei UI', 9)).pack(side=tk.BOTTOM, pady=15)

        self.update_ui()

    def update_ui(self):
        status = get_status()
        if status == "hidden":
            self.status_label.config(text="Hidden", fg=self.btn_hide)
            self.status_desc.config(text='Desktop icon is currently hidden')
            self.hide_btn.config(state=tk.DISABLED, bg='#444466')
            self.show_btn.config(state=tk.NORMAL, bg=self.btn_show)
        else:
            self.status_label.config(text="Visible", fg=self.btn_show)
            self.status_desc.config(text='Desktop icon is currently visible')
            self.hide_btn.config(state=tk.NORMAL, bg=self.btn_hide)
            self.show_btn.config(state=tk.DISABLED, bg='#444466')

    def hide(self):
        if set_status(hide=True):
            self.update_ui()
            messagebox.showinfo("Success", "Icon hidden!\n\nDesktop refreshed automatically.")

    def show(self):
        if set_status(hide=False):
            self.update_ui()
            messagebox.showinfo("Success", "Icon restored!\n\nDesktop refreshed automatically.")

def main():
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        return

    root = tk.Tk()
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    app = App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
