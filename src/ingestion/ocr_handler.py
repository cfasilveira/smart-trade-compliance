import pytesseract
from pdf2image import convert_from_path
from pathlib import Path
from loguru import logger
import os

class OCRHandler:
    def __init__(self):
        # Ensure tesseract is available
        pass

    def extract_from_scanned_pdf(self, file_path: Path) -> str:
        """
        Converte o PDF em imagens e aplica OCR usando Tesseract.
        """
        logger.info(f"Running OCR on scanned document: {file_path}")
        
        try:
            # Convert PDF to list of images
            images = convert_from_path(file_path)
            full_text = []
            
            for i, image in enumerate(images):
                logger.debug(f"Running OCR on page {i+1}/{len(images)}")
                text = pytesseract.image_to_string(image, lang="por+eng")
                full_text.append(text)
                
            return "\n\n".join(full_text)
        except Exception as e:
            logger.error(f"OCR failed for {file_path}: {str(e)}")
            raise
