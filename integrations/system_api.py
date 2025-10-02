import psutil
import platform
import os
import subprocess

class SystemAPI:
    def __init__(self):
        self.system_info = self.get_system_info()
        
    def get_system_info(self):
        return {
            'platform': platform.system(),
            'version': platform.version(),
            'architecture': platform.architecture(),
            'processor': platform.processor()
        }
        
    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=1)
        
    def get_memory_usage(self):
        memory = psutil.virtual_memory()
        return {
            'total': memory.total,
            'available': memory.available,
            'used': memory.used,
            'percent': memory.percent
        }
        
    def get_disk_usage(self, path='/'):
        disk = psutil.disk_usage(path)
        return {
            'total': disk.total,
            'used': disk.used,
            'free': disk.free,
            'percent': disk.percent
        }
        
    def execute_command(self, command):
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            return result.stdout
        except Exception as e:
            return f"Ошибка: {str(e)}"
            
    def restart_system(self):
        return os.system('shutdown -r now')
        
    def shutdown_system(self):
        return os.system('shutdown -h now')
