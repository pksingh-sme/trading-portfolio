"""
Setup script for Smart Trading AI Assistant
"""

import os
import sys
import subprocess
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python 3.11+ is installed"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        logger.error("Python 3.11+ is required. Please upgrade your Python version.")
        return False
    return True

def install_requirements():
    """Install required packages"""
    try:
        logger.info("Installing required packages...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Error installing requirements: {e}")
        return False

def setup_env_file():
    """Create .env file from example if it doesn't exist"""
    if not os.path.exists(".env"):
        logger.info("Creating .env file from example...")
        try:
            with open(".env.example", "r") as example_file:
                content = example_file.read()
            
            with open(".env", "w") as env_file:
                env_file.write(content)
            
            logger.info(".env file created successfully!")
            logger.info("Please edit .env with your API keys.")
            return True
        except Exception as e:
            logger.error(f"Error creating .env file: {e}")
            return False
    else:
        logger.info(".env file already exists.")
        return True

def run_demo():
    """Run the demo script"""
    try:
        logger.info("Running demo...")
        subprocess.check_call([sys.executable, "demo.py"])
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Error running demo: {e}")
        return False

def main():
    """Main setup function"""
    print("🤖 Smart Trading AI Assistant - Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        logger.error("Failed to install requirements. Please check your internet connection and try again.")
        sys.exit(1)
    
    # Setup .env file
    if not setup_env_file():
        logger.error("Failed to setup .env file.")
        sys.exit(1)
    
    # Show next steps
    print("\n✅ Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file with your API keys")
    print("2. Customize config.yaml to your preferences")
    print("3. Run the application: python main.py")
    print("4. Start the dashboard: streamlit run dashboard/app.py")
    print("5. Run the demo: python demo.py")
    
    # Ask if user wants to run demo
    response = input("\nWould you like to run the demo now? (y/n): ")
    if response.lower() in ['y', 'yes']:
        run_demo()

if __name__ == "__main__":
    main()