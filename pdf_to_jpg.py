"""
Convert PDF files to JPG images by page using PyMuPDF (fitz).

Each page is saved as a separate JPG file with the naming convention:
    <original_filename>_<page_number>.jpg
    
Example: document.pdf -> document_1.jpg, document_2.jpg, etc.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

try:
    import fitz  # PyMuPDF
except ImportError:
    print("Error: PyMuPDF (fitz) is not installed.")
    print("Install it with: pip install PyMuPDF")
    sys.exit(1)


def convert_pdf_to_jpg(
    pdf_path: str,
    output_dir: Optional[str] = None,
    dpi: int = 300,
) -> None:
    """
    Convert a PDF file to JPG images, one per page, using PyMuPDF.
    
    Args:
        pdf_path: Path to the PDF file to convert.
        output_dir: Directory to save JPG files. If None, uses the PDF's directory.
        dpi: Resolution in dots per inch (default: 300).
    
    Raises:
        FileNotFoundError: If the PDF file doesn't exist.
        ValueError: If the DPI is not a positive integer.
    """
    pdf_file = Path(pdf_path)
    
    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    if not pdf_file.suffix.lower() == ".pdf":
        raise ValueError(f"File is not a PDF: {pdf_path}")
    
    if dpi <= 0:
        raise ValueError(f"DPI must be a positive integer, got: {dpi}")
    
    # Determine output directory
    if output_dir is None:
        output_dir = pdf_file.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get the base filename without extension
    base_name = pdf_file.stem
    
    print(f"Converting {pdf_file.name} to JPG at {dpi} DPI...")
    
    # Open PDF with fitz
    pdf_document = fitz.open(str(pdf_file))
    page_count = len(pdf_document)
    
    if page_count == 0:
        raise ValueError(f"No pages found in PDF: {pdf_path}")
    
    # Zoom factor to achieve desired DPI (default is 72 DPI)
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    
    # Convert each page to JPG
    for page_num in range(page_count):
        page = pdf_document[page_num]
        pix = page.get_pixmap(matrix=mat)
        
        output_path = output_dir / f"{base_name}_{page_num + 1}.jpg"
        pix.save(str(output_path))
        print(f"  Saved: {output_path.name}")
    
    pdf_document.close()
    print(f"Conversion complete! {page_count} page(s) converted.")


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF files to JPG images by page.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pdf_to_jpg.py document.pdf
  python pdf_to_jpg.py document.pdf -o output_folder -d 150
  python pdf_to_jpg.py document.pdf --dpi 600
        """,
    )
    
    parser.add_argument(
        "pdf_file",
        help="Path to the PDF file to convert",
    )
    
    parser.add_argument(
        "-o",
        "--output",
        dest="output_dir",
        default=None,
        help="Output directory for JPG files (default: same directory as PDF)",
    )
    
    parser.add_argument(
        "-d",
        "--dpi",
        type=int,
        default=300,
        help="Resolution in DPI (default: 300)",
    )
    
    args = parser.parse_args()
    
    try:
        convert_pdf_to_jpg(
            pdf_path=args.pdf_file,
            output_dir=args.output_dir,
            dpi=args.dpi,
        )
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    # Example with pseudo input values for testing
    # Uncomment the following lines to use hardcoded values instead of command-line arguments
    
    #pdf_file = "your_pdf_file.pdf"
    #resolution = 300
    #convert_pdf_to_jpg(pdf_path=pdf_file, dpi=resolution)
    
    # Or use the command-line interface:
    main()
