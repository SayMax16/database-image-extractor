import pyodbc
import base64
import os
from PIL import Image
from io import BytesIO
import re
from config import DATABASE_CONFIG, TABLES

def connect_to_database():
    server = DATABASE_CONFIG['server']
    port = DATABASE_CONFIG['port']
    database = DATABASE_CONFIG['database']
    username = DATABASE_CONFIG['username']
    password = DATABASE_CONFIG['password']
    
    connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server},{port};DATABASE={database};UID={username};PWD={password}'
    
    try:
        conn = pyodbc.connect(connection_string)
        print("Connected to SQL Server successfully!")
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

def sanitize_filename(name):
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = name.strip()
    if len(name) > 200:
        name = name[:200]
    return name

def extract_images_with_names():
    conn = connect_to_database()
    if not conn:
        return
    
    try:
        cursor = conn.cursor()
        
        query = f"""
        SELECT 
            p.{TABLES['person_name_field']} as PersonName,
            i.{TABLES['image_data_field']} as Image64
        FROM {TABLES['person_name_table']} p
        INNER JOIN {TABLES['image_table']} i ON p.{TABLES['person_name_id_field']} = i.{TABLES['image_person_id_field']}
        WHERE i.{TABLES['image_data_field']} IS NOT NULL AND i.{TABLES['image_data_field']} != ''
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if not rows:
            print("No images found in the database.")
            return
        
        os.makedirs('extracted_images', exist_ok=True)
        
        successful_extractions = 0
        total_rows = len(rows)
        
        for idx, row in enumerate(rows, 1):
            person_name = row[0] if row[0] else f"Unknown_Person_{idx}"
            image_data = row[1]
            
            print(f"Processing {idx}/{total_rows}: {person_name}")
            
            try:
                if image_data.startswith('data:image'):
                    base64_data = image_data.split(',')[1]
                else:
                    base64_data = image_data
                
                image_bytes = base64.b64decode(base64_data)
                image = Image.open(BytesIO(image_bytes))
                
                safe_name = sanitize_filename(person_name)
                
                file_extension = 'png'
                if image.format:
                    file_extension = image.format.lower()
                
                filename = f"{safe_name}_{idx}.{file_extension}"
                filepath = os.path.join('extracted_images', filename)
                
                counter = 1
                original_filepath = filepath
                while os.path.exists(filepath):
                    name_part = f"{safe_name}_{idx}_{counter}"
                    filepath = os.path.join('extracted_images', f"{name_part}.{file_extension}")
                    counter += 1
                
                image.save(filepath)
                print(f"  ✓ Saved: {filepath}")
                successful_extractions += 1
                
            except Exception as e:
                print(f"  ✗ Error processing {person_name}: {e}")
                continue
        
        print(f"\nExtraction completed!")
        print(f"Successfully extracted: {successful_extractions}/{total_rows} images")
        print(f"Images saved to: ./extracted_images/")
        
    except Exception as e:
        print(f"Error executing query: {e}")
    
    finally:
        conn.close()

if __name__ == "__main__":
    extract_images_with_names()