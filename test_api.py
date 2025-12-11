import requests
import sys
import os
import json

def test_pipeline(image_path):
    url = "http://localhost:5000/process"
    
    if not os.path.exists(image_path):
        print(f"Error: File not found at {image_path}")
        return

    print(f"Sending {image_path} to {url}...")
    
    try:
        with open(image_path, "rb") as f:
            files = {"image": f}
            # We don't need to manually set content-type for multipart w/ requests
            response = requests.post(url, files=files)
            
        if response.status_code == 200:
            print("\nSuccess!")
            data = response.json()
            print(json.dumps(data, indent=2))
            
            viz_url = data.get("visualization_url")
            if viz_url:
                print(f"\nVisualization saved to: {viz_url}")
        else:
            print(f"\nFailed with status {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print(f"\nError: Could not connect to {url}")
        print("HINT: Are the services running?")
        print("      Run 'python run_services.py' in a SEPARATE terminal window.")
        print("      Keep that window OPEN while you run this test script in a NEW terminal.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_api.py <path_to_image>")
        print("Example: python test_api.py my_shelf.jpg")
    else:
        test_pipeline(sys.argv[1])
