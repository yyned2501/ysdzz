---
name: "imouse"
description: "iMouse Python库封装，用于自动化控制iOS设备。Invoke when user wants to control iOS devices, automate iOS testing, or develop iOS automation scripts using imouse-py library."
---

# iMouse iOS设备自动化控制库

## 别名映射

当用户提到以下任意名称时，都指向 `imouse-py` 库（电脑通过USB/网络控制苹果手机的自动化库）：

| 别名 |
|------|
| `iMouse` / `爱鼠` / `爱鼠标` |
| `imouse` / `iMouse库` / `imouse-py` |
| `苹果群控` / `爱鼠群控` / `群控` |
| `爱鼠界面` / `爱鼠UI` / `imouse界面` |

### 典型触发词（10-15个代表性）

| 触发词 | 说明 |
|--------|------|
| "给我一个imouse例子" | 请求示例代码 |
| "给我一个爱鼠例子/爱鼠DEMO/苹果群控例子" | 请求示例代码 |
| "帮我写一个群控例子/demo" | 请求群控示例 |
| "爱鼠怎么用" | 询问使用方法 |
| "imouse截屏/截图" | 屏幕截图功能 |
| "爱鼠连点器/高速点击" | 快速点击功能 |
| "imouse找图/图色脚本" | 图像识别点击 |
| "爱鼠OCR/文字识别" | 文字识别（返回列表，含text/rect） |
| "爱鼠发送文本/中文/字符串/文字" | 文本输入（ASCII用HID，非ASCII用剪切板） |
| "imouse按Home键" | 键盘快捷键 |
| "爱鼠快捷指令" | 文件/剪切板操作 |
| "imouse上传文件" | 文件传输 |
| "爱鼠投屏" | 屏幕镜像 |
| "给我写一个xxx脚本" | 请求自动化脚本 |
| "批量控制手机" | 多设备控制 |
| "爱鼠事件" | 事件监听 |

---

## ⚡ 当用户请求写脚本时（交互式问答流程）

**重要**：当用户请求写脚本时（如"给我写一个xxx脚本"），你需要**一问一答收集需求**，不能直接生成代码。

### 标准问答流程

#### 1. 确认核心功能
> "你要实现什么功能？"

#### 2. 确认是否有倒计时/等待
> "看广告有没有倒计时？"
> - 如果有："倒计时区域在哪里？截图发给我"
> - 倒计时文字是什么样的？比如 "5秒"、"跳过"

#### 3. 确认OCR区域
> "要OCR识别的区域在哪里？"
> - 让用户截图标注
> - 或者问："是全屏识别还是某个区域？"

#### 4. 确认成功/可点击的关键词
> "看到什么文字就代表可以点击了？"
> 比如："领取成功"、"跳过"、"关闭"

#### 5. 确认点击位置
> "点击关闭/跳过按钮的位置在哪里？"
> - 让用户截图标注
> - 或者："是用找图方式还是固定坐标？"

#### 6. 确认循环次数或退出条件
> "要循环多少次？或者什么时候退出？"
> 比如："循环100次"、"手动退出"

### 看广告脚本示例问答

```
用户: 写一个看广告的脚本

你: 
1. "看广告有没有倒计时？"（有/没有）
2. "倒计时区域在哪里？截图给我"（或者描述位置）
3. "要OCR识别哪个区域？全屏还是某个区域？"
4. "看到什么文字就代表广告看完了？"（如"跳过"、"领取成功"）
5. "点击关闭/跳过按钮的位置在哪里？"（截图或坐标）
6. "要循环多少次？"
```

### 完整看广告脚本模板

```python
# -*- encoding: utf-8 -*-
import imouse
import time
import re

def watch_ad_script(device_id, countdown_area, keyword, close_btn_img):
    """看广告自动化脚本

    参数:
        device_id: 设备ID
        countdown_area: OCR区域 [[x1,y1],[x2,y2]]
        keyword: 可点击的关键词，如"跳过"、"领取成功"
        close_btn_img: 关闭按钮图片路径
    """
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    device = helper.get_device(device_id)

    print("开始看广告...")

    while True:
        # 1. 等待广告出现
        time.sleep(2)

        # 2. OCR识别倒计时区域
        ocr_results = device.image.ocr()
        all_text = " ".join([r.text for r in ocr_results])

        # 3. 提取倒计时数字
        match = re.search(r'(\d+)', all_text)
        if match:
            countdown = int(match.group(1))
            print(f"倒计时: {countdown}秒")
            time.sleep(countdown + 1)

        # 4. 查找可点击关键词
        click_now = any(kw in all_text for kw in [keyword])

        if click_now:
            # 5. 找图并点击关闭按钮
            results = device.image.find_image([close_btn_img])
            if results:
                x, y = results[0].centre
                device.mouse.click(x, y)
                print("点击关闭按钮")

        time.sleep(1)

    api.stop()
```

### 关键词提取技巧

```python
import re

# 从OCR文本中提取数字
def extract_countdown(ocr_text):
    """提取倒计时数字"""
    match = re.search(r'(\d+)', ocr_text)
    if match:
        return int(match.group(1))
    return None

# 示例
text = "倒计时 5 3 2 1"
countdown = extract_countdown(text)
print(f"倒计时: {countdown}秒")  # 输出: 5秒
```

---

## ⚡ 当用户请求 iMouse 示例时（自动执行）

**重要**：当用户请求"给我一个imouse例子"、"爱鼠例子"、"爱鼠demo"、"苹果群控"、"帮我写一个群控例子/demo"或类似请求时，你应该**自动帮用户完成以下所有步骤**，而不是只给代码：

### 步骤 1：自动创建虚拟环境

```bash
# 优先使用 Python 3.10 创建虚拟环境
# 如果有多个Python版本，按以下顺序查找：3.10 > 3.9 > 3.8 > 其他
py -3.10 -m venv .venv 2>nul || py -3.9 -m venv .venv 2>nul || py -3.8 -m venv .venv 2>nul || python -m venv .venv
```

### 步骤 2：自动激活虚拟环境并安装依赖

```bash
.venv\Scripts\activate && pip install imouse-py pillow
```

### 步骤 3：自动创建 main.py 示例文件

**使用 Write 工具创建文件，内容如下**：

```python
# -*- encoding: utf-8 -*-
import imouse
import time
from imouse.types import MouseSwipeParams, FunctionKeys


def get_device():
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    device = helper.device('FA:9E:10:3A:FE:E8')  # 替换为实际设备ID
    return api, device


def click(x, y):
    device.mouse.click(x, y)


def swipe_up():
    device.mouse.swipe(MouseSwipeParams(direction='up', len=0.6, steping=10, step_sleep=10))


def home():
    device.key_board.send_fn_key(FunctionKeys.HOME)


def screenshot():
    data = device.image.screenshot()
    if data:
        with open('screenshot.png', 'wb') as f:
            f.write(data)
        print("截图已保存")


def ocr():
    results = device.image.ocr()
    if (device.error_code is None) or (device.error_code == 0):
        if results and len(results) > 0:
            print(f"识别到 {len(results)} 个文字:")
            for i, result in enumerate(results):
                print(f"  [{i+1}] {result.text} - 位置: {result.rect}")
        else:
            print("未识别到文字")
    else:
        print(f"OCR识别失败: {device.error_msg} (code={device.error_code})")


def find_image(img_path, similarity=0.85):
    results = device.image.find_image([img_path], similarity=similarity)
    code = device.error_code
    if code is None or code == 0 or code == 33:
        if results and len(results) > 0:
            print(f"找到 {len(results)} 个图片:")
            for i, result in enumerate(results):
                print(f"  [{i+1}] 中心: {result.centre}, 位置: {result.rect}, 相似度: {result.similarity:.4f}")
        else:
            print("没有找到图片")
    else:
        print(f"找图失败: code={code}, msg={device.error_msg}")


def send_text(text):
    if text.isascii():
        device.key_board.send_keys(text)
    else:
        device.shortcut.clipboard_set(text)
        device.key_board.send_fn_key(FunctionKeys.PASTE)


def main():
    global device
    api, device = get_device()

    try:
        # 示例：OCR识别
        print("=== OCR识别 ===")
        ocr()

        # 示例：截图
        print("\n=== 截图 ===")
        screenshot()

        # 示例：找图并点击
        # find_image("button.png")

        # 示例：发送文本
        # send_text("Hello")
        # send_text("你好")

        # 示例：返回主页
        # home()

        # 示例：滑动屏幕
        # swipe_up()

        # 示例：点击坐标
        # click(100, 200)

    finally:
        api.stop()
        print("程序退出")


if __name__ == "__main__":
    main()
```

### 批量OCR识别

```python
def batch_ocr():
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    devices = helper.devices

    for i, device in enumerate(devices):
        results = device.image.ocr()
        if (device.error_code is None) or (device.error_code == 0):
            if results and len(results) > 0:
                print(f"[{device.info.name}] 识别到 {len(results)} 个文字:")
                for r in results:
                    print(f"  {r.text} - {r.rect}")
            else:
                print(f"[{device.info.name}] 未识别到文字")
        else:
            print(f"[{device.info.name}] OCR失败: {device.error_msg} (code={device.error_code})")

    api.stop()
```

### 批量找图点击

```python
def batch_find_image(img_path, similarity=0.85):
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    devices = helper.devices

    for i, device in enumerate(devices):
        results = device.image.find_image([img_path], similarity=similarity)
        code = device.error_code
        if code is None or code == 0 or code == 33:
            if results and len(results) > 0:
                print(f"[{device.info.name}] 找到 {len(results)} 个图片:")
                for j, r in enumerate(results):
                    print(f"  [{j+1}] 中心({r.centre[0]}, {r.centre[1]}) 区域{r.rect} 相似度{r.similarity:.4f}")
                    device.mouse.click(r.centre[0], r.centre[1])
            else:
                print(f"[{device.info.name}] 没有找到图片")
        else:
            print(f"[{device.info.name}] 找图失败: code={code}, msg={device.error_msg}")

    api.stop()
```

### 步骤 4：自动运行示例

```bash
python main.py
```

---

## 📚 完整快速开始（详细说明）

### 1. 创建虚拟环境（必须）

```bash
# 优先使用 Python 3.10 创建虚拟环境
# 如果有多个Python版本，按以下顺序查找：3.10 > 3.9 > 3.8 > 其他
py -3.10 -m venv .venv 2>nul || py -3.9 -m venv .venv 2>nul || py -3.8 -m venv .venv 2>nul || python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate

# macOS/Linux:
source .venv/bin/activate
```

### 2. 安装依赖（必须）

```bash
pip install imouse-py pillow
```

**注意**：必须同时安装 `imouse-py` 和 `pillow`，pillow 用于处理截图图像。

### 3. 基本连接

```python
import imouse

api = imouse.api(host='localhost')
helper = imouse.helper(api)

# 方式1：获取所有设备列表
devices = helper.devices
print(f"找到 {len(devices)} 个设备:")
for device in devices:
    print(f"  设备ID: {device.device_id}")

# 方式2：通过设备ID直接获取单个设备
device = helper.device('FA:9E:10:3A:FE:E8')

# 关闭连接（必须）
api.stop()
```

**重要**：关闭连接必须使用 `api.stop()`，不能使用 `api.close()`。这是因为 iMouse 内部使用 WebSocket 连接，必须调用 `stop()` 方法才能正确关闭后台线程。

### 配置日志输出（可选）

```python
import logging
from imouse.utils import logger

logger.configure(
    is_debug=True,              # 是否启用调试日志
    name='imouse',              # 日志名称
    log_dir='logs',             # 日志目录（默认 logs 文件夹）
    log_level=logging.DEBUG,    # 日志等级
    log_show_thread_id=False,   # 是否显示线程 ID
    log_show_file_and_line=False # 是否显示文件和行号
)
```

### 设备信息字段说明（DeviceInfo）

通过 `device.info` 获取设备详细信息：

| 字段 | 类型 | 说明 | 备注 |
|------|------|------|------|
| `device_id` | str | 设备唯一ID | MAC地址格式 |
| `device_name` | str | 设备名称 | 如 "iPhone 6s" |
| `name` | str | 自定义名称 | 用户设置 |
| `state` | int | **设备状态** | **0不在线，非0在线（判断用 `if info.state`）** |
| `rotate` | int | 屏幕角度 | 0竖屏, 1横屏 |
| `gid` | int | 分组ID | - |
| `gname` | str | 分组名称 | - |
| `width` | str | 逻辑分辨率宽 | 鼠标移动范围（找图/OCR/任何鼠标操作都基于此） |
| `height` | str | 逻辑分辨率高 | 鼠标移动范围（找图/OCR/任何鼠标操作都基于此） |
| `imgw` | int | 实际图片宽 | - |
| `imgh` | int | 实际图片高 | - |
| `ip` | str | 设备自身IP地址 | - |
| `mac` | str | 设备自身MAC地址 | - |
| `user_name` | str | 用户名称 | 手机关于里面设置的名称 |
| `version` | str | 系统版本 | 如 "15.7.3" |
| `model` | str | 内部型号 | 如 "iPhone8,1" |
| `srv_name` | str | 当前连接投屏名 | 如 "iMouseXP-7827" |
| `vid` | str | IM硬件VID | - |
| `pid` | str | IM硬件PID | - |
| `uid` | str | IM硬件UID | - |
| `uver` | str | 硬件版本 | - |
| `air_ratio` | int | 投屏分辨率 | 0使用全局设置 |
| `air_refresh` | int | 投屏刷新率 | 0使用全局设置 |
| `air_fps` | int | 投屏帧率 | 0使用全局设置 |
| `air_img_fps` | int | 投屏图像转换帧率 | 0使用全局设置 |
| `air_audio` | int | 投屏声音状态 | 0使用全局设置 |

## 事件处理示例

### 事件列表

| 事件名 | 回调参数 | 说明 |
|--------|----------|------|
| `im_connect` | `ver: str` | 连接内核成功 |
| `im_disconnect` | 无 | 与内核断开连接 |
| `dev_connect` | `DeviceInfo` | 设备连接 |
| `dev_disconnect` | `DeviceInfo` | 设备断开连接 |
| `dev_rotate` | `DeviceInfo` | 设备旋转 |
| `dev_change` | `DeviceInfo` | 设备改变 |
| `dev_delete` | `List[str]` | 设备删除 |
| `group_change` | `gid: str, name: str` | 分组改变 |
| `group_delete` | `List[str]` | 分组删除 |
| `usb_change` | `UsbInfo` | USB设备改变 |
| `airplay_connect_log` | `message: str` | 自动投屏日志 |
| `user_info` | `UserData` | 用户信息状态 |
| `im_log` | `message: str` | iMouse事件 |
| `error_push` | `message: str` | 错误推送 |

### 事件处理示例代码

```python
# -*- encoding: utf-8 -*-
import imouse
from imouse.api import event
from typing import List
from imouse.models import DeviceInfo, UsbInfo, UserData


def on_im_connect(ver: str):
    print(f"[事件] ✅ 连接内核成功: {ver}")


def on_im_disconnect():
    print(f"[事件] ❌ 与内核断开连接")


def on_dev_connect(device_info: DeviceInfo):
    print(f"[事件] 📱 有设备连接: {device_info.device_id}")


def on_dev_disconnect(device_info: DeviceInfo):
    print(f"[事件] 📱 有设备断开连接: {device_info.device_id}")


def on_dev_rotate(device_info: DeviceInfo):
    print(f"[事件] 📱 有设备发生旋转: {device_info.device_id}")


def on_dev_change(device_info: DeviceInfo):
    print(f"[事件] 📱 有设备改变: {device_info.device_id}")


def on_dev_delete(deviceid_list: List[str]):
    print(f"[事件] 🗑️  有设备删除: {deviceid_list}")


def on_group_change(gid: str, name: str):
    print(f"[事件] 📂 有分组改变: {gid} - {name}")


def on_group_delete(gid_list: List[str]):
    print(f"[事件] 🗑️  有分组删除: {gid_list}")


def on_usb_change(usb_info: UsbInfo):
    print(f"[事件] 🔌 有USB设备改变: {usb_info}")


def on_airplay_connect_log(message: str):
    print(f"[事件] 📺 自动投屏日志: {message}")


def on_user_info(data: UserData):
    from datetime import datetime
    create_time = datetime.fromtimestamp(data.create_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
    overdue_time = datetime.fromtimestamp(data.overdue_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
    print(f"[事件] 👤 用户信息状态:")
    print(f"  设备限额: {data.total_license}")
    print(f"  当前设备数: {data.dev_num}")
    print(f"  在线设备: {data.dev_online_num}")
    print(f"  手机号: {data.phone}")
    print(f"  创建时间: {create_time}")
    print(f"  到期时间: {overdue_time}")


def on_im_log(message: str):
    print(f"[事件] 📝 iMouse事件: {message}")


def on_error_push(message: str):
    print(f"[事件] ⚠️  错误推送: {message}")


def main():
    api = imouse.api(host='localhost')

    event.on("im_connect")(on_im_connect)
    event.on("im_disconnect")(on_im_disconnect)
    event.on("dev_connect")(on_dev_connect)
    event.on("dev_disconnect")(on_dev_disconnect)
    event.on("dev_rotate")(on_dev_rotate)
    event.on("dev_change")(on_dev_change)
    event.on("dev_delete")(on_dev_delete)
    event.on("group_change")(on_group_change)
    event.on("group_delete")(on_group_delete)
    event.on("usb_change")(on_usb_change)
    event.on("airplay_connect_log")(on_airplay_connect_log)
    event.on("user_info")(on_user_info)
    event.on("im_log")(on_im_log)
    event.on("error_push")(on_error_push)

    print("=" * 60)
    print("iMouse 事件监听已启动")
    print("=" * 60)
    print("等待事件发生...")
    print("按 Ctrl+C 退出程序")
    print("=" * 60)

    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在关闭程序...")
    finally:
        api.stop()
        print("连接已关闭，程序退出")


if __name__ == "__main__":
    main()
```

## 完整GUI应用示例

提供完整的 tkinter GUI 应用，包含表格视图（ListView风格）、设备预览、日志面板。

### GUI特点

✅ **表格视图（ttk.Treeview）**：类似C++ ListView，显示设备详细信息
✅ **设备预览**：实时显示设备截图，点击获取坐标
✅ **日志面板**：实时显示所有事件
✅ **多线程安全**：所有iMouse操作在独立线程，UI更新使用 queue.Queue
✅ **优雅退出**：正确调用 api.stop()

### GUI代码

```python
# -*- encoding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog, filedialog
import threading
import queue
import time
import sys
import imouse
from imouse.api import event
from typing import List
from imouse.models import DeviceInfo, UsbInfo, UserData
from imouse.types import FunctionKeys
from PIL import Image, ImageTk
import io


class iMouseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("iMouse iOS设备控制台")
        self.root.geometry("1400x900")

        self.api = None
        self.helper = None
        self.devices = []
        self.selected_device = None
        self.current_screenshot = None
        self.message_queue = queue.Queue()
        self.running = True

        self.img_original_size = None
        self.img_display_size = None

        self.log_message("🚀 开始初始化UI...")

        self.setup_ui()
        self.log_message("✅ UI初始化完成")

        self.log_message("🔄 启动iMouse连接...")
        self.start_imouse()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.log_message("✅ 程序已就绪，等待事件...")

    def log_message(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.message_queue.put(f"[{timestamp}] {message}")

    def setup_ui(self):
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.Frame(main_paned, width=400)
        main_paned.add(left_frame, weight=1)

        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=3)

        self.setup_device_table(left_frame)
        self.setup_control_panel(left_frame)
        self.setup_right_panel(right_frame)
        self.setup_log_panel()

    def setup_device_table(self, parent):
        title_label = ttk.Label(parent, text="📱 设备列表", font=("Arial", 14, "bold"))
        title_label.pack(pady=5)

        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("device_id", "status", "online", "type", "name")

        self.device_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=8
        )

        self.device_tree.heading("device_id", text="设备ID")
        self.device_tree.heading("status", text="状态")
        self.device_tree.heading("online", text="在线")
        self.device_tree.heading("type", text="类型")
        self.device_tree.heading("name", text="名称")

        self.device_tree.column("device_id", width=150, anchor="w")
        self.device_tree.column("status", width=80, anchor="center")
        self.device_tree.column("online", width=60, anchor="center")
        self.device_tree.column("type", width=80, anchor="center")
        self.device_tree.column("name", width=100, anchor="center")

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.device_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.device_tree.xview)
        self.device_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.device_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.device_tree.bind("<<TreeviewSelect>>", self.on_device_select)

        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.map("Treeview", background=[('selected', '#0078d7')])

    def setup_control_panel(self, parent):
        btn_frame = ttk.LabelFrame(parent, text="操作面板", padding=10)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        row1 = ttk.Frame(btn_frame)
        row1.pack(fill=tk.X, pady=2)
        ttk.Button(row1, text="🔄 刷新设备", command=self.refresh_devices).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row1, text="📷 截取屏幕", command=self.capture_screen).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        row2 = ttk.Frame(btn_frame)
        row2.pack(fill=tk.X, pady=2)
        ttk.Button(row2, text="🔗 连接投屏", command=self.connect_airplay).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row2, text="🔌 断开投屏", command=self.disconnect_airplay).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        row3 = ttk.Frame(btn_frame)
        row3.pack(fill=tk.X, pady=2)
        ttk.Button(row3, text="🔍 找图并点击", command=self.find_and_click).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row3, text="📝 OCR识别", command=self.ocr_recognize).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        row4 = ttk.Frame(btn_frame)
        row4.pack(fill=tk.X, pady=2)
        ttk.Button(row4, text="🏠 返回主界面", command=self.home_button).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row4, text="📷 发送图片", command=self.send_image).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row4, text="📤 发送文本", command=self.send_text).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        row5 = ttk.Frame(btn_frame)
        row5.pack(fill=tk.X, pady=2)
        ttk.Button(row5, text="🖱️ 点击(100,100)", command=self.click_position).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        row6 = ttk.Frame(btn_frame)
        row6.pack(fill=tk.X, pady=2)
        ttk.Button(row6, text="⏱️ 连点器测试", command=self.speed_click_test).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row6, text="🧮 计算器累加", command=self.calculator_test).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

    def setup_right_panel(self, parent):
        title_label = ttk.Label(parent, text="🖥️ 设备预览 - 点击图片获取坐标", font=("Arial", 14, "bold"))
        title_label.pack(pady=5)

        self.preview_frame = tk.Frame(parent, relief="sunken", borderwidth=2, background="#2a2a2a", width=400, height=700)
        self.preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.preview_frame.pack_propagate(False)

        self.screenshot_label = tk.Label(self.preview_frame, text="等待连接设备...\n\n请在左侧选择设备并点击\"截取屏幕\"",
                                        background="#2a2a2a", fg="#888888", font=("Arial", 12), cursor="cross", anchor="nw")
        self.screenshot_label.pack(fill=tk.BOTH, expand=True, anchor="nw")
        self.screenshot_label.bind("<Button-1>", self.on_screenshot_click)

        self.coord_label = tk.Label(parent, text="坐标: --", font=("Consolas", 10), anchor="w")
        self.coord_label.pack(fill=tk.X, padx=10, pady=2)

    def setup_log_panel(self):
        log_frame = ttk.LabelFrame(self.root, text="📋 日志信息", padding=5)
        log_frame.pack(fill=tk.X, expand=False, padx=10, pady=10)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, font=("Consolas", 9))
        self.log_text.pack(fill=tk.X, expand=False)

        control_frame = ttk.Frame(log_frame)
        control_frame.pack(fill=tk.X, pady=5)

        ttk.Button(control_frame, text="清除日志", command=self.clear_log).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="保存日志", command=self.save_log).pack(side=tk.LEFT, padx=5)

        self.root.after(100, self.process_message_queue)

    def process_message_queue(self):
        try:
            while True:
                message = self.message_queue.get_nowait()
                self.log_text.insert(tk.END, message + "\n")
                self.log_text.see(tk.END)
        except queue.Empty:
            pass

        if self.running:
            self.root.after(100, self.process_message_queue)

    def start_imouse(self):
        def connect():
            try:
                self.log_message("正在连接 iMouse 服务...")
                self.api = imouse.api(host='localhost')
                self.helper = imouse.helper(self.api)

                self.log_message("注册事件监听...")
                self.setup_events()

                self.log_message("刷新设备列表...")
                self.devices = self.helper.devices
                self.root.after(0, self.update_device_table)

                self.log_message("✅ 连接成功!")

            except Exception as e:
                import traceback
                error_msg = f"❌ 连接失败: {e}\n{traceback.format_exc()}"
                self.log_message(error_msg)

        threading.Thread(target=connect, daemon=True).start()

    def setup_events(self):
        event.on("im_connect")(self.on_im_connect)
        event.on("im_disconnect")(self.on_im_disconnect)
        event.on("dev_connect")(self.on_dev_connect)
        event.on("dev_disconnect")(self.on_dev_disconnect)
        event.on("dev_rotate")(self.on_dev_rotate)
        event.on("dev_change")(self.on_dev_change)
        event.on("dev_delete")(self.on_dev_delete)
        event.on("group_change")(self.on_group_change)
        event.on("group_delete")(self.on_group_delete)
        event.on("usb_change")(self.on_usb_change)
        event.on("airplay_connect_log")(self.on_airplay_connect_log)
        event.on("user_info")(self.on_user_info)
        event.on("im_log")(self.on_im_log)
        event.on("error_push")(self.on_error_push)

    def update_device_table(self):
        for item in self.device_tree.get_children():
            self.device_tree.delete(item)

        for device in self.devices:
            info = device.info
            values = (
                info.device_id,
                '在线' if info.state else '不在线',
                info.device_name,
                info.model,
                info.name,
            )
            self.device_tree.insert("", tk.END, values=values, tags=(info.device_id,))

        self.log_message(f"📱 发现 {len(self.devices)} 个设备")

    def on_device_select(self, event):
        selection = self.device_tree.selection()
        if selection:
            item = selection[0]
            values = self.device_tree.item(item, "values")
            device_id = values[0]

            for device in self.devices:
                if device.device_id == device_id:
                    self.selected_device = device
                    break

            if self.selected_device.info.state:
                self.capture_and_display_screen()
            else:
                self.screenshot_label.configure(text="设备不在线，无法截屏", image="")

    def capture_and_display_screen(self):
        try:
            self.root.update_idletasks()
            screenshot_data = self.selected_device.image.screenshot()
            if screenshot_data:
                img = Image.open(io.BytesIO(screenshot_data))
                self.img_original_size = (img.width, img.height)

                frame_w = self.preview_frame.winfo_width()
                frame_h = self.preview_frame.winfo_height()
                if frame_w <= 1 or frame_h <= 1:
                    frame_w, frame_h = 600, 400

                self.img_display_size = (frame_w, frame_h)
                img = img.resize((frame_w, frame_h), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.update_screenshot(photo)
            else:
                error_msg = self.selected_device.error_msg
                self.screenshot_label.configure(text=f"截屏失败: {error_msg or '无截图数据'}", image="")
                self.img_original_size = None
                self.img_display_size = None
        except Exception as e:
            self.screenshot_label.configure(text=f"截屏异常: {e}", image="")
            self.img_original_size = None
            self.img_display_size = None

    def on_screenshot_click(self, event):
        if not self.img_original_size or not self.img_display_size:
            return

        display_x, display_y = event.x, event.y
        orig_w, orig_h = self.img_original_size
        disp_w, disp_h = self.img_display_size

        scale_x = orig_w / disp_w
        scale_y = orig_h / disp_h

        real_x = int(display_x * scale_x)
        real_y = int(display_y * scale_y)

        real_x = max(0, min(real_x, orig_w - 1))
        real_y = max(0, min(real_y, orig_h - 1))

        coord_text = f"点击坐标: ({real_x}, {real_y})"
        self.coord_label.configure(text=coord_text)
        self.log_message(f"📍 {coord_text}")

        self.root.clipboard_clear()
        self.root.clipboard_append(f"{real_x}, {real_y}")

    def refresh_devices(self):
        if not self.helper:
            self.log_message("❌ iMouse未连接")
            return

        def do_refresh():
            try:
                self.devices = self.helper.devices
                self.root.after(0, self.update_device_table)
            except Exception as e:
                self.log_message(f"❌ 刷新设备失败: {e}")

        threading.Thread(target=do_refresh, daemon=True).start()

    def capture_screen(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        def do_capture():
            try:
                self.log_message("正在截取屏幕...")
                screenshot_data = self.selected_device.image.screenshot()
                if screenshot_data:
                    img = Image.open(io.BytesIO(screenshot_data))
                    img = img.resize((800, 500), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.root.after(0, self.update_screenshot, photo)
                    self.log_message("✅ 截图成功")
                else:
                    self.log_message(f"❌ 截图失败: {self.selected_device.error_msg}")
            except Exception as e:
                self.log_message(f"❌ 截图异常: {e}")

        threading.Thread(target=do_capture, daemon=True).start()

    def update_screenshot(self, photo):
        self.current_screenshot = photo
        self.screenshot_label.configure(image=photo, text="")

    def connect_airplay(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        def do_connect():
            try:
                console = self.helper.console
                ret = console.airplay.connect(self.selected_device.device_id)
                if ret:
                    self.log_message(f"✅ 投屏连接成功: {self.selected_device.device_id}")
                else:
                    self.log_message(f"❌ 投屏连接失败: {console.error_msg}")
            except Exception as e:
                self.log_message(f"❌ 投屏连接异常: {e}")

        threading.Thread(target=do_connect, daemon=True).start()

    def disconnect_airplay(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        def do_disconnect():
            try:
                console = self.helper.console
                ret = console.airplay.disconnect(self.selected_device.device_id)
                if ret:
                    self.log_message(f"✅ 断开投屏成功: {self.selected_device.device_id}")
                else:
                    self.log_message(f"❌ 断开投屏失败: {console.error_msg}")
            except Exception as e:
                self.log_message(f"❌ 断开投屏异常: {e}")

        threading.Thread(target=do_disconnect, daemon=True).start()

    def find_and_click(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        img_path = filedialog.askopenfilename(
            title="选择要查找的图片",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp"), ("所有文件", "*.*")]
        )
        if not img_path:
            return

        try:
            self.log_message(f"🔍 正在查找图片: {img_path}")
            results = self.selected_device.image.find_image([img_path])
            if results and len(results) > 0:
                result = results[0]
                self.log_message(f"✅ 找到图片，中心坐标: {result.centre}")
                self.selected_device.mouse.click(x=result.centre[0], y=result.centre[1])
                self.log_message(f"🖱️ 点击位置: {result.centre}")
            else:
                self.log_message(f"❌ 未找到图片: {img_path}")
        except Exception as e:
            self.log_message(f"❌ 找图异常: {e}")

    def ocr_recognize(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        try:
            self.log_message("📝 正在进行OCR识别...")
            results = self.selected_device.image.ocr()
            if results and len(results) > 0:
                self.log_message(f"✅ 识别到 {len(results)} 个文字:")
                for i, result in enumerate(results):
                    self.log_message(f"   [{i+1}] {result.text} - 位置: {result.rect}")
            else:
                self.log_message("❌ 未识别到文字")
        except Exception as e:
            self.log_message(f"❌ OCR异常: {e}")

    def home_button(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        try:
            self.log_message("🏠 正在返回主界面...")
            self.selected_device.key_board.send_fn_key(FunctionKeys.HOME)
            self.log_message("✅ 返回主界面成功")
        except Exception as e:
            self.log_message(f"❌ 返回主界面异常: {e}")

    def send_image(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        img_path = filedialog.askopenfilename(
            title="选择要发送的图片",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp"), ("所有文件", "*.*")]
        )
        if not img_path:
            return

        phone_path = simpledialog.askstring("保存路径", "请输入手机保存路径（如：Photos/test.png）:")
        if not phone_path:
            return

        try:
            self.log_message(f"📷 正在发送图片到 {phone_path}: {img_path}")
            result = self.selected_device.shortcut.file_upload([img_path], phone_path)
            if result:
                self.log_message("✅ 发送图片成功")
            else:
                self.log_message("❌ 发送图片失败，请确认手机已安装快捷指令并授权")
        except Exception as e:
            self.log_message(f"❌ 发送图片异常: {e}")

    def send_text(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        text = simpledialog.askstring("发送文本", "请输入要发送的文本:")
        if not text:
            return

        try:
            self.log_message(f"📤 正在发送文本: {text}")
            if text.isascii():
                result = self.selected_device.key_board.send_keys(text)
            else:
                self.selected_device.shortcut.clipboard_set(text)
                self.selected_device.key_board.send_fn_key(FunctionKeys.PASTE)
                result = True

            if result:
                self.log_message("✅ 文本发送成功")
            else:
                self.log_message(f"❌ 文本发送失败: {self.selected_device.error_msg}")
        except Exception as e:
            self.log_message(f"❌ 文本发送异常: {e}")

    def click_position(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        try:
            self.log_message("🖱️ 点击坐标 (100, 100)")
            self.selected_device.mouse.click(x=100, y=100)
            self.log_message("✅ 点击成功")
        except Exception as e:
            self.log_message(f"❌ 点击异常: {e}")

    def speed_click_test(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        count = simpledialog.askinteger("连点器", "请输入点击次数:", initialvalue=100, minvalue=1, maxvalue=10000)
        if not count:
            return

        x = simpledialog.askinteger("连点器", "请输入X坐标:", initialvalue=100, minvalue=0)
        y = simpledialog.askinteger("连点器", "请输入Y坐标:", initialvalue=100, minvalue=0)
        if x is None or y is None:
            return

        def do_click():
            try:
                self.log_message(f"⏱️ 开始连点测试: ({x}, {y}), 次数: {count}")
                self.selected_device.mouse.move(x, y)
                time.sleep(0.1)

                for i in range(count):
                    self.selected_device.mouse.down()
                    self.selected_device.mouse.up()

                self.log_message(f"✅ 连点完成! 共点击 {count} 次")
            except Exception as e:
                self.log_message(f"❌ 连点异常: {e}")

        threading.Thread(target=do_click, daemon=True).start()

    def calculator_test(self):
        if not self.selected_device:
            messagebox.showwarning("警告", "请先选择一个设备")
            return

        def do_test():
            try:
                self.log_message("🧮 计算器累加测试开始: 1+1+...+1=50")

                AC_BTN = (60, 403)
                NUM_1 = (59, 694)
                ADD_BTN = (353, 695)
                EQUAL_BTN = (353, 791)

                self.selected_device.mouse.click(AC_BTN[0], AC_BTN[1])
                time.sleep(0.05)

                for i in range(1, 50):
                    self.selected_device.mouse.move(ADD_BTN[0], ADD_BTN[1])
                    time.sleep(0.1)
                    self.selected_device.mouse.down()
                    self.selected_device.mouse.up()

                    self.selected_device.mouse.move(NUM_1[0], NUM_1[1])
                    time.sleep(0.1)
                    self.selected_device.mouse.down()
                    self.selected_device.mouse.up()

                self.selected_device.mouse.move(EQUAL_BTN[0], EQUAL_BTN[1])
                time.sleep(0.1)
                self.selected_device.mouse.down()
                self.selected_device.mouse.up()

                self.log_message("✅ 计算完成! 结果应该是 50")
            except Exception as e:
                self.log_message(f"❌ 计算异常: {e}")

        threading.Thread(target=do_test, daemon=True).start()

    def clear_log(self):
        self.log_text.delete(1.0, tk.END)

    def save_log(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".log",
            filetypes=[("Log files", "*.log"), ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.log_text.get(1.0, tk.END))
            self.log_message(f"💾 日志已保存到: {filename}")

    def on_im_connect(self, ver: str):
        self.log_message(f"✅ 连接内核成功: {ver}")
        self.root.after(0, self.refresh_devices)

    def on_im_disconnect(self):
        self.log_message("❌ 与内核断开连接")

    def on_dev_connect(self, device_info: DeviceInfo):
        self.log_message(f"📱 设备连接: {device_info.device_id}")
        self.root.after(0, self.refresh_devices)

    def on_dev_disconnect(self, device_info: DeviceInfo):
        self.log_message(f"📱 设备断开: {device_info.device_id}")
        self.root.after(0, self.refresh_devices)

    def on_dev_rotate(self, device_info: DeviceInfo):
        self.log_message(f"📱 设备旋转: {device_info.device_id}")

    def on_dev_change(self, device_info: DeviceInfo):
        self.log_message(f"📱 设备改变: {device_info.device_id}")
        self.root.after(0, self.refresh_devices)

    def on_dev_delete(self, deviceid_list: List[str]):
        self.log_message(f"🗑️  设备删除: {deviceid_list}")
        self.root.after(0, self.refresh_devices)

    def on_group_change(self, gid: str, name: str):
        self.log_message(f"📂 分组改变: {gid} - {name}")

    def on_group_delete(self, gid_list: List[str]):
        self.log_message(f"🗑️  分组删除: {gid_list}")

    def on_usb_change(self, usb_info: UsbInfo):
        self.log_message(f"🔌 USB设备改变: {usb_info}")

    def on_airplay_connect_log(self, message: str):
        self.log_message(f"📺 投屏日志: {message}")

    def on_user_info(self, data: UserData):
        from datetime import datetime
        create_time = datetime.fromtimestamp(data.create_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
        overdue_time = datetime.fromtimestamp(data.overdue_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
        info = f"👤 用户信息:\n"
        info += f"  设备限额: {data.total_license}\n"
        info += f"  当前设备数: {data.dev_num}\n"
        info += f"  在线设备: {data.dev_online_num}\n"
        info += f"  手机号: {data.phone}\n"
        info += f"  创建时间: {create_time}\n"
        info += f"  到期时间: {overdue_time}"
        self.log_message(info)

    def on_im_log(self, message: str):
        self.log_message(f"📝 iMouse事件: {message}")

    def on_error_push(self, message: str):
        self.log_message(f"⚠️  错误推送: {message}")

    def on_closing(self):
        if messagebox.askokcancel("退出", "确定要退出程序吗?"):
            self.running = False
            if self.api:
                self.api.stop()
            self.root.destroy()


def main():
    root = tk.Tk()
    app = iMouseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 常见问题

### 1. 程序无法退出/卡住

**原因**：iMouse 内部使用 WebSocket 连接并启动后台线程。

**解决**：必须调用 `api.stop()` 关闭连接，而不是 `api.close()`。

```python
finally:
    api.stop()  # 使用 stop() 而不是 close()
```

### 2. ModuleNotFoundError: No module named 'PIL'

**原因**：没有安装 pillow 图像处理库。

**解决**：
```bash
pip install pillow
```

### 3. GUI线程问题

**原因**：tkinter 不是线程安全的。

**解决**：所有 iMouse 操作在独立线程中执行，使用 `queue.Queue` 和 `root.after()` 更新UI。

```python
def do_operation():
    # 在独立线程中执行
    result = device.image.screenshot()
    # 使用 root.after() 更新UI
    self.root.after(0, self.update_ui, result)
```

## 鼠标操作

### 点击屏幕

```python
device.mouse.click(x=100, y=100)  # 点击屏幕坐标 (100, 100)
```

### 移动光标

```python
device.mouse.move(x=200, y=300)  # 移动光标到指定坐标
```

### 鼠标按下/弹起（高速点击）

> ⚠️ `mouse.click()` 内部有 150ms 延时，高速连点时需使用 `down()` 和 `up()` 组合：

```python
# 高速连点实现（无内置延时）
device.mouse.move(x, y)  # 先移动到目标位置
device.mouse.down()      # 按下
device.mouse.up()        # 弹起
```

### 自定义滑动（塞尔曲线+随机轨迹）

> ⚠️ HID鼠标是绝对坐标滑动，无法模拟真实手指滑动。反作弊检测可通过轨迹分析发现机器人行为。
> 建议使用塞尔曲线（Bezier）生成平滑随机轨迹，增加每次滑动轨迹的随机性：

```python
import math
import random

def bezier_curve(p0, p1, p2, p3, t):
    """三次塞尔曲线"""
    x = (1-t)**3 * p0[0] + 3*(1-t)**2*t * p1[0] + 3*(1-t)*t**2 * p2[0] + t**3 * p3[0]
    y = (1-t)**3 * p0[1] + 3*(1-t)**2*t * p1[1] + 3*(1-t)*t**2 * p2[1] + t**3 * p3[1]
    return (int(x), int(y))

def custom_swipe(sx, sy, ex, ey, steps=50):
    """自定义滑动：塞尔曲线+随机偏移
    sx, sy: 起始坐标
    ex, ey: 结束坐标
    steps: 步进次数
    """
    # 控制点（带随机偏移模拟真实手指）
    offset = 50
    p0 = (sx, sy)
    p3 = (ex, ey)
    p1 = (sx + random.randint(-offset, offset), sy + random.randint(-offset, offset))
    p2 = (ex + random.randint(-offset, offset), ey + random.randint(-offset, offset))

    # 按下
    device.mouse.move(sx, sy)
    device.mouse.down()

    # 沿塞尔曲线移动
    for i in range(steps):
        t = i / steps
        x, y = bezier_curve(p0, p1, p2, p3, t)
        device.mouse.move(x, y)
        time.sleep(0.01)  # 10ms间隔

    # 弹起
    device.mouse.up()

# 使用示例：向上滑动
custom_swipe(200, 700, 200, 300, steps=50)
```

### 输入文本并确认

> 当用户需要"在输入框输入文本"时，问清楚：1.输入框在哪里（找图还是固定坐标）2.确认键是什么（回车/发送/完成等）

```python
def input_text_and_confirm(text, input_x, input_y, confirm_key=None):
    """在输入框输入文本并按确认键
    text: 要输入的文本
    input_x, input_y: 输入框坐标（点击获取焦点）
    confirm_key: 确认键类型，如 'enter', 'done', 'send' 等
    """
    # 1. 点击输入框获取焦点
    device.mouse.click(input_x, input_y)
    time.sleep(0.3)

    # 2. 输入文本
    if text.isascii():
        device.key_board.send_keys(text)
    else:
        device.shortcut.clipboard_set(text)
        device.key_board.send_fn_key(FunctionKeys.PASTE)

    time.sleep(0.3)

    # 3. 按确认键
    if confirm_key:
        key_map = {
            'enter': FunctionKeys.ENTER,
            'done': FunctionKeys.DONE,
            'send': FunctionKeys.SEND,
            'search': FunctionKeys.SEARCH,
        }
        if confirm_key.lower() in key_map:
            device.key_board.send_fn_key(key_map[confirm_key.lower()])

# 使用示例：打开百度
# open_url("https://www.baidu.com")
def open_url(url):
    device.shortcut.exec_url(url)

# 使用示例：发送评论（输入框+发送按钮）
# input_text_and_confirm("评论内容", input_x=200, input_y=500, confirm_key='send')
```

> **快捷指令打开URL**（推荐方式，无需知道地址栏坐标）：
> ```python
> device.shortcut.exec_url("https://www.baidu.com")
> ```

### 连点器（用户只需提供坐标和次数）

```python
import imouse
import time

def fast_clicker(device_id, x, y, count=100):
    """高速连点器

    参数:
        device_id: 设备ID
        x, y: 点击坐标
        count: 点击次数
    """
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    device = helper.get_device(device_id)

    print(f"开始连点: ({x}, {y}), 次数: {count}")

    device.mouse.move(x, y)  # 先移动到目标位置
    time.sleep(0.1)  # 延时防止被识别为拖动

    for i in range(count):
        device.mouse.down()
        device.mouse.up()

    print(f"完成! 总点击 {count} 次")
    api.stop()

# 使用示例：用户只需提供坐标和次数
device_id = "AA:BB:CC:DD:EE:FF"  # 从 helper.devices 获取
fast_clicker(device_id, x=356, y=463, count=500)
```

### 计算器累加测试（1+1+...+1=50）

```python
import imouse
import time

def calculator_test(device_id):
    """计算器累加测试：1+1+...+1=50

    参数:
        device_id: 设备ID
    """
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    device = helper.get_device(device_id)

    AC_BTN = (60, 403)      # AC 清零
    NUM_1 = (59, 694)      # 数字1
    ADD_BTN = (353, 695)    # 加号
    EQUAL_BTN = (353, 791)  # 等号

    print("计算器累加测试开始...")

    device.mouse.click(AC_BTN[0], AC_BTN[1])
    time.sleep(0.05)

    for i in range(1, 50):
        device.mouse.move(ADD_BTN[0], ADD_BTN[1])
        time.sleep(0.1)
        device.mouse.down()
        device.mouse.up()

        device.mouse.move(NUM_1[0], NUM_1[1])
        time.sleep(0.1)
        device.mouse.down()
        device.mouse.up()

    device.mouse.move(EQUAL_BTN[0], EQUAL_BTN[1])
    time.sleep(0.1)
    device.mouse.down()
    device.mouse.up()

    print("计算完成！结果应该是 50")
    api.stop()

# 使用示例
device_id = "AA:BB:CC:DD:EE:FF"
calculator_test(device_id)
```

### 滑动屏幕

```python
from imouse.types import MouseSwipeParams

# 向上滑动屏幕，从屏幕下10%滑动到屏幕90%
ret = device.mouse.swipe(MouseSwipeParams(direction='up', len=0.9))
if ret:
    print("滑动成功")
else:
    print(f"滑动失败: {device.error_msg}")

# 抖音/微信短视频滑动示例（循环多次滑动）
ret = device.mouse.swipe(MouseSwipeParams(direction='up', len=0.6, steping=10, step_sleep=10))
```

### MouseSwipeParams 参数说明

| 参数 | 类型 | 说明 | 备注 |
|------|------|------|------|
| `button` | str | 1左键,2右键 | 为空默认左键 |
| `direction` | str | 滑动方向 | up/down/left/right |
| `len` | float | 滑动距离百分比 | 0.9表示从屏幕10%滑动到90% |
| `step_sleep` | int | 多次滑动间隔(毫秒) | steping>1时生效 |
| `steping` | int | 循环滑动次数 | **HID鼠标是绝对滑动，需多次模拟真实滑动效果** |
| `brake` | bool | 滑动完是否立即停止 | 防止误点 |
| `sx` | int | 起始X坐标 | 0使用自动计算 |
| `sy` | int | 起始Y坐标 | 0使用自动计算 |
| `ex` | int | 结束X坐标 | 0使用自动计算 |
| `ey` | int | 结束Y坐标 | 0使用自动计算 |

## 键盘操作

### 发送文本

**规则**：ASCII字符用HID键盘直接发送，非ASCII字符（如中文）用剪切板+粘贴。

```python
text = "Hello 123"
if text.isascii():
    # ASCII字符：直接用HID键盘发送，速度快
    device.key_board.send_keys(text)
else:
    # 非ASCII字符（如中文）：通过剪切板+粘贴发送
    device.shortcut.clipboard_set(text)
    device.key_board.send_fn_key(FunctionKeys.PASTE)
```

### 发送功能键（热键）

| 功能键 | 说明 | iOS兼容性 |
|--------|------|----------|
| `FunctionKeys.HOME` | 主页键 | 推荐，解决26.1之后版本失灵 |
| `FunctionKeys.GO_BACK` | 返回键 | 不是所有app都支持 |
| `FunctionKeys.APP_SWITCHER` | App切换器 | - |
| `FunctionKeys.CONTROL_CENTER` | 控制中心 | - |
| `FunctionKeys.NOTIFICATION_CENTER` | 通知中心 | - |
| `FunctionKeys.LOCK_SCREEN` | 锁屏 | - |
| `FunctionKeys.OPEN_ONSCREEN_KEYBOARD` | 打开屏幕键盘 | - |
| `FunctionKeys.SCREENSHOT` | 截屏 | - |
| `FunctionKeys.COPY` / `PASTE` / `SELECT_ALL` / `CUT` | 复制/粘贴/全选/剪切 | - |
| `FunctionKeys.UP_ARROW` / `DOWN_ARROW` / `LEFT_ARROW` / `RIGHT_ARROW` | 方向键 | - |
| `FunctionKeys.VOLUME_UP` / `VOLUME_DOWN` / `MUTE_SOUND_SWITCH` | 音量控制 | - |

```python
from imouse.types import FunctionKeys

result = device.key_board.send_fn_key(FunctionKeys.HOME)  # 返回主页
if not result:
    print(f"发送失败: {device.error_msg}")
```

## 快捷指令操作

> ⚠️ **注意**：以下功能需要手机安装并信任「快捷指令」App！
> 不懂的看群公告《如何添加快捷指令》教程！

### 快捷指令完整API列表

| 方法 | 说明 | 返回值 |
|------|------|--------|
| `shortcut.clipboard_set(text)` | 发送文字到手机剪切板 | True/False |
| `shortcut.clipboard_get()` | 获取手机剪切板内容 | str |
| `shortcut.exec_url(url)` | 打开URL | True/False |
| `shortcut.file_upload(files, path)` | 上传文件到手机 | List[FileResult] |
| `shortcut.file_down(path, files)` | 从手机下载文件 | True/False |
| `shortcut.file_get(path)` | 获取手机文件列表 | List[FileResult] |
| `shortcut.album_update(files, album_name)` | 上传图片到相册 | List[AlbumFileResult] |
| `shortcut.album_get(album_name, num)` | 获取相册列表 | List[AlbumFileResult] |
| `shortcut.album_down(files)` | 下载相册文件 | True/False |
| `shortcut.album_del(files)` | 删除相册文件 | List[AlbumFileResult] |
| `shortcut.album_clear(album_name)` | 清空相册 | List[AlbumFileResult] |
| `shortcut.switch_torch(state)` | 开关手电筒(0关/1开) | True/False |
| `shortcut.switch_bril(state)` | 设置屏幕亮度(0.0-1.0) | True/False |
| `shortcut.switch_wlan(state)` | 开关无线局域网(0关/1开) | True/False |
| `shortcut.switch_cdpd(state)` | 开关蜂窝数据(0关/1开) | True/False |
| `shortcut.switch_flight(state)` | 开关飞行模式(0关/1开) | True/False |
| `shortcut.switch_device(state)` | 重启/关闭手机 | True/False |
| `shortcut.device_ip()` | 获取外网IP | str |

### 系统控制

```python
# 开关手电筒
device.shortcut.switch_torch(1)  # 开
device.shortcut.switch_torch(0)  # 关

# 设置屏幕亮度 (0.0 - 1.0)
device.shortcut.switch_bril(0.5)  # 50%亮度

# 开关无线局域网
device.shortcut.switch_wlan(1)  # 开
device.shortcut.switch_wlan(0)  # 关

# 开关蜂窝数据
device.shortcut.switch_cdpd(1)  # 开
device.shortcut.switch_cdpd(0)  # 关

# 开关飞行模式
device.shortcut.switch_flight(1)  # 开
device.shortcut.switch_flight(0)  # 关

# 获取外网IP
ip = device.shortcut.device_ip()
print(f"外网IP: {ip}")
```

## 图像操作

### 截取屏幕

```python
# 截取设备屏幕，返回字节流数据（BMP格式）
screenshot_data = device.image.screenshot()

if screenshot_data:
    # 使用 PIL 处理截图
    from PIL import Image
    import io

    img = Image.open(io.BytesIO(screenshot_data))
    # 保存为文件
    img.save("screenshot.png")
    # 或显示在 GUI 中
    photo = ImageTk.PhotoImage(img)
    label.configure(image=photo)
else:
    # 截图失败，查看错误信息
    print(f"截图失败: {device.error_msg}")
```

### 点击图片获取坐标（图色脚本技巧）

> 在GUI中显示截图，用户点击图片即可获取手机屏幕上的真实坐标

```python
# 获取截图
screenshot_data = device.image.screenshot()
img = Image.open(io.BytesIO(screenshot_data))

# 显示图片（GUI应用）
photo = ImageTk.PhotoImage(img)
label.configure(image=photo)

# 用户点击图片时：
# 1. 获取点击位置 (click_x, click_y)
# 2. 计算缩放比例
scale_x = img.width / label.winfo_width()
scale_y = img.height / label.winfo_height()
# 3. 转换为真实坐标
real_x = int(click_x * scale_x)
real_y = int(click_y * scale_y)

# 4. 使用真实坐标点击
device.mouse.click(real_x, real_y)
```

### 查找图片

```python
# 查找图片（官方封装库）
# find_image 和 find_image_cv 返回结果处理方式相同
results = device.image.find_image(['button.png'], similarity=0.85)

code = device.error_code
msg = device.error_msg

if code is None or code == 0 or code == 33:
    if results and len(results) > 0:
        print(f"[{device.info.device_id}] ✓ 找到 {len(results)} 个图片:")
        for i, result in enumerate(results):
            print(f"    [{i+1}] 中心坐标: {result.centre}, 位置: {result.rect}, 相似度: {result.similarity:.4f}")
    else:
        print("没有找到图片")
else:
    print(f"找图失败: code={code}, msg={msg}")
```

### OpenCV找图（高精度）

```python
# OpenCV找图，集成opencv库，精度更高
# 插件在QQ群文件imouse插件里面的找图下载安装
# find_image 和 find_image_cv 返回结果处理方式相同
results = device.image.find_image_cv([img_path], similarity=similarity, rect=rect)

code = device.error_code
msg = device.error_msg

if code is None or code == 0 or code == 33:
    if results and len(results) > 0:
        print(f"[{device.info.device_id}] ✓ 找到 {len(results)} 个图片:")
        for i, result in enumerate(results):
            print(f"    [{i+1}] 中心坐标: {result.centre}, 位置: {result.rect}, 相似度: {result.similarity:.4f}")
    else:
        print("没有找到图片")
else:
    print(f"找图失败: code={code}, msg={msg}")
```

**找图返回状态码**：

| code | 说明 | 解决方案 |
|------|------|----------|
| 0 | 成功且找到图 | - |
| 25 | 设备不在线 | 检查设备连接 |
| 28 | 找图插件未安装 | 在QQ群文件imouse插件里面的找图下载安装 |
| 33 | 成功但没找到图 | list为空，需调整图片或区域 |

### OCR文字识别

```python
# 识别屏幕中的文字
# 返回列表，每个元素是 OcrResult 对象
results = device.image.ocr()

# OcrResult 结构:
#   text: 文字内容，如 "14:55"
#   centre: 中心坐标 [x, y]，用于点击
#   rect: 区域范围 [x1, y1, x2, y2]
#   similarity: 相似度

if (device.error_code is None) or (device.error_code == 0):
    if results and len(results) > 0:
        print(f"识别到 {len(results)} 个文字:")
        for i, result in enumerate(results):
            print(f"   [{i + 1}] {result.text} - 位置: {result.rect}")
        texts = [r.text for r in results]
    else:
        print("未识别到文字")
        texts = []
else:
    print(f"OCR识别失败: {device.error_msg}")
    print(f"OCR识别失败代码: {device.error_code}")
    texts = []
```

**OCR返回状态码**：

| code | 说明 | 解决方案 |
|------|------|----------|
| 0 | 成功 | - |
| 25 | 设备不在线 | 检查设备连接 |
| 28 | OCR插件未连接 | 在QQ群文件imouse插件里面的OCR下载安装 |

### 查找文字

```python
# 查找屏幕中包含指定文字的位置
results = device.image.find_text(['确定', '取消'], similarity=0.8)

for result in results:
    print(f"文字: {result.text}, 位置: {result.rect}")
```

### 多点找色

```python
from imouse.types import MultiColorParams

# 查找符合条件的多个颜色点
params = [
    MultiColorParams(x=100, y=100, color='FF0000'),
    MultiColorParams(x=200, y=200, color='00FF00'),
]
results = device.image.find_multi_color(params, all=True)
```

### 图色脚本自动化流程（找图→点击→发送文本）

> ⚠️ **找图时必须让用户提供截图路径和搜索区域**

```python
import imouse
import time
from imouse.types import FunctionKeys

def find_and_click(device, img_path, rect=None, similarity=0.85):
    """查找图片并点击

    参数:
        device: 设备对象
        img_path: 图片路径（用户提供截图）
        rect: 搜索区域 [[x1,y1],[x2,y2]]，不传则全屏搜索
        similarity: 相似度 0.0-1.0
    返回:
        (是否找到, x坐标, y坐标)
    """
    results = device.image.find_image([img_path], similarity=similarity, rect=rect)
    if results and len(results) > 0:
        result = results[0]
        x, y = result.centre
        device.mouse.click(x, y)
        return True, x, y
    return False, -1, -1

def send_text_via_clipboard(device, text, click_x, click_y):
    """通过剪切板发送文本（支持中文）

    参数:
        device: 设备对象
        text: 要发送的文本
        click_x, click_y: 点击位置（打开输入框）
    """
    device.mouse.click(click_x, click_y)
    time.sleep(0.5)

    device.shortcut.clipboard_set(text)
    device.key_board.send_fn_key(FunctionKeys.PASTE)
    time.sleep(0.5)

def auto_comment_example(device_id, keyword_img, comment_img, send_img):
    """自动化评论脚本示例

    参数:
        device_id: 设备ID
        keyword_img: 关键词图片路径
        comment_img: 评论输入框图片路径
        send_img: 发送按钮图片路径
    """
    api = imouse.api(host='localhost')
    helper = imouse.helper(api)
    device = helper.get_device(device_id)

    keywords = ["苹果", "电脑", "爱拍", "热门"]

    print("开始自动滑动...")
    while True:
        device.mouse.swipe('up')
        time.sleep(2)

        results = device.image.ocr()
        title_text = " ".join([r.text for r in results])

        matched = any(kw in title_text for kw in keywords)
        if matched:
            print(f"命中关键词: {title_text}")

            ok, x, y = find_and_click(device, keyword_img)
            if ok:
                print("找到点赞按钮并点击")

        time.sleep(1)

    api.stop()
```

## 投屏管理

```python
console = helper.console

# 投屏指定设备
ret = console.airplay.connect('FA:9E:10:3A:FE:E8')

# 断开指定设备投屏
ret = console.airplay.disconnect('FA:9E:10:3A:FE:E8')

# 投屏所有离线设备
ret = console.airplay.connect_all()
```

## 设备管理

```python
# 获取所有设备列表
ret = console.device.list_by_id()
print(ret)
```

## 底层API接口

iMouse 还提供底层的 HTTP 和 WebSocket API，可以直接调用。

### 基本信息

- **端口**: 9911
- **HTTP地址**: `http://服务器地址:9911/api`
- **WebSocket地址**: `ws://服务器地址:9911/api`
- **请求格式**: JSON

### 返回格式

所有接口调用后都会返回成功与否：
- `status` 为 `200` 代表成功，其他代表失败
- 失败信息在 `message` 中说明
- 调用结果在 `data` 内，`data` 内的 `code` 代表实际执行结果

### 状态码（code）说明

| code | 描述 |
|------|------|
| 0 | 成功 |
| 1 | id不存在 |
| 2 | 设备没有绑定硬件 |
| 3 | 硬件没有连接 |
| 4 | 采集失败 |
| 5 | 有设备正在采集 |
| 6 | 此设备id没有在采集鼠标 |
| 7 | 设备id不存在或设备在线 |
| 8 | 扫码打开成功 |
| 9 | 进入采集页面 |
| 10 | 硬件id为空 |
| 11 | 没有鼠标参数 |
| 12 | 有硬件和手机连接 |
| 13 | 硬件未和手机连接 |
| 14 | 开始工作 |
| 15 | 没有坐标 |
| 16 | 硬件无法工作(未知的错误) |
| 17 | 失败重试 |
| 18 | 失败停止 |
| 19 | 有硬件和电脑连接 |
| 20 | 有硬件和电脑断开连接 |
| 21 | 正在工作中 |
| 22 | 设备在线 |
| 23 | 硬件未绑定设备 |
| 24 | 硬件未打开 |
| 25 | 设备不在线 |
| 26 | 截图失败 |
| 27 | 路径不存在 |
| 28 | 插件未连接 |
| 29 | 调用插件接口超时 |
| 30 | 调用超时 |
| 31 | ocr没有识别到文字 |
| 32 | 没有找到文字 |
| 33 | 失败 |
| 34 | 请先移除分组内的设备 |
| 35 | 文件列表为空，或者列表内文件都不存在 |
| 36 | 参数错误 |
| 37 | 登录失败 |
| 38 | 注册失败 |
| 39 | 重置密码失败 |
| 40 | 发送验证码失败 |
| 41 | 不兼容的命令 |

### HTTP 请求示例

```python
import requests

response = requests.post('http://127.0.0.1:9911/api', json={
    'msgid': '12345',
    'method': 'device.list',
    'params': {}
})
print(response.json())
```

### WebSocket 请求示例

```python
import websockets
import asyncio
import json

async def call_api():
    async with websockets.connect('ws://127.0.0.1:9911/api') as ws:
        await ws.send(json.dumps({
            'msgid': '12345',
            'method': 'device.list',
            'params': {}
        }))
        response = await ws.recv()
        print(json.loads(response))

asyncio.run(call_api())
```

## 注意事项

1. **需要硬件**: 必须使用 iMouse XP 版配套硬件才能使用
2. **网络连接**: 确保电脑与 iMouse 服务端正常连接
3. **设备ID**: 使用设备前需先获取正确的设备ID
4. **无越狱**: 支持标准iOS设备，无需越狱
5. **必须安装pillow**: `pip install pillow` 用于处理截图
6. **必须使用api.stop()**: 关闭连接必须调用 `stop()` 方法