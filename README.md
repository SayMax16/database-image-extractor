# Database Image Extractor

This Python script extracts images from a SQL Server database and converts base64-encoded image data into actual image files with proper labeling.

## Features

- Connects to SQL Server database
- Extracts base64 image data and person names
- Converts base64 strings to image files (JPEG, PNG, etc.)
- Sanitizes filenames for safe storage
- Handles duplicate names with unique identifiers
- Progress tracking during extraction
- Error handling for corrupted image data

## Prerequisites

- Python 3.6+
- Required packages:
  ```bash
  pip install pyodbc pillow
  ```
- SQL Server ODBC Driver 17

## Setup

1. Clone this repository
2. Copy `config.example.py` to `config.py`
3. Edit `config.py` with your database credentials:
   ```python
   DATABASE_CONFIG = {
       'server': 'your_server_address',
       'port': '1433',
       'database': 'your_database_name',
       'username': 'your_username',
       'password': 'your_password'
   }
   ```

## Usage

Run the extraction script:

```bash
python extract_images.py
```

## Output

- Images are saved in the `extracted_images/` directory
- Filename format: `PersonName_UniqueID.extension`
- Progress is displayed in real-time
- Summary statistics are shown upon completion

## Configuration

The script uses configuration files to separate sensitive data:

- `config.py` - Contains actual database credentials (not tracked by git)
- `config.example.py` - Template configuration file
- Table and field names can be customized in the `TABLES` dictionary

## Security

- Database credentials are stored in `config.py` which is excluded from version control
- Never commit sensitive credentials to the repository
- Use environment variables for production deployments

## Error Handling

The script handles:
- Database connection failures
- Invalid or corrupted image data
- Filename conflicts
- Missing person names

## License

This project is for educational and internal use purposes.