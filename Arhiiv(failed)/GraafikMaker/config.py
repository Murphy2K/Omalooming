from openpyxl.styles import PatternFill, Font

# Töötajate grupid
TOOTAJAD = {
    "Päev": ["Tööline 1", "Tööline 2"],
    "Öö": ["Tööline 3", "Tööline 4", "Tööline 5"]
}

# Värvid
FILL_PAEV = PatternFill(start_color="92CDDC", end_color="92CDDC", fill_type="solid")  # Päev
FILL_OO = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")    # Öö
FILL_PUHAPAEV_PAEV = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")  # Nädalavahetus
FONT_VALGE = Font(color="FFFFFF")  # Valge tekst
