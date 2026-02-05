import shutil
import os
import uuid
import zipfile
from fastapi import UploadFile, HTTPException
import aiofiles

UPLOAD_DIR = "uploads"

def validate_docx(file_path: str):
    """
    Validates that a file is a valid DOCX by checking for word/document.xml in the zip.
    """
    try:
        if not zipfile.is_zipfile(file_path):
            return False
        
        with zipfile.ZipFile(file_path, 'r') as zf:
            if "word/document.xml" not in zf.namelist():
                return False
        return True
    except Exception:
        return False

async def save_uploaded_file(upload_file: UploadFile) -> str:
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # 1. Validate File Size (10MB) - Stream Check
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    # Check Magic Bytes first (First 2048 bytes)
    header = await upload_file.read(2048)
    await upload_file.seek(0) # Reset
    
    if len(header) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")

    if header.startswith(b'%PDF'):
        ext = ".pdf"
    elif header.startswith(b'PK\x03\x04'):
        ext = ".docx"
    else:
        raise HTTPException(status_code=400, detail="Invalid file signature. Only PDF and DOCX files are allowed.")

    unique_filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # 3. Async Save with Streaming
    file_size = 0
    try:
        async with aiofiles.open(file_path, 'wb') as out_file:
            while True:
                chunk = await upload_file.read(1024 * 1024) # 1MB chunks
                if not chunk:
                    break
                file_size += len(chunk)
                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(status_code=400, detail="File too large. Max size is 10MB.")
                
                await out_file.write(chunk)
        
        # Post-save validation for DOCX
        if ext == ".docx":
            if not validate_docx(file_path):
                 raise HTTPException(status_code=400, detail="Invalid DOCX file. File appears to be corrupted or not a valid Word document.")
                 
    except HTTPException as he:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise he
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Could not save file: {str(e)}")
        
    return file_path

async def save_to_temp(upload_file: UploadFile) -> str:
    """
    Saves the uploaded file to a temporary file used for processing, 
    then returns the temp path. Caller is responsible for deletion.
    """
    import tempfile
    
    # 1. Validate File Size (10MB) - Stream Check
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    # Get extension from filename or guess
    filename = upload_file.filename
    ext = os.path.splitext(filename)[1].lower() if filename else ""
    
    # Check Magic Bytes first (First 2048 bytes)
    header = await upload_file.read(2048)
    await upload_file.seek(0)
    
    if len(header) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")

    if header.startswith(b'%PDF'):
        ext = ".pdf"
    elif header.startswith(b'PK\x03\x04'):
        ext = ".docx"
    else:
        # Strict check
        raise HTTPException(status_code=400, detail="Invalid file signature. Only PDF and DOCX files are allowed.")

    # Create temp file
    # delete=False because we need to close it and let other processes (processing) read it by path
    fd, temp_path = tempfile.mkstemp(suffix=ext)
    os.close(fd) # Close low-level handle, we will write via aiofiles
    
    # 3. Async Save with Streaming
    file_size = 0
    try:
        async with aiofiles.open(temp_path, 'wb') as out_file:
            while True:
                chunk = await upload_file.read(1024 * 1024) 
                if not chunk:
                    break
                file_size += len(chunk)
                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(status_code=400, detail="File too large. Max size is 10MB.")
                
                await out_file.write(chunk)
                
        # Post-save validation for DOCX
        if ext == ".docx":
            if not validate_docx(temp_path):
                 raise HTTPException(status_code=400, detail="Invalid DOCX file. File appears to be corrupted or not a valid Word document.")
                
    except HTTPException as he:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise he
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Could not save temp file: {str(e)}")
        
    return temp_path
