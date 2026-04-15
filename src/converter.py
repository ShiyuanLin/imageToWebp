import os
from pathlib import Path
from PIL import Image
from typing import List, Tuple, Optional, Callable
import threading


class ConversionOptions:
    def __init__(self, quality: int = 80, recursive: bool = True, 
                 delete_original: bool = False):
        self.quality = quality
        self.recursive = recursive
        self.delete_original = delete_original


class ImageConverter:
    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif', '.webp'}
    
    def __init__(self):
        self._stop_event = threading.Event()
        self._current_thread: Optional[threading.Thread] = None
    
    def is_supported_image(self, file_path: Path) -> bool:
        """检查文件是否为支持的图片格式"""
        return file_path.suffix.lower() in self.SUPPORTED_FORMATS
    
    def get_all_images(self, folder: Path, recursive: bool = True) -> List[Path]:
        """获取文件夹中所有支持的图片文件"""
        images = []
        
        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"
        
        for file_path in folder.glob(pattern):
            if file_path.is_file() and self.is_supported_image(file_path):
                images.append(file_path)
        
        return sorted(images)
    
    def get_output_path(self, input_path: Path, output_folder: Optional[Path] = None) -> Path:
        """计算输出路径"""
        if output_folder:
            return output_folder / input_path.with_suffix('.webp').name
        else:
            return input_path.with_suffix('.webp')
    
    def convert_file(self, input_path: Path, output_path: Path, 
                     quality: int = 80) -> Tuple[bool, str]:
        """转换单个文件为 WebP 格式"""
        try:
            with Image.open(input_path) as img:
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGBA')
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                save_kwargs = {'quality': quality, 'method': 6}
                if img.mode == 'RGBA':
                    save_kwargs['lossless'] = False
                
                img.save(output_path, 'WEBP', **save_kwargs)
            
            return True, f"✓ {input_path.name} -> {output_path.name}"
        
        except Exception as e:
            return False, f"✗ {input_path.name}: {str(e)}"
    
    def convert_folder(self, input_folder: Path, options: ConversionOptions,
                       progress_callback: Optional[Callable[[int, int, str], None]] = None,
                       log_callback: Optional[Callable[[str], None]] = None) -> dict:
        """批量转换文件夹中的图片"""
        output_folder = input_folder.parent / f"{input_folder.name}-webp"
        
        images = self.get_all_images(input_folder, options.recursive)
        total = len(images)
        
        if total == 0:
            return {
                'success': 0,
                'failed': 0,
                'total': 0,
                'output_folder': output_folder
            }
        
        success_count = 0
        failed_count = 0
        
        for idx, image_path in enumerate(images, 1):
            if self._stop_event.is_set():
                break
            
            relative_path = image_path.relative_to(input_folder)
            output_path = output_folder / relative_path.with_suffix('.webp')
            
            success, message = self.convert_file(image_path, output_path, options.quality)
            
            if success:
                success_count += 1
                if options.delete_original:
                    try:
                        image_path.unlink()
                    except Exception:
                        pass
            else:
                failed_count += 1
            
            if progress_callback:
                progress_callback(idx, total, str(relative_path))
            
            if log_callback:
                log_callback(message)
        
        return {
            'success': success_count,
            'failed': failed_count,
            'total': total,
            'output_folder': output_folder
        }
    
    def convert_single(self, input_path: Path, options: ConversionOptions,
                       log_callback: Optional[Callable[[str], None]] = None) -> dict:
        """转换单个文件"""
        output_path = input_path.with_suffix('.webp')
        
        success, message = self.convert_file(input_path, output_path, options.quality)
        
        if success and options.delete_original:
            try:
                input_path.unlink()
            except Exception:
                pass
        
        if log_callback:
            log_callback(message)
        
        return {
            'success': 1 if success else 0,
            'failed': 0 if success else 1,
            'total': 1,
            'output_path': output_path if success else None
        }
    
    def start_conversion(self, input_path: Path, options: ConversionOptions,
                        progress_callback: Optional[Callable[[int, int, str], None]] = None,
                        log_callback: Optional[Callable[[str], None]] = None,
                        finished_callback: Optional[Callable[[dict], None]] = None):
        """在后台线程中开始转换"""
        self._stop_event.clear()
        
        def conversion_worker():
            if input_path.is_file():
                result = self.convert_single(input_path, options, log_callback)
            else:
                result = self.convert_folder(input_path, options, progress_callback, log_callback)
            
            if finished_callback:
                finished_callback(result)
        
        self._current_thread = threading.Thread(target=conversion_worker, daemon=True)
        self._current_thread.start()
    
    def stop_conversion(self):
        """停止当前转换"""
        self._stop_event.set()
    
    def is_converting(self) -> bool:
        """检查是否正在转换"""
        return self._current_thread is not None and self._current_thread.is_alive()
