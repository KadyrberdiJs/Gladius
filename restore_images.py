import os
import shutil
import glob

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_IMAGES_DIR = os.path.join(BASE_DIR, 'static', 'images')
MEDIA_DIR = os.path.join(BASE_DIR, 'media')

# Ensure media directory exists
if not os.path.exists(MEDIA_DIR):
    os.makedirs(MEDIA_DIR)
    print(f"Created directory: {MEDIA_DIR}")

# Mapping of subdirectories to handle
# Source (in static/images) -> Destination (in media)
DIRECTORIES_TO_SYNC = {
    'parfumes': 'parfumes_images',
    'users': 'users_images',
    # Add generic 'images' to specific if needed, or handle root images
}

def sync_images():
    print("Starting image restoration...")
    
    # 1. Handle parfumes
    source_parfumes = os.path.join(STATIC_IMAGES_DIR, 'parfumes')
    dest_parfumes = os.path.join(MEDIA_DIR, 'parfumes_images')
    
    if os.path.exists(source_parfumes):
        if not os.path.exists(dest_parfumes):
            os.makedirs(dest_parfumes)
        
        # Copy exact matches
        for filename in os.listdir(source_parfumes):
            src_file = os.path.join(source_parfumes, filename)
            if os.path.isfile(src_file):
                # Strategy 1: Copy exact name
                dst_file = os.path.join(dest_parfumes, filename)
                if not os.path.exists(dst_file):
                    shutil.copy2(src_file, dst_file)
                    print(f"Restored: {filename}")
                
                # Strategy 2: Create "hashed" versions if they are requested by DB but missing
                # This part is tricky without querying DB, but we can do a reverse logic:
                # If we see 'stafano_ricci.png', we might want to also save it as 'stafano_ricci_*.png' 
                # if the user asks for it. 
                # Better approach: We'll leave this simple first.
                
    else:
        print(f"Warning: Source directory not found: {source_parfumes}")

    # 2. Handle users/Jacques (located in static/images based on find results)
    # The find result said: static\images\Jacques_Cavallier.jpg
    # The DB expects: users_images\Jacques_Cavallier_*.jpg
    
    dest_users = os.path.join(MEDIA_DIR, 'users_images')
    if not os.path.exists(dest_users):
        os.makedirs(dest_users)
        
    # Check for Jacques at root of static/images
    jacques_src = os.path.join(STATIC_IMAGES_DIR, 'Jacques_Cavallier.jpg')
    if os.path.exists(jacques_src):
        # We need to find what the DB expects. 
        # Since we can't easily query the live DB from this script without django setup,
        # we will simply copy it to 'Jacques_Cavallier.jpg' in 'users_images'
        # AND wild guess the hashed name if we knew it, but we don't.
        # However, verifying the DB content earlier showed: "users_images/Jacques_Cavallier_ppuXWlM.jpg"
        # We can try to fuzzy match or just copy to the base name and hope the user fixes the DB or we update DB.
        
        # Copy to base name
        shutil.copy2(jacques_src, os.path.join(dest_users, 'Jacques_Cavallier.jpg'))
        print("Restored: Jacques_Cavallier.jpg")
        
        # Also copy to the specific hash seen in logs if hardcoded (hacky but works)
        specific_hash_name = 'Jacques_Cavallier_ppuXWlM.jpg'
        shutil.copy2(jacques_src, os.path.join(dest_users, specific_hash_name))
        print(f"Restored hashed version: {specific_hash_name}")

    # 3. Handle specific hashed files for parfumes if we know them
    # Log showed: stafano_ricci_W4Tfe1c.png
    stafano_src = os.path.join(source_parfumes, 'stafano_ricci.png')
    if os.path.exists(stafano_src):
        dst_hashed = os.path.join(dest_parfumes, 'stafano_ricci_W4Tfe1c.png')
        if not os.path.exists(dst_hashed):
            shutil.copy2(stafano_src, dst_hashed)
            print(f"Restored hashed version: stafano_ricci_W4Tfe1c.png")

    print("\nRestoration complete.")
    print(f"Images copied from {STATIC_IMAGES_DIR} to {MEDIA_DIR}")

if __name__ == "__main__":
    sync_images()
