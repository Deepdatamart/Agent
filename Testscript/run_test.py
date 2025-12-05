import os
import subprocess
import sys

def run_test():
    """
    Runs the main.py script from the project root and verifies that the article is created.
    """
    # Get the directory where this script is located
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Get the project root (parent directory)
    project_root = os.path.dirname(current_dir)
    
    main_script = os.path.join(project_root, "main.py")
    output_file = os.path.join(project_root, "articles", "article.txt")

    print(f"🚀 Starting Test...")
    print(f"📂 Project Root: {project_root}")
    print(f"📜 Main Script: {main_script}")

    # Ensure main.py exists
    if not os.path.exists(main_script):
        print(f"❌ Error: main.py not found at {main_script}")
        sys.exit(1)

    # Run main.py as a subprocess
    try:
        print("⏳ Executing main.py...")
        # We run it with cwd=project_root so it finds topic.txt and .env correctly
        result = subprocess.run(
            [sys.executable, main_script], 
            cwd=project_root, 
            capture_output=True, 
            text=True, 
            check=False
        )

        # Print the output from the script
        print("\n--- STDOUT ---")
        print(result.stdout)
        print("--------------\n")

        if result.stderr:
            print("--- STDERR ---")
            print(result.stderr)
            print("--------------\n")

        # Check return code
        if result.returncode != 0:
            print(f"❌ Execution failed with return code {result.returncode}")
            sys.exit(1)

        # Verify the output file exists
        if os.path.exists(output_file):
            print(f"✅ Test Passed! Output file created at: {output_file}")
            # Optionally print the first few lines
            with open(output_file, 'r') as f:
                content = f.read(100)
                print(f"📄 Content Preview: {content}...")
        else:
            print(f"❌ Test Failed! Output file not found at: {output_file}")
            sys.exit(1)

    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_test()
