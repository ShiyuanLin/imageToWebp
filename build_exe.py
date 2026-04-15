"""
打包脚本：将图片转 WebP 转换器打包成 exe
"""
import PyInstaller.__main__
import os

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')

# PyInstaller 参数
args = [
    os.path.join(src_dir, 'main.py'),  # 主程序入口
    '--name=图片转WebP转换器',  # 程序名称
    '--onefile',  # 打包成单个 exe 文件
    '--windowed',  # 使用窗口模式（不显示控制台）
    '--clean',  # 清理临时文件
    '--noconfirm',  # 不确认覆盖
    f'--paths={src_dir}',  # 添加源码路径
    '--hidden-import=PIL',
    '--hidden-import=PIL._imagingtk',
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=PyQt6',
    '--hidden-import=PyQt6.QtCore',
    '--hidden-import=PyQt6.QtGui',
    '--hidden-import=PyQt6.QtWidgets',
    f'--workpath={os.path.join(current_dir, "build")}',  # 构建目录
    f'--distpath={os.path.join(current_dir, "dist")}',  # 输出目录
    f'--specpath={current_dir}',  # spec 文件目录
]

# 运行 PyInstaller
PyInstaller.__main__.run(args)

print("\n打包完成！")
print(f"exe 文件位于: {os.path.join(current_dir, 'dist', '图片转WebP转换器.exe')}")
