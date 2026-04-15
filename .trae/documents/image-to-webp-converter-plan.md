# 图片转 WebP 转换器 - 实现计划

## 项目概述
创建一个带有 GUI 界面的图片转 WebP 工具，允许用户通过图形界面选择输入文件夹或图片文件，将其转换为 WebP 格式。

## 功能需求

### 核心功能
1. **GUI 界面**
   - 美观的用户界面
   - 文件/文件夹选择按钮
   - 拖放支持（可选）
   - 进度显示
   - 转换结果展示

2. **输入处理**
   - 支持选择单个图片文件（png, jpeg, jpg, bmp, gif, tiff 等）
   - 支持选择文件夹（包含多个图片）
   - 支持拖放文件/文件夹到界面

3. **输出规则**
   - **文件夹输入**: 在同级目录下创建 `原文件夹名-webp` 文件夹，保持原有目录结构，所有图片转为 webp 格式
   - **单文件输入**: 输出文件名保持不变，仅扩展名改为 `.webp`

4. **转换选项**
   - WebP 质量调节（0-100）
   - 保留/删除原文件选项
   - 是否包含子文件夹选项

5. **支持的图片格式**
   - PNG
   - JPEG/JPG
   - BMP
   - GIF（静态/动态）
   - TIFF
   - 其他常见格式

## 技术选型

### 编程语言
- **Python** - 适合图像处理，有丰富的库支持

### GUI 框架
- **PyQt6** 或 **PySide6** - 功能强大，界面美观
- 备选：**tkinter** - Python 内置，无需额外安装

### 依赖库
- `Pillow` - Python 图像处理库，支持多种格式转换
- `PyQt6` / `PySide6` - GUI 框架
- `pathlib` - 路径处理

## 项目结构

```
imageToWebp/
├── .trae/
│   └── documents/
│       └── image-to-webp-converter-plan.md  # 本计划文件
├── src/
│   ├── __init__.py
│   ├── converter.py      # 核心转换逻辑
│   ├── gui.py            # GUI 界面
│   └── main.py           # 程序入口
├── assets/               # 资源文件（图标等）
├── requirements.txt      # 依赖列表
└── README.md            # 使用说明
```

## GUI 界面设计

### 主窗口布局
```
+--------------------------------------------------+
|           图片转 WebP 转换器                      |
+--------------------------------------------------+
|                                                  |
|  [选择文件]  [选择文件夹]                        |
|                                                  |
|  已选择: /path/to/input                          |
|                                                  |
|  输出位置: /path/to/output-webp                  |
|                                                  |
|  [x] 包含子文件夹                                |
|  [ ] 转换后删除原文件                            |
|                                                  |
|  质量: [====|========] 80                        |
|                                                  |
|  +------------------------------------------+    |
|  | 进度: [████████░░░░░░░░░░] 50%          |    |
|  | 正在转换: image_001.png -> image_001.webp |    |
|  +------------------------------------------+    |
|                                                  |
|  日志:                                           |
|  +------------------------------------------+    |
|  | ✓ image_001.png 转换成功                 |    |
|  | ✓ image_002.jpg 转换成功                 |    |
|  | ✗ image_003.gif 转换失败                 |    |
|  +------------------------------------------+    |
|                                                  |
|              [开始转换]  [清空日志]              |
|                                                  |
+--------------------------------------------------+
```

## 实现步骤

### 步骤 1: 项目初始化
- 创建项目目录结构
- 创建 `requirements.txt` 文件
- 安装依赖（Pillow, PyQt6/PySide6）

### 步骤 2: 核心转换模块 (converter.py)
- 实现 `ImageConverter` 类
- 方法：
  - `convert_file(input_path, output_path, quality=80)` - 单文件转换
  - `convert_folder(input_folder, options)` - 文件夹批量转换
  - `is_supported_image(file_path)` - 检查是否为支持的图片格式
  - `get_output_path(input_path)` - 计算输出路径

### 步骤 3: GUI 界面 (gui.py)
- 使用 PyQt6/PySide6 创建主窗口
- 实现以下组件：
  - 文件/文件夹选择按钮
  - 路径显示标签
  - 选项复选框（子文件夹、删除原文件）
  - 质量滑块
  - 进度条
  - 日志显示区域
  - 开始/清空按钮
- 实现拖放支持

### 步骤 4: 程序入口 (main.py)
- 初始化 QApplication
- 创建并显示主窗口
- 处理命令行参数（可选）

### 步骤 5: 测试与优化
- 测试各种图片格式的转换
- 测试文件夹批量转换
- 测试 GUI 交互
- 添加错误处理和日志
- 优化界面美观度

## 详细设计

### 转换逻辑

```python
# 伪代码
class ImageConverter:
    def convert_file(self, input_path, output_path, quality=80):
        image = Image.open(input_path)
        image.save(output_path, 'WEBP', quality=quality)
    
    def convert_folder(self, input_folder, options):
        output_folder = input_folder.parent / (input_folder.name + '-webp')
        for image_file in find_all_images(input_folder, recursive=options.recursive):
            relative_path = image_file.relative_to(input_folder)
            output_file = output_folder / relative_path.with_suffix('.webp')
            output_file.parent.mkdir(parents=True, exist_ok=True)
            self.convert_file(image_file, output_file, options.quality)
```

### 支持的图片格式
- `.png`
- `.jpg`, `.jpeg`
- `.bmp`
- `.gif`
- `.tiff`, `.tif`
- `.webp`（可选：跳过或重新编码）

## 使用方式

### 启动 GUI
```bash
python src/main.py
```

### 命令行方式（可选）
```bash
python src/main.py --input /path/to/image.png --quality 85
python src/main.py --input /path/to/folder --recursive
```

## 界面特性

1. **文件选择**
   - 点击按钮弹出文件选择对话框
   - 支持拖放文件/文件夹到窗口

2. **实时反馈**
   - 转换进度条
   - 当前转换文件名显示
   - 成功/失败日志

3. **配置选项**
   - WebP 质量调节（1-100）
   - 是否递归处理子文件夹
   - 转换后是否删除原文件

4. **结果展示**
   - 转换成功数量
   - 转换失败数量
   - 节省的空间大小

## 后续可扩展功能
- 批量调整图片尺寸
- 添加更多输出格式选项
- 预览转换前后的图片
- 多线程转换提升速度
- 保存用户配置
