#!/usr/bin/env python3
"""
Split PDF pages in half vertically and reorder according to zigzag pattern.
"""

# Import PyMuPDF, handling potential conflicts with other 'fitz' packages
# There may be a conflicting 'fitz' package installed that's not PyMuPDF
import sys

fitz = None
import_error = None

# Try importing fitz (PyMuPDF)
try:
    import fitz
    # Verify it's actually PyMuPDF by checking for a characteristic attribute
    if hasattr(fitz, 'open') and hasattr(fitz, 'Rect'):
        # Success - this is PyMuPDF
        pass
    else:
        # This is not PyMuPDF
        fitz = None
        import_error = "The 'fitz' module found is not PyMuPDF"
except (ImportError, ModuleNotFoundError, AttributeError) as e:
    import_error = str(e)
    fitz = None

# If fitz import failed or is wrong, try alternative imports
if fitz is None:
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import pymupdf.fitz as fitz
        except ImportError:
            error_msg = (
                "PyMuPDF could not be imported.\n"
                f"Error: {import_error}\n\n"
                "This is likely due to a conflicting 'fitz' package.\n"
                "To fix this, run:\n"
                "  pip uninstall fitz\n"
                "  pip install pymupdf\n"
                "\n"
                "Or if using conda:\n"
                "  conda remove fitz\n"
                "  pip install pymupdf"
            )
            raise ImportError(error_msg)

def main():
    # Open PDFs
    cover_doc = fitz.open("cover.pdf")
    main_doc = fitz.open("main.pdf")
    
    cover_pages = len(cover_doc)
    main_pages = len(main_doc)
    
    print(f"Cover PDF: {cover_pages} pages")
    print(f"Main PDF: {main_pages} pages")
    
    # Create output document
    output_doc = fitz.open()
    
    # Get dimensions from first page (assuming all pages same size)
    sample_page = cover_doc[0]
    page_width = sample_page.rect.width
    page_height = sample_page.rect.height
    half_width = page_width / 2
    
    # Forward pass: cover and main pages
    # Right half of cover page 1
    new_page = output_doc.new_page(width=half_width, height=page_height)
    new_page.show_pdf_page(
        fitz.Rect(0, 0, half_width, page_height),  # Destination rect (full new page)
        cover_doc,  # Source document
        0,  # Page number (cover page 1)
        clip=fitz.Rect(page_width/2, 0, page_width, page_height)  # Source clip (right half)
    )
    
    # Left half of cover page 2
    if cover_pages > 1:
        new_page = output_doc.new_page(width=half_width, height=page_height)
        new_page.show_pdf_page(
            fitz.Rect(0, 0, half_width, page_height),  # Destination rect
            cover_doc,  # Source document
            1,  # Page number (cover page 2)
            clip=fitz.Rect(0, 0, page_width/2, page_height)  # Source clip (left half)
        )
    
    # Main pages: alternating right/left starting with right of page 1
    # Continue until we reach left half of last page
    for i in range(main_pages):
        new_page = output_doc.new_page(width=half_width, height=page_height)
        if i % 2 == 0:  # Even indices (0, 2, 4, 6): right half
            clip_rect = fitz.Rect(page_width/2, 0, page_width, page_height)
        else:  # Odd indices (1, 3, 5, 7): left half
            clip_rect = fitz.Rect(0, 0, page_width/2, page_height)
        
        new_page.show_pdf_page(
            fitz.Rect(0, 0, half_width, page_height),  # Destination rect
            main_doc,  # Source document
            i,  # Page number
            clip=clip_rect  # Source clip
        )
    
    # Backward pass: zigzag back through main pages, then cover
    # Only use halves that weren't used in forward pass
    # Forward used: right of 1, left of 2, right of 3, left of 4, right of 5, left of 6, right of 7, left of 8
    # So backward uses: right of 8, left of 7, right of 6, left of 5, right of 4, left of 3, right of 2, left of 1
    for i in range(main_pages - 1, -1, -1):
        new_page = output_doc.new_page(width=half_width, height=page_height)
        # Alternate: last page (8) right, second to last (7) left, third to last (6) right, etc.
        if (main_pages - 1 - i) % 2 == 0:  # Right half (for last page, second to last, etc.)
            clip_rect = fitz.Rect(page_width/2, 0, page_width, page_height)
        else:  # Left half
            clip_rect = fitz.Rect(0, 0, page_width/2, page_height)
        
        new_page.show_pdf_page(
            fitz.Rect(0, 0, half_width, page_height),  # Destination rect
            main_doc,  # Source document
            i,  # Page number
            clip=clip_rect  # Source clip
        )
    
    # Right half of cover page 2 (forward used left, so backward uses right)
    if cover_pages > 1:
        new_page = output_doc.new_page(width=half_width, height=page_height)
        new_page.show_pdf_page(
            fitz.Rect(0, 0, half_width, page_height),  # Destination rect
            cover_doc,  # Source document
            1,  # Page number (cover page 2)
            clip=fitz.Rect(page_width/2, 0, page_width, page_height)  # Source clip (right half)
        )
    
    # Left half of cover page 1 (ending - forward used right, so backward uses left)
    new_page = output_doc.new_page(width=half_width, height=page_height)
    new_page.show_pdf_page(
        fitz.Rect(0, 0, half_width, page_height),  # Destination rect
        cover_doc,  # Source document
        0,  # Page number (cover page 1)
        clip=fitz.Rect(0, 0, page_width/2, page_height)  # Source clip (left half)
    )
    
    # Save output
    num_pages = len(output_doc)
    output_doc.save("output.pdf")
    output_doc.close()
    cover_doc.close()
    main_doc.close()
    
    print(f"Output PDF created with {num_pages} pages")

if __name__ == "__main__":
    main()

