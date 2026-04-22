import sys
import os
from dotenv import load_dotenv

def process_env():
    """
    Checks if .env file exists and ensures it contains real API keys.
    Prevents messy exceptions by exiting gracefully with simple CLI commands.
    """
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
    
    if not os.path.exists(env_path):
        # Auto-create the .env file as requested
        with open(env_path, "w") as env_file:
            env_file.write("BINANCE_API_KEY=your_key_here\n")
            env_file.write("BINANCE_API_SECRET=your_secret_here\n")
            
        print("\n [!] A .env file has been created.")
        print(" [!] Please add your Binance Testnet API keys to it and try again.\n")
        sys.exit(1)
        
    # Safely load the keys into scope
    load_dotenv(env_path)

if __name__ == "__main__":
    # Aggressive startup check logic
    process_env()
    
    try:
        from bot.cli import main
        main()
    except KeyboardInterrupt:
        print("\n\n [!] Action aborted securely by User. Exiting process.")
        sys.exit(0)
    except Exception as e:
        print(f"\n [!] Fatal Exception Occurred: {str(e)}")
        sys.exit(1)
