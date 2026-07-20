#!/usr/bin/env python3
"""
Script to generate PNG screenshots from HTML mockups.
Requires: playwright, pillow (PIL)
Install: pip install playwright pillow
Then: playwright install
"""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import time

def setup_directories():
    """Setup input and output directories"""
    current_dir = Path(__file__).parent
    mockups_dir = current_dir
    png_dir = current_dir.parent / "mockups-png"
    
    # Ensure PNG directory exists
    png_dir.mkdir(exist_ok=True)
    
    return mockups_dir, png_dir

def find_html_files(mockups_dir):
    """Find all HTML mockup files"""
    html_files = []
    
    # Look for HTML files
    for file in mockups_dir.glob("*.html"):
        if not file.name.endswith("-pt-BR.html"):
            html_files.append(file)
    
    print(f"Found {len(html_files)} HTML files to process")
    return html_files

def generate_screenshots(html_files, mockups_dir, png_dir):
    """Generate PNG screenshots using Playwright"""
    print("Starting screenshot generation...")
    
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            device_scale_factor=2  # Higher quality
        )
        page = context.new_page()
        
        generated_count = 0
        
        for html_file in html_files:
            try:
                # Create screenshot filename
                base_name = html_file.stem
                png_filename = f"{base_name}.png"
                png_path = png_dir / png_filename
                
                print(f"Processing: {html_file.name} -> {png_filename}")
                
                # Load the HTML file
                page.goto(f"file://{html_file.resolve()}")
                
                # Wait for page to load
                page.wait_for_load_state("networkidle")
                time.sleep(2)  # Extra time for any animations
                
                # Take screenshot
                page.screenshot(path=str(png_path), full_page=True)
                
                print(f"  ✓ Saved to: {png_path}")
                generated_count += 1
                
                # Also create a Portuguese version if the file exists
                pt_file = mockups_dir / f"{base_name}-pt-BR.html"
                if pt_file.exists():
                    png_pt_filename = f"{base_name}-pt-BR.png"
                    png_pt_path = png_dir / png_pt_filename
                    
                    print(f"Processing Portuguese version: {pt_file.name} -> {png_pt_filename}")
                    
                    page.goto(f"file://{pt_file.resolve()}")
                    page.wait_for_load_state("networkidle")
                    time.sleep(2)
                    
                    page.screenshot(path=str(png_pt_path), full_page=True)
                    print(f"  ✓ Saved Portuguese version to: {png_pt_path}")
                    generated_count += 1
                
            except Exception as e:
                print(f"  ✗ Error processing {html_file.name}: {e}")
        
        browser.close()
    
    return generated_count

def main():
    """Main function"""
    print("=== HTML to PNG Screenshot Generator ===")
    
    # Setup directories
    mockups_dir, png_dir = setup_directories()
    print(f"Mockups directory: {mockups_dir}")
    print(f"PNG output directory: {png_dir}")
    
    # Find HTML files
    html_files = find_html_files(mockups_dir)
    
    if not html_files:
        print("No HTML files found to process!")
        return 1
    
    # Generate screenshots
    try:
        from playwright.sync_api import sync_playwright
        generated = generate_screenshots(html_files, mockups_dir, png_dir)
        print(f"\n✓ Successfully generated {generated} PNG screenshots")
        print(f"Output directory: {png_dir}")
        return 0
        
    except ImportError as e:
        print(f"\n✗ Missing required packages: {e}")
        print("\nTo install required packages:")
        print("  pip install playwright pillow")
        print("  playwright install")
        return 1
        
    except Exception as e:
        print(f"\n✗ Error during screenshot generation: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())