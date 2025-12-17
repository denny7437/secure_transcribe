"""
Сервис для локального сохранения файлов (вместо S3)
"""
from pathlib import Path
from typing import Optional, Dict
from datetime import datetime
import shutil

from ..config.settings import TRANSCRIPTS_DIR, UPLOADS_DIR


class S3Service:
    """Сервис для локального сохранения файлов"""
    
    def __init__(self):
        # Создаем необходимые директории
        TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
        UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    
    def upload_file(self, file_path: Path, object_name: str) -> Optional[str]:
        """
        Сохранение файла локально вместо загрузки на S3
        
        Args:
            file_path: Путь к исходному файлу
            object_name: Относительный путь для сохранения (например, transcripts/task_id/file.ext)
        
        Returns:
            Локальный путь к сохраненному файлу или None в случае ошибки
        """
        try:
            # Определяем целевую директорию на основе object_name
            # object_name имеет формат: transcripts/task_id/filename.ext или originals/task_id/filename.ext
            parts = object_name.split('/')
            if len(parts) >= 2:
                category = parts[0]  # transcripts или originals
                task_id = parts[1]
                filename = '/'.join(parts[2:]) if len(parts) > 2 else parts[-1]
                
                # Создаем директорию для задачи
                if category == 'transcripts':
                    target_dir = TRANSCRIPTS_DIR / task_id
                elif category == 'originals':
                    target_dir = UPLOADS_DIR / task_id
                else:
                    target_dir = TRANSCRIPTS_DIR / task_id
                
                target_dir.mkdir(parents=True, exist_ok=True)
                target_path = target_dir / filename
            else:
                # Если формат неожиданный, сохраняем в transcripts
                target_path = TRANSCRIPTS_DIR / object_name
                target_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Копируем файл
            print(f"💾 Сохраняем {file_path.name} локально как {target_path}...")
            shutil.copy2(file_path, target_path)
            
            print(f"✅ Файл сохранен локально: {target_path}")
            
            # Возвращаем относительный путь от BASE_DIR для использования в ссылках
            from ..config.settings import BASE_DIR
            return str(target_path.relative_to(BASE_DIR))
            
        except Exception as e:
            print(f"❌ Ошибка сохранения файла: {e}")
            return None
    
    def upload_transcript_files(self, task_id: str, filename: str, subtitle_files: Dict[str, str]) -> Dict[str, str]:
        """
        Сохранение файлов транскрипции локально
        
        Args:
            task_id: ID задачи
            filename: Оригинальное имя файла
            subtitle_files: Словарь с путями к файлам субтитров
        
        Returns:
            Словарь с локальными путями к файлам
        """
        local_links = {}
        base_name = Path(filename).stem
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        for format_type, file_path in subtitle_files.items():
            if not file_path or not Path(file_path).exists():
                continue
            
            object_name = f"transcripts/{task_id}/{base_name}_{timestamp}.{format_type}"
            local_path = self.upload_file(Path(file_path), object_name)
            
            if local_path:
                local_links[format_type] = local_path
        
        return local_links
    
    def upload_original_file(self, task_id: str, filename: str, file_path: Path) -> Optional[str]:
        """
        Сохранение оригинального файла локально
        
        Args:
            task_id: ID задачи
            filename: Оригинальное имя файла
            file_path: Путь к файлу
        
        Returns:
            Локальный путь к файлу или None
        """
        base_name = Path(filename).stem
        file_extension = file_path.suffix
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        object_name = f"originals/{task_id}/{base_name}_{timestamp}{file_extension}"
        
        return self.upload_file(file_path, object_name)
    
    def upload_json_data(self, task_id: str, filename: str, data: dict) -> Optional[str]:
        """
        Сохранение JSON данных локально
        
        Args:
            task_id: ID задачи
            filename: Оригинальное имя файла
            data: Данные для сохранения
        
        Returns:
            Локальный путь к файлу или None
        """
        import json
        from ..config.settings import TEMP_DIR
        
        # Создаем временный JSON файл
        temp_json_file = TEMP_DIR / f"{task_id}_full.json"
        
        try:
            with open(temp_json_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # Сохраняем локально
            base_name = Path(filename).stem
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            object_name = f"transcripts/{task_id}/{base_name}_{timestamp}_full.json"
            
            local_path = self.upload_file(temp_json_file, object_name)
            
            return local_path
            
        except Exception as e:
            print(f"❌ Ошибка сохранения JSON: {e}")
            return None
        finally:
            # Удаляем временный файл только если он был скопирован
            if temp_json_file.exists():
                try:
                    temp_json_file.unlink()
                except:
                    pass 