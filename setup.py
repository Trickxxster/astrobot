"""
Установка зависимостей для проекта
"""
import subprocess
import sys

def install_requirements():
    """Устанавливает все зависимости из requirements.txt"""
    requirements = [
        'python-telegram-bot==22.6',
        'aiohttp==3.9.1',
        'beautifulsoup4==4.12.2',
        'requests==2.31.0',
        'python-dotenv==1.0.0',
        'translators==6.9.8'
    ]
    
    print("📦 Установка зависимостей...")
    print("="*50)
    
    for package in requirements:
        print(f"Устанавливаю: {package}")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package.split('==')[0]} установлен")
        except subprocess.CalledProcessError as e:
            print(f"❌ Ошибка установки {package}: {e}")
    
    print("="*50)
    print("✅ Все зависимости установлены!")

if __name__ == "__main__":
    install_requirements()