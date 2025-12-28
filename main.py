"""Main entry point for Brij Language Translator."""

import uvicorn
from brij_translator.config import settings
from brij_translator import __version__


def main():
    """Run the Brij Language Translator application."""
    print(f"Starting Brij Language Translator v{__version__}")
    print(f"Environment: {settings.environment}")
    print(f"Database: {settings.get_database_url()}")
    print(f"Context files path: {settings.get_context_file_path()}")
    
    # For now, just print configuration - API will be implemented in later tasks
    print("\nConfiguration loaded successfully!")
    print("Ready for implementation of core translation components.")


if __name__ == "__main__":
    main()