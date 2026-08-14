import os
import io
import zipfile
import urllib.request
import json
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image

# 基础配置路径
TARGET_DIR = os.path.join("图腾玩偶材质包", "assets", "minecraft", "textures", "item")
TARGET_FILE = os.path.join(TARGET_DIR, "user.png")
ZIP_NAME = "图腾玩偶材质包.zip"
API_BASE_URL = "https://uapis.cn/api/v1/game/minecraft/userinfo?username="
BILIBILI_URL = "https://space.bilibili.com/398211438"


def ensure_target_dir():
    """确保目标文件目录存在"""
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)


def save_image_to_target(img: Image.Image):
    """保存并替换 user.png"""
    ensure_target_dir()
    # 转换为 RGBA 格式并保存
    img = img.convert("RGBA")
    img.save(TARGET_FILE, "PNG")


def make_zip_package():
    """将整个材质包文件夹打包为 ZIP 文件"""
    folder_to_zip = "图腾玩偶材质包"
    if not os.path.exists(folder_to_zip):
        messagebox.showerror("错误", f"找不到文件夹 '{folder_to_zip}' 喵！")
        return False

    try:
        with zipfile.ZipFile(ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(folder_to_zip):
                for file in files:
                    file_path = os.path.join(root, file)
                    # 保持相对路径归档
                    arcname = os.path.relpath(file_path, start=".")
                    zipf.write(file_path, arcname)
        return True
    except PermissionError:
        messagebox.showerror(
            "权限错误",
            f"无法写入 '{ZIP_NAME}' 喵！\n请检查 zip 文件或材质包文件夹是否被解压软件、看图工具或 Minecraft 游戏占用喵！"
        )
        return False
    except Exception as e:
        messagebox.showerror("打包失败", f"打包时出现未预期的错误喵:\n{e}")
        return False


def handle_local_import():
    """选择本地图片导入"""
    file_path = filedialog.askopenfilename(
        title="选择本地皮肤/图片喵",
        filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp"), ("所有文件", "*.*")]
    )
    if not file_path:
        return

    try:
        img = Image.open(file_path)
        save_image_to_target(img)
        
        if make_zip_package():
            messagebox.showinfo("成功", f"成功替换本地图片，并打包为 '{ZIP_NAME}' 喵！")
    except Exception as e:
        messagebox.showerror("错误", f"处理本地文件失败喵:\n{e}")


def handle_api_download():
    """通过 API 获取皮肤并替换"""
    username = entry_username.get().strip()
    if not username:
        messagebox.showwarning("提示", "请输入 Minecraft 游戏名喵！")
        return

    url = f"{API_BASE_URL}{username}"
    
    try:
        # 请求 API 数据
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            if response.status != 200:
                messagebox.showerror("错误", "API 请求失败喵！")
                return
            data = json.loads(response.read().decode('utf-8'))

        # 解析 skin_url
        skin_url = data.get("skin_url")
        if not skin_url:
            messagebox.showerror("错误", f"未找到玩家 '{username}' 的皮肤链接喵！")
            return

        # 下载皮肤图片
        skin_req = urllib.request.Request(skin_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(skin_req) as skin_resp:
            skin_data = skin_resp.read()

        # 处理图片
        img = Image.open(io.BytesIO(skin_data))
        save_image_to_target(img)

        # 打包 ZIP
        if make_zip_package():
            messagebox.showinfo("成功", f"成功获取 '{username}' 的皮肤并打包为 '{ZIP_NAME}' 喵！")

    except Exception as e:
        messagebox.showerror("错误", f"获取皮肤失败喵:\n{e}")


def open_bilibili(event=None):
    """在浏览器中打开 B 站主页"""
    webbrowser.open_new(BILIBILI_URL)


# 创建 GUI 界面
def create_ui():
    root = tk.Tk()
    root.title("图腾玩偶材质包替换工具 喵~")
    root.geometry("420x280")
    root.resizable(False, False)

    # 标题标签
    lbl_title = tk.Label(root, text="图腾玩偶材质包生成器", font=("Microsoft YaHei", 14, "bold"))
    lbl_title.pack(pady=10)

    # 本地导入按钮
    btn_local = tk.Button(root, text="1. 选择本地图片/皮肤导入喵", font=("Microsoft YaHei", 10), command=handle_local_import, bg="#e1f5fe")
    btn_local.pack(fill="x", padx=40, pady=5)

    # 分隔标识
    lbl_or = tk.Label(root, text="--- 或者 ---", fg="gray")
    lbl_or.pack(pady=5)

    # API 玩家名输入框与按钮框架
    frame_api = tk.Frame(root)
    frame_api.pack(pady=5)

    lbl_user = tk.Label(frame_api, text="游戏名:")
    lbl_user.pack(side="left", padx=5)

    global entry_username
    entry_username = tk.Entry(frame_api, width=18)
    entry_username.pack(side="left", padx=5)

    btn_api = tk.Button(frame_api, text="在线获取并打包", command=handle_api_download, bg="#e8f5e9")
    btn_api.pack(side="left", padx=5)

    # 页脚：作者信息与 Bilibili 链接
    frame_footer = tk.Frame(root)
    frame_footer.pack(side="bottom", pady=12)

    lbl_author = tk.Label(frame_footer, text="程序由 Vcode 制作喵 | ", font=("Microsoft YaHei", 9), fg="#555555")
    lbl_author.pack(side="left")

    lbl_bilibili = tk.Label(
        frame_footer,
        text="哔哩哔哩主页",
        font=("Microsoft YaHei", 9, "underline"),
        fg="#00a1d6",
        cursor="hand2"
    )
    lbl_bilibili.pack(side="left")
    # 绑定鼠标左键点击事件
    lbl_bilibili.bind("<Button-1>", open_bilibili)

    root.mainloop()


if __name__ == "__main__":
    create_ui()