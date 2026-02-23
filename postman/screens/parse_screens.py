#!/usr/bin/env python3
"""
Parser to extract screen data from screens_code.txt and generate Postman collection
"""
import re
import json
from html import unescape

# Navigation flow mapping: {screen_id: {button_text: target_screen_id}}
NAVIGATION_FLOW = {
    # FLUJO GESTACIONAL
    'VALLESIF_TODO_1': {
        'Sífilis gestacional': 'VALLESIF_GES_1',
        'Sifilis gestacional': 'VALLESIF_GES_1',
        'Sífilis congénita': 'VALLESIF_CONG_1',
        'Sifilis congenita': 'VALLESIF_CONG_1',
    },
    'VALLESIF_GES_1': {
        'Definición de caso': 'VALLESIF_GES_2',
        'Definición': 'VALLESIF_GES_2',
        'Pruebas': 'VALLESIF_GES_8',
    },
    'VALLESIF_GES_2': {
        'Probable': 'VALLESIF_GES_3',
        'Confirmado': 'VALLESIF_GES_4',
        'Re-infeccion': 'VALLESIF_GES_5',
        'Re-infección': 'VALLESIF_GES_5',
    },
    'VALLESIF_GES_3': {
        'Si': 'VALLESIF_GES_8',
        'Sí': 'VALLESIF_GES_8',
        'No': 'VALLESIF_GES_2',
    },
    'VALLESIF_GES_4': {
        'Si': 'VALLESIF_GES_6',
        'Sí': 'VALLESIF_GES_6',
        'No': 'VALLESIF_GES_2',
    },
    'VALLESIF_GES_5': {
        'Si': 'VALLESIF_GES_7',
        'Sí': 'VALLESIF_GES_7',
        'No': 'VALLESIF_GES_2',
    },
    'VALLESIF_GES_6': {
        'Ver manejo': 'VALLESIF_GES_8',
    },
    'VALLESIF_GES_7': {
        'Ver manejo': 'VALLESIF_GES_8',
    },
    'VALLESIF_GES_8': {
        'Prueba rápida': 'VALLESIF_GES_9',
        'Prueba treponemica': 'VALLESIF_GES_19',
        'Prueba treponémica': 'VALLESIF_GES_19',
        'Prueba no treponemica': 'VALLESIF_GES_27',
        'Prueba no treponémica': 'VALLESIF_GES_27',
    },
    'VALLESIF_GES_9': {
        'Positiva': 'VALLESIF_GES_11',
        'Negativa': 'VALLESIF_GES_10',
    },
    'VALLESIF_GES_11': {
        'Si': 'VALLESIF_GES_12',
        'Sí': 'VALLESIF_GES_12',
        'No': 'VALLESIF_GES_13',
    },
    'VALLESIF_GES_13': {
        'Se sugiere Continuar tratamiento según estadío (ver)': 'VALLESIF_GES_15',
        'Tomar 2ª prueba treponémica (ver)': 'VALLESIF_GES_14',
        'Tomar 2ª prueba treponemica (ver)': 'VALLESIF_GES_14',
    },
    'VALLESIF_GES_14': {
        'Se recomienda Continuar tratamiento con penicilina benzatínica 2.400.000 UI IM según estadío (ver)': 'VALLESIF_GES_15',
    },
    'VALLESIF_GES_15': {
        'Temprana': 'VALLESIF_GES_16',
        'Tardia': 'VALLESIF_GES_17',
        'Tardía': 'VALLESIF_GES_17',
        'Desconocida': 'VALLESIF_GES_18',
    },
    'VALLESIF_GES_19': {
        'Positiva': 'VALLESIF_GES_21',
        'Negativa': 'VALLESIF_GES_20',
    },
    'VALLESIF_GES_21': {
        'Confirmar caso e iniciar  tratamiento según estadío (ver)': 'VALLESIF_GES_22',
        'Repetir Prueba Treponémica por un método distinto': 'VALLESIF_GES_26',
    },
    'VALLESIF_GES_22': {
        'Temprana': 'VALLESIF_GES_23',
        'Tardia': 'VALLESIF_GES_24',
        'Tardía': 'VALLESIF_GES_24',
        'Desconocida': 'VALLESIF_GES_25',
    },
    'VALLESIF_GES_26': {
        'Confirmar caso e iniciar  tratamiento según estadío (ver)': 'VALLESIF_GES_22',
        'DESCARTAR': 'VALLESIF_GES_20',
    },
    'VALLESIF_GES_27': {
        'Positiva': 'VALLESIF_GES_29',
        'Negativa': 'VALLESIF_GES_28',
    },
    'VALLESIF_GES_29': {
        'Confirmar caso e iniciar  tratamiento según estadío (ver)': 'VALLESIF_GES_30',
        'DESCARTAR': 'VALLESIF_GES_34',
    },
    'VALLESIF_GES_30': {
        'Temprana': 'VALLESIF_GES_31',
        'Tardia': 'VALLESIF_GES_32',
        'Tardía': 'VALLESIF_GES_32',
        'Desconocida': 'VALLESIF_GES_33',
    },
    # FLUJO CONGENITA
    'VALLESIF_CONG_1': {
        'Definición': 'VALLESIF_CONG_2',
        'Diagnostico': 'VALLESIF_CONG_3',
        'Diagnóstico': 'VALLESIF_CONG_3',
        'Riesgo transmisión': 'VALLESIF_CONG_9',
    },
    'VALLESIF_CONG_3': {
        'Signos clínicos compatibles con sífilis congénita': 'VALLESIF_CONG_4',
        'Si': 'VALLESIF_CONG_10',
        'Sí': 'VALLESIF_CONG_10',
        'No': 'VALLESIF_CONG_17',
    },
    'VALLESIF_CONG_4': {
        'Sífilis congénita temprana': 'VALLESIF_CONG_5',
        'Sífilis congénita tardía': 'VALLESIF_CONG_6',
        'Estigmas de la sífilis congénita': 'VALLESIF_CONG_7',
        'Otros hallazgos clínicos y paraclínicos': 'VALLESIF_CONG_8',
    },
    'VALLESIF_CONG_10': {
        'Pruebas de extensión': 'VALLESIF_CONG_11',
        'Tratamiento': 'VALLESIF_CONG_12',
        'Seguimiento': 'VALLESIF_CONG_13',
    },
    'VALLESIF_CONG_13': {
        'Recién nacido seropositivo al nacer': 'VALLESIF_CONG_14',
        'Recién nacido con serología positiva a los seis meses': 'VALLESIF_CONG_15',
        'Recién nacido seronegativo al nacer': 'VALLESIF_CONG_16',
    },
    'VALLESIF_CONG_17': {
        'Escenario 2: sífilis congénita probable': 'VALLESIF_CONG_18',
        'Escenario 3: menor probabilidad de sífilis congénita': 'VALLESIF_CONG_19',
        'Escenario 4: sífilis congénita improbable': 'VALLESIF_CONG_20',
    },
    'VALLESIF_CONG_18': {
        'Ver manejo': 'VALLESIF_CONG_24',
    },
    'VALLESIF_CONG_19': {
        'Ver manejo': 'VALLESIF_CONG_25',
    },
    'VALLESIF_CONG_20': {
        'Ver manejo': 'VALLESIF_CONG_26',
    },
    'VALLESIF_CONG_24': {
        'Resultado del VDRL o RPR del neonato reactivo o riesgo parental alto': 'VALLESIF_CONG_34',
        'Resultado del VDRL o RPR del neonato no reactivo o riesgo parental bajo': 'VALLESIF_CONG_44',
    },
    'VALLESIF_CONG_25': {
        'Seguimiento': 'VALLESIF_CONG_64',
    },
    'VALLESIF_CONG_26': {
        'Seguimiento': 'VALLESIF_CONG_74',
    },
    'VALLESIF_CONG_30': {
        'Recién nacido seropositivo al nacer': 'VALLESIF_CONG_31',
        'Recién nacido con serología positiva a los seis meses': 'VALLESIF_CONG_32',
        'Recién nacido seronegativo al nacer': 'VALLESIF_CONG_33',
    },
    'VALLESIF_CONG_31': {
        'Éxito terapéutica': 'VALLESIF_CONG_41',
        'Éxito terapéutico': 'VALLESIF_CONG_41',
        'Falla terapéutica': 'VALLESIF_CONG_48',
    },
    'VALLESIF_CONG_32': {
        'Éxito terapéutica': 'VALLESIF_CONG_42',
        'Éxito terapéutico': 'VALLESIF_CONG_42',
        'Falla terapéutica': 'VALLESIF_CONG_49',
    },
    'VALLESIF_CONG_33': {
        'Éxito terapéutica': 'VALLESIF_CONG_43',
        'Éxito terapéutico': 'VALLESIF_CONG_43',
        'Falla terapéutica': 'VALLESIF_CONG_50',
    },
    'VALLESIF_CONG_34': {
        'Evaluación con anormalidades': 'VALLESIF_CONG_35',
        'Evaluación sin anormalidades': 'VALLESIF_CONG_36',
    },
    'VALLESIF_CONG_35': {
        'Seguimiento': 'VALLESIF_CONG_30',
    },
    'VALLESIF_CONG_36': {
        'Seguimiento': 'VALLESIF_CONG_37',
    },
    'VALLESIF_CONG_37': {
        'Recién nacido seropositivo al nacer': 'VALLESIF_CONG_38',
        'Recién nacido con serología positiva a los seis meses': 'VALLESIF_CONG_39',
        'Recién nacido seronegativo al nacer': 'VALLESIF_CONG_40',
    },
    'VALLESIF_CONG_38': {
        'Éxito terapéutica': 'VALLESIF_CONG_45',
        'Éxito terapéutico': 'VALLESIF_CONG_45',
        'Falla terapéutica': 'VALLESIF_CONG_55',
    },
    'VALLESIF_CONG_39': {
        'Éxito terapéutica': 'VALLESIF_CONG_46',
        'Éxito terapéutico': 'VALLESIF_CONG_46',
        'Falla terapéutica': 'VALLESIF_CONG_56',
    },
    'VALLESIF_CONG_40': {
        'Éxito terapéutica': 'VALLESIF_CONG_47',
        'Éxito terapéutico': 'VALLESIF_CONG_47',
        'Falla terapéutica': 'VALLESIF_CONG_57',
    },
    'VALLESIF_CONG_44': {
        'Seguimiento': 'VALLESIF_CONG_51',
    },
    'VALLESIF_CONG_51': {
        'Recién nacido cero positivo al nacer': 'VALLESIF_CONG_52',
        'Recién nacido con serología positiva a los seis meses': 'VALLESIF_CONG_53',
        'Recién nacido cero negativo al nacer': 'VALLESIF_CONG_54',
    },
    'VALLESIF_CONG_52': {
        'Éxito terapéutica': 'VALLESIF_CONG_58',
        'Éxito terapéutico': 'VALLESIF_CONG_58',
        'Falla terapéutica': 'VALLESIF_CONG_61',
    },
    'VALLESIF_CONG_53': {
        'Éxito terapéutica': 'VALLESIF_CONG_59',
        'Éxito terapéutico': 'VALLESIF_CONG_59',
        'Falla terapéutica': 'VALLESIF_CONG_62',
    },
    'VALLESIF_CONG_54': {
        'Éxito terapéutica': 'VALLESIF_CONG_60',
        'Éxito terapéutico': 'VALLESIF_CONG_60',
        'Falla terapéutica': 'VALLESIF_CONG_63',
    },
    'VALLESIF_CONG_64': {
        'Recién nacido seropositivo al nacer': 'VALLESIF_CONG_65',
        'Recién nacido con serología positiva a los seis meses': 'VALLESIF_CONG_66',
        'Recién nacido seronegativo al nacer': 'VALLESIF_CONG_67',
    },
    'VALLESIF_CONG_65': {
        'Éxito terapéutica': 'VALLESIF_CONG_68',
        'Éxito terapéutico': 'VALLESIF_CONG_68',
        'Falla terapéutica': 'VALLESIF_CONG_71',
    },
    'VALLESIF_CONG_66': {
        'Éxito terapéutica': 'VALLESIF_CONG_69',
        'Éxito terapéutico': 'VALLESIF_CONG_69',
        'Falla terapéutica': 'VALLESIF_CONG_72',
    },
    'VALLESIF_CONG_67': {
        'Éxito terapéutica': 'VALLESIF_CONG_70',
        'Éxito terapéutico': 'VALLESIF_CONG_70',
        'Falla terapéutica': 'VALLESIF_CONG_73',
    },
    'VALLESIF_CONG_74': {
        'Recién nacido seropositivo al nacer': 'VALLESIF_CONG_75',
        'Recién nacido con serología positiva a los seis meses': 'VALLESIF_CONG_76',
        'Recién nacido seronegativo al nacer': 'VALLESIF_CONG_77',
    },
    'VALLESIF_CONG_75': {
        'Éxito terapéutica': 'VALLESIF_CONG_78',
        'Éxito terapéutico': 'VALLESIF_CONG_78',
        'Falla terapéutica': 'VALLESIF_CONG_81',
    },
    'VALLESIF_CONG_76': {
        'Éxito terapéutica': 'VALLESIF_CONG_79',
        'Éxito terapéutico': 'VALLESIF_CONG_79',
        'Falla terapéutica': 'VALLESIF_CONG_82',
    },
    'VALLESIF_CONG_77': {
        'Éxito terapéutica': 'VALLESIF_CONG_80',
        'Éxito terapéutico': 'VALLESIF_CONG_80',
        'Falla terapéutica': 'VALLESIF_CONG_83',
    },
}

def get_navigate_to(screen_id, button_text):
    """Get the target screen ID for a button click"""
    if screen_id not in NAVIGATION_FLOW:
        return None
    
    screen_nav = NAVIGATION_FLOW[screen_id]
    
    # Try exact match first
    if button_text in screen_nav:
        return screen_nav[button_text]
    
    # Try case-insensitive match
    button_lower = button_text.lower().strip()
    for key, value in screen_nav.items():
        if key.lower().strip() == button_lower:
            return value
    
    # Try partial match (for long texts)
    for key, value in screen_nav.items():
        if button_lower in key.lower() or key.lower() in button_lower:
            return value
    
    return None

# Color mapping from HTML hex/rgba to frontend constants
COLOR_MAP = {
    '#F2F2F2': 'gray_0',
    '#D3E9A8': 'green_5',
    '#F2FDDE': 'green_6',
    'rgba(3.98, 63.75, 49.80, 0.98)': 'green_0',
    'rgba(0, 91, 86, 0.98)': 'green_1',
    '#95D31D': 'green_3',
    '#6A6A6A': 'gray_1',
    '#424242': 'gray_2',
    'white': 'white_0',
    '#FFFFFF': 'white_0',
    '#FFFDFD': 'white_2',
    '#F5F5F5': 'white_3',
    '#F4E0A2': 'yellow_2',
    '#26BA52': 'green_2',
    '#A80000': 'red_1',
    '#CC0A0A': 'red_0',
    '#FFCC32': 'yellow_1',
    '#F2A600': 'orange_2',
    '#FF7700': 'orange_0',
    '#FEB005': 'orange_1',
    '#BD4800': 'orange_3',
    '#044032': 'green_0',
    '#033F31': 'green_0',  # Equivalente hex de rgba(3.98, 63.75, 49.80, 0.98)
    '#005B56': 'green_1',
    '#8EBE21': 'green_4',
    '#FFF170': 'yellow_0',
    'rgba(203.51, 9.78, 9.78, 0.98)': 'red_1',
    'rgba(255, 250.75, 250.75, 0.60)': 'white_1',
    'rgba(188.80, 72.37, 0, 0.98)': 'orange_2',
    '#FF7801': 'orange_0',
    '#BA2655': 'red_1',
    '#A80000': 'red_1',
    'linear-gradient(180deg, #BA2655 0%, #A80000 100%)': 'red_1',
}

def normalize_color(color_str):
    """Normalize color string to match COLOR_MAP keys"""
    if not color_str:
        return 'white_0'
    
    color_str = color_str.strip()
    color_lower = color_str.lower()
    
    # Handle named colors first (before COLOR_MAP lookup)
    if color_lower == 'black':
        return 'black_0'
    if color_lower == 'white':
        return 'white_0'
    
    # Try exact match first
    if color_str in COLOR_MAP:
        return COLOR_MAP[color_str]
    
    # Try hex normalization
    if color_str.startswith('#'):
        upper = color_str.upper()
        if upper in COLOR_MAP:
            return COLOR_MAP[upper]
    
    # Try rgba normalization
    rgba_match = re.match(r'rgba\(([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)\)', color_str)
    if rgba_match:
        r, g, b, a = map(float, rgba_match.groups())
        rgba_key = f'rgba({r:.2f}, {g:.2f}, {b:.2f}, {a:.2f})'
        if rgba_key in COLOR_MAP:
            return COLOR_MAP[rgba_key]
        
        # Convert to hex and check COLOR_MAP
        hex_color = f'#{int(r):02x}{int(g):02x}{int(b):02x}'.upper()
        if hex_color in COLOR_MAP:
            return COLOR_MAP[hex_color]
        
        # Approximate matching for rgba
        if abs(r - 3.98) < 1 and abs(g - 63.75) < 1 and abs(b - 49.80) < 1:
            return 'green_0'
        if abs(r - 0) < 1 and abs(g - 91) < 1 and abs(b - 86) < 1:
            return 'green_1'
        if abs(r - 203.51) < 1 and abs(g - 9.78) < 1 and abs(b - 9.78) < 1:
            return 'red_1'
        if abs(r - 188.80) < 1 and abs(g - 72.37) < 1 and abs(b - 0) < 1:
            return 'orange_2'
    
    # Extract color from gradient
    if 'linear-gradient' in color_str:
        color_match = re.search(r'#([A-F0-9]{6})', color_str, re.IGNORECASE)
        if color_match:
            hex_color = '#' + color_match.group(1).upper()
            if hex_color in COLOR_MAP:
                return COLOR_MAP[hex_color]
    
    # Default fallback
    return 'white_0'

def extract_text_from_html(html_content):
    """Extract clean text from HTML, removing tags but preserving structure"""
    if not html_content:
        return ''
    
    # Remove script and style tags
    html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
    html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
    
    # Replace <br> with newlines
    html_content = re.sub(r'<br\s*/?>', '\n', html_content, flags=re.IGNORECASE)
    
    # Extract text between tags
    text = re.sub(r'<[^>]+>', ' ', html_content)
    text = unescape(text)
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def extract_color_from_style(style_str):
    """Extract color from style string"""
    if not style_str:
        return None
    
    # Look for color: value (stop at semicolon or end of string)
    color_match = re.search(r'color:\s*([^;]+?)(?:;|$)', style_str, re.IGNORECASE)
    if color_match:
        color_val = color_match.group(1).strip()
        # Remove any trailing whitespace or quotes
        color_val = re.sub(r'["\']+$', '', color_val).strip()
        return color_val
    
    return None

def extract_background_from_style(style_str):
    """Extract background color from style string"""
    if not style_str:
        return None
    
    # Look for background: value (stop at semicolon)
    bg_match = re.search(r'background:\s*([^;]+?)(?:;|$)', style_str, re.IGNORECASE)
    if bg_match:
        bg_value = bg_match.group(1).strip()
        
        # Clean up: remove any trailing whitespace or quotes
        bg_value = re.sub(r'["\']+$', '', bg_value).strip()
        
        # If it's a linear-gradient, extract the color from it
        if 'linear-gradient' in bg_value:
            # Check if the full gradient is in COLOR_MAP
            if bg_value in COLOR_MAP:
                return bg_value
            
            # Try to extract rgba color from gradient (most common)
            rgba_match = re.search(r'rgba\(([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)\)', bg_value)
            if rgba_match:
                r, g, b, a = map(float, rgba_match.groups())
                # Return rgba string for normalization
                return f'rgba({r:.2f}, {g:.2f}, {b:.2f}, {a:.2f})'
            
            # Try to extract hex color from gradient (use first color)
            hex_matches = re.findall(r'#([A-F0-9]{6})', bg_value, re.IGNORECASE)
            if hex_matches:
                # Use the first hex color found
                return '#' + hex_matches[0].upper()
        
        # Ensure hex colors have # prefix
        if not bg_value.startswith('#') and re.match(r'^[A-F0-9]{6}$', bg_value, re.IGNORECASE):
            bg_value = '#' + bg_value
        
        return bg_value
    
    return None

def parse_screen(html_block, screen_id):
    """Parse a single screen's HTML and extract all content"""
    contenido = {
        'id': screen_id
    }
    
    # Extract background color (appColor) - from the main screen div
    # Pattern: <div data-layer="SCREEN_ID" ... style="... background: COLOR ..."
    bg_color = None
    
    # Try multiple patterns to catch different HTML formats
    patterns = [
        # Pattern 1: background: COLOR; (with semicolon)
        r'<div\s+data-layer="' + re.escape(screen_id) + '"[^>]*style="[^"]*background:\s*([^;"]+);',
        # Pattern 2: background: COLOR (without semicolon, end of style)
        r'<div\s+data-layer="' + re.escape(screen_id) + '"[^>]*style="[^"]*background:\s*([^"]+)"',
        # Pattern 3: background: COLOR (anywhere in the div)
        r'<div\s+data-layer="' + re.escape(screen_id) + '"[^>]*background:\s*([^;\s"]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html_block, re.IGNORECASE | re.DOTALL)
        if match:
            bg_color = match.group(1).strip()
            # Clean up: remove any trailing characters that aren't part of the color
            # Stop at first space, semicolon, or quote
            bg_color = re.split(r'[\s;"]', bg_color)[0].strip()
            
            # Ensure hex colors start with #
            if not bg_color.startswith('#') and re.match(r'^[A-F0-9]{6}$', bg_color, re.IGNORECASE):
                bg_color = '#' + bg_color
            
            # Validate it's a reasonable color value
            if bg_color and (bg_color.startswith('#') or bg_color.startswith('rgba') or bg_color.startswith('rgb') or bg_color in ['white', 'black']):
                break
            else:
                bg_color = None
    
    if bg_color:
        normalized = normalize_color(bg_color)
        contenido['appColor'] = normalized
    else:
        # Last resort: default
        contenido['appColor'] = 'white_0'
    
    # Extract navigation bar color (navColor) - usually from header Rectangle
    nav_patterns = [
        r'Rectangle\s+(?:25|26|27|29|30|33|34)[^>]*background:\s*([^;]+)',
        r'Rectangle\s+10[^>]*background:\s*([^;]+)[^>]*Atrás',
    ]
    
    nav_color_found = False
    for pattern in nav_patterns:
        nav_match = re.search(pattern, html_block, re.IGNORECASE | re.DOTALL)
        if nav_match:
            nav_color = nav_match.group(1).strip()
            normalized_nav = normalize_color(nav_color)
            # Only use if it's not gray/white (those are usually content backgrounds)
            if normalized_nav not in ['gray_0', 'gray_1', 'gray_2', 'white_0', 'white_1', 'white_2', 'white_3']:
                contenido['navColor'] = normalized_nav
                nav_color_found = True
                break
    
    # Always use gray_0 for navColor
    contenido['navColor'] = 'gray_0'
    
    # Extract all text elements with their positions and styles
    text_elements = []
    
    # Find all div elements with text content
    div_pattern = r'<div[^>]*data-layer="([^"]+)"[^>]*style="([^"]*)"[^>]*>(.*?)</div>'
    div_matches = re.findall(div_pattern, html_block, re.DOTALL | re.IGNORECASE)
    
    for data_layer, style, content in div_matches:
        # Skip navigation elements - "Atrás" button in navbar (top < 150px)
        top_match_temp = re.search(r'top:\s*([\d.]+)px', style)
        top_temp = float(top_match_temp.group(1)) if top_match_temp else 9999
        
        # Skip "Atrás" button in navbar (always in top area)
        if (data_layer in ['Atrás', 'AtrS'] or 'Atrás' in content) and top_temp < 150:
            continue
        
        # Skip empty content
        text_content = extract_text_from_html(content)
        if not text_content or len(text_content.strip()) == 0:
            continue
        
        # Extract position from style
        top_match = re.search(r'top:\s*([\d.]+)px', style)
        left_match = re.search(r'left:\s*([\d.]+)px', style)
        top = float(top_match.group(1)) if top_match else 9999
        left = float(left_match.group(1)) if left_match else 0
        
        # Extract font size
        font_size_match = re.search(r'font-size:\s*([\d.]+)px', style)
        font_size = float(font_size_match.group(1)) if font_size_match else None
        
        # Extract font weight
        font_weight_match = re.search(r'font-weight:\s*(\d+)', style)
        font_weight = int(font_weight_match.group(1)) if font_weight_match else None
        
        # Extract color
        text_color = extract_color_from_style(style)
        normalized_text_color = normalize_color(text_color) if text_color else None
        
        # Check if text is white (check original color string, not normalized)
        is_white_text = False
        is_black_text = False
        if text_color:
            text_color_lower = text_color.strip().lower()
            # Explicitly check for black first (to avoid false positives)
            if (text_color_lower == 'black' or 
                text_color_lower == '#000000' or 
                text_color_lower == '#000' or
                normalized_text_color == 'black_0'):
                is_black_text = True
                is_white_text = False
            # Check various white color formats
            elif (
                text_color_lower == 'white' or 
                text_color_lower == '#ffffff' or
                text_color_lower == '#fff' or
                text_color_lower.startswith('rgba(255, 255, 255') or
                text_color_lower.startswith('rgb(255, 255, 255') or
                normalized_text_color == 'white_0'
            ):
                is_white_text = True
        
        # Check if centered
        is_center = 'text-align: center' in style or 'text-align:center' in style
        
        text_elements.append({
            'data_layer': data_layer,
            'text': text_content,
            'top': top,
            'left': left,
            'font_size': font_size,
            'font_weight': font_weight,
            'color': normalized_text_color,
            'is_white': is_white_text,
            'is_black': is_black_text,
            'is_center': is_center,
            'style': style,
            'raw_content': content
        })
    
    # Sort by top position
    text_elements.sort(key=lambda x: x['top'])
    
    # Identify main title FIRST (before processing buttons)
    # Title should be BEFORE buttons (top < 400px typically)
    # Also check for specific title patterns like "PROBABLE", "CONFIRMADO", etc.
    title_keywords = ['PROBABLE', 'CONFIRMADO', 'RE-INFECCIÓN', 'DEFINICIÓN', 'PRUEBAS DISPONIBLES', 
                      'Seleccione el escenario', 'Abordaje Inicial', 'Prueba rápida POSITIVA', 
                      'Prueba rápida NEGATIVA', 'Prueba treponémica', 'Prueba NO treponémica']
    
    title_candidates = []
    for e in text_elements:
        # Must be in top area (before buttons) - but not in navbar (top > 100)
        if e['top'] > 100 and e['top'] < 400:
            # Check if it matches title keywords or is large font
            text_upper = e['text'].upper()
            is_title_keyword = any(keyword.upper() in text_upper for keyword in title_keywords)
            is_large_font = e.get('font_size', 0) and e['font_size'] >= 28
            
            # Special case: "PROBABLE", "CONFIRMADO", etc. should always be titles if they're near top
            is_status_title = text_upper in ['PROBABLE', 'CONFIRMADO', 'RE-INFECCIÓN', 'RE-INFLECCIÓN']
            
            if is_title_keyword or is_large_font or is_status_title:
                title_candidates.append(e)
    
    if title_candidates:
        # Sort by position (top first), then by font size
        title_candidates.sort(key=lambda x: (x['top'], -(x['font_size'] or 0)))
        main_title = title_candidates[0]
        contenido['title'] = main_title['text']
        contenido['fontSize'] = 22  # Standardize title font size to 22
        if main_title['color']:
            contenido['textColor'] = main_title['color']
    
    # Extract buttons by finding colored rectangles and matching text nearby
    buttons = []
    
    # Find all rectangles with their positions and colors
    rect_pattern = r'<div[^>]*data-layer="(Rectangle\s+\d+)"[^>]*style="([^"]*)"'
    rect_matches = re.findall(rect_pattern, html_block, re.IGNORECASE)
    
    rectangles = []
    for rect_data_layer, rect_style in rect_matches:
        bg_color = extract_background_from_style(rect_style)
        if not bg_color:
            continue
        
        normalized_bg = normalize_color(bg_color)
        # Skip gray/white rectangles (those are usually content boxes)
        # BUT include them if they have rounded corners (border-radius) AND colored text (indicating buttons)
        has_border_radius = 'border-radius' in rect_style.lower()
        is_content_box = normalized_bg in ['gray_0', 'gray_1', 'gray_2', 'white_0', 'white_1', 'white_2', 'white_3']
        is_colored_button = normalized_bg not in ['gray_0', 'gray_1', 'gray_2', 'white_0', 'white_1', 'white_2', 'white_3']
        
        # Always include colored rectangles (they're buttons)
        # Skip white/gray content boxes unless they have border-radius (indicating they might be buttons)
        if is_content_box and not has_border_radius:
            continue
        
        # Extract position
        top_match = re.search(r'top:\s*([\d.]+)px', rect_style)
        left_match = re.search(r'left:\s*([\d.]+)px', rect_style)
        width_match = re.search(r'width:\s*([\d.]+)px', rect_style)
        height_match = re.search(r'height:\s*([\d.]+)px', rect_style)
        
        if top_match and left_match:
            rect_top = float(top_match.group(1))
            rect_left = float(left_match.group(1))
            rect_width = float(width_match.group(1)) if width_match else 100
            rect_height = float(height_match.group(1)) if height_match else 50
            
            rectangles.append({
                'top': rect_top,
                'left': rect_left,
                'width': rect_width,
                'height': rect_height,
                'bg_color': normalized_bg,
                'data_layer': rect_data_layer
            })
    
    # Match text elements to rectangles (buttons)
    for text_elem in text_elements:
        text_top = text_elem['top']
        text_left = text_elem['left']
        text = text_elem['text'].strip()
        
        # Skip empty or very short text (except + and - which are special buttons)
        if not text or (len(text.strip()) < 2 and text.strip() not in ['+', '-']):
            continue
        
        # Skip navigation elements (already filtered above)
        if text.lower() in ['atrás', 'atrs']:
            continue
        
        # Detect special buttons: + and -
        is_special_button = text.strip() in ['+', '-']
        
        # Check if this text is inside or near a colored rectangle
        # Find the closest matching rectangle
        best_match = None
        min_distance = float('inf')
        tolerance_x = 60
        tolerance_y = 60
        
        # For special buttons (+ and -), use tighter tolerance
        if is_special_button:
            tolerance_x = 30
            tolerance_y = 30
        
        for rect in rectangles:
            # Calculate distance from text to rectangle center
            rect_center_x = rect['left'] + rect['width'] / 2
            rect_center_y = rect['top'] + rect['height'] / 2
            text_center_x = text_left
            text_center_y = text_top
            
            # Check if text is within rectangle bounds (with tolerance)
            if (rect['left'] - tolerance_x <= text_center_x <= rect['left'] + rect['width'] + tolerance_x and
                rect['top'] - tolerance_y <= text_center_y <= rect['top'] + rect['height'] + tolerance_y):
                # Calculate distance to rectangle center
                distance = ((text_center_x - rect_center_x) ** 2 + (text_center_y - rect_center_y) ** 2) ** 0.5
                if distance < min_distance:
                    min_distance = distance
                    best_match = rect
        
        # Use the closest matching rectangle
        # Prioritize colored rectangles over white/gray ones
        if best_match and not any(b['text'] == text for b in buttons):
            # Skip if this text is the title (titles shouldn't be buttons unless they're explicitly buttons)
            if text == contenido.get('title', ''):
                # Only make it a button if it's NOT a status title (PROBABLE, CONFIRMADO, etc.)
                is_status_title = text.upper() in ['PROBABLE', 'CONFIRMADO', 'RE-INFECCIÓN', 'RE-INFLECCIÓN']
                if is_status_title:
                    continue  # Skip - status titles should not be buttons
            
            # Skip if text is in a white box - those are content texts, not buttons
            # White rectangles are content boxes, not buttons (unless they have special styling)
            if best_match['bg_color'] in ['white_0', 'white_1', 'white_2', 'white_3']:
                continue  # Skip - texts in white boxes are not buttons
            
            # Use the closest matching rectangle (don't prioritize colored over gray)
            # The closest rectangle is the best match, regardless of color
            final_match = best_match
            
            # Double check: don't add if it's a white background (those are content boxes, not buttons)
            # But gray rectangles CAN be buttons (like "No" button with gray_1)
            if final_match['bg_color'] in ['white_0', 'white_1', 'white_2', 'white_3']:
                continue
            
            buttons.append({
                'text': text,
                'bg_color': final_match['bg_color'],
                'data_layer': text_elem['data_layer'],
                'font_size': text_elem['font_size'],
                'is_center': text_elem['is_center'],
                'is_white': text_elem.get('is_white', False),
                'is_black': text_elem.get('is_black', False),
                'color': text_elem['color'],
                'top': text_elem['top'],
                'is_special': is_special_button
            })
    
    # Identify answer/description text (usually contains phrases like "Dado lo expuesto", "Considere", etc.)
    answer_keywords = ['Dado lo expuesto', 'Considere', 'Se sugiere', 'Recomendación', 'Continuar']
    answer_text = None
    for text_elem in text_elements:
        text_lower = text_elem['text'].lower()
        if any(keyword.lower() in text_lower for keyword in answer_keywords):
            if not answer_text or len(text_elem['text']) < len(answer_text):
                answer_text = text_elem['text']
    
    if answer_text:
        contenido['answer'] = answer_text
    
    # Build data array with all content elements
    # We'll add buttons and texts together, then sort by position
    data_array = []
    
    # Don't add title to data array - it's already in contenido['title']
    
    # Don't add answer to data array - it's already in contenido['answer']
    
    # Prepare buttons as data items (but don't add yet - we'll add with texts)
    button_items = []
    for button in buttons:
        button_text = button['text']
        # Skip only "Atrás" - other buttons like "Recomendación", "Ver manejo", "Seguimiento" 
        # can be content buttons with backgroundColor and navigateTo
        if button_text.lower() in ['atrás', 'atrs']:
            continue
        
        # This is a content button
        button_item = {
            'content': button_text,
            '_top': button.get('top', 9999)  # Store top for sorting
        }
        
        # Add backgroundColor (required for buttons)
        if button.get('bg_color'):
            button_item['backgroundColor'] = button['bg_color']
        
        # Normalize font sizes: buttons default to 20, special symbols to 48
        button_text_clean = button_text.strip()
        if button_text_clean in ['+', '-']:
            button_item['fontSize'] = 48
            button_item['isContentBig'] = True
        elif button.get('font_size'):
            button_item['fontSize'] = 20  # Standardize button font size
        else:
            button_item['fontSize'] = 20  # Default button font size
        if button.get('is_center'):
            button_item['isContentCenter'] = True
        
        # Determine text color based on background and text color
        # NEVER set isTextWhite if text is black
        bg_color = button.get('bg_color', '')
        is_text_black = button.get('is_black', False)
        is_text_white_from_color = button.get('is_white', False) or button.get('color') == 'white_0'
        
        # Special buttons (+ and -) have specific styling
        if button.get('is_special', False):
            # + and - buttons: isTextWhite should be false (as per example)
            # They have colored backgrounds but text is not white
            button_item['isTextWhite'] = False
        # If text is explicitly black, never mark as white
        elif is_text_black:
            # Don't set isTextWhite
            pass
        # If background is white, text should be black (not white)
        # But gray backgrounds CAN have white text (like "No" button)
        elif bg_color in ['white_0', 'white_1', 'white_2', 'white_3']:
            # Don't set isTextWhite - text should be visible (black) on white background
            pass
        # Gray backgrounds can have white text if the original text color was white
        elif bg_color in ['gray_0', 'gray_1', 'gray_2']:
            if is_text_white_from_color:
                button_item['isTextWhite'] = True
        # If background is colored and text is white, mark as white
        elif is_text_white_from_color:
            button_item['isTextWhite'] = True
        
        # Add navigateTo based on navigation flow
        # NEVER add navigateTo for "Atrás" or any back navigation
        navigate_to = get_navigate_to(screen_id, button_text)
        if navigate_to and navigate_to.lower() not in ['atrás', 'atrs', 'back']:
            button_item['navigateTo'] = navigate_to
        
        button_items.append(button_item)
    
    # Add other significant text elements (titles, subtitles, important content)
    # Sort by top position to maintain visual order
    text_elements_sorted = sorted(text_elements, key=lambda x: x['top'])
    
    for text_elem in text_elements_sorted:
        text = text_elem['text']
        
        # Skip if already added
        if any(item.get('content') == text for item in data_array):
            continue
        
        # Skip if it's a button we already processed
        if any(button['text'] == text for button in buttons):
            continue
        
        # Skip if this text is the title (title is already in contenido['title'])
        # Titles should not appear in data array unless they're also buttons
        if text == contenido.get('title', ''):
            # Check if this text is also a button (has backgroundColor)
            is_also_button = any(b['text'] == text for b in buttons)
            # If it's not a button, skip it (it's already the title)
            if not is_also_button:
                continue
        
        # Skip if it's the title (but we'll add it separately if it's important)
        is_title = text == contenido.get('title', '')
        
        # Skip if it's the answer
        if text == contenido.get('answer', ''):
            continue
        
        # Skip navigation elements
        if text.lower() in ['atrás', 'atrs']:
            continue
        
        # Skip titles that appear AFTER buttons (duplicates)
        # If this text matches the title and appears after buttons (top > 400), skip it
        if is_title and text_elem['top'] > 400:
            continue
        
        # Skip duplicate titles that appear below buttons
        # Check if this text is similar to the main title and appears after buttons
        main_title = contenido.get('title', '')
        if main_title and text_elem['top'] > 400:
            # Check if text is similar to title (fuzzy match)
            text_words = set(text.upper().split())
            title_words = set(main_title.upper().split())
            # If more than 50% of words match, it's likely a duplicate
            if len(text_words) > 0 and len(title_words) > 0:
                similarity = len(text_words & title_words) / max(len(text_words), len(title_words))
                if similarity > 0.5:
                    continue
        
        # Determine if this is important text that should be included
        font_size = text_elem.get('font_size', 0) or 0
        is_important_text = False
        
        # Important keywords that should always be included
        important_keywords = [
            'DEFINICIÓN', 'DIAGNÓSTICO', 'ABORDAJE', 'PROBABLE', 'CONFIRMADO',
            'PRUEBAS', 'DISPONIBLES', 'GESTACIONAL', 'CONGÉNITA', 'CONGENITA',
            'RECOMENDACIÓN', 'RECOMENDACION', 'DESCARTE', 'MANEJO', 'SEGUIMIENTO'
        ]
        
        # Check if it's important by keywords or size
        if any(keyword in text.upper() for keyword in important_keywords):
            is_important_text = True
        
        # Include if fontSize >= 20 OR if it's important text OR if fontSize >= 18 and centered
        if font_size >= 20:
            is_important_text = True
        elif font_size >= 18 and text_elem.get('is_center', False):
            is_important_text = True
        
        # Skip very small text unless it's important
        if font_size > 0 and font_size < 18 and not is_important_text:
            continue
        
        # Add significant text
        text_item = {
            'content': text,
            '_top': text_elem['top']  # Store top for sorting
        }
        
        # Normalize font sizes:
        # - Special symbols (+ -): fontSize 48, isContentBig, isTextWhite: false
        # - Regular text: fontSize 18
        text_clean = text.strip()
        if text_clean in ['+', '-']:
            text_item['fontSize'] = 48
            text_item['isContentBig'] = True
            text_item['isTextWhite'] = False  # As per example
        else:
            # Standardize text to fontSize 18 (not 20)
            text_item['fontSize'] = 18
        
        # If text is in a white box (Rectangle with white background), add backgroundColor
        # Check if text is inside a white rectangle
        text_top = text_elem['top']
        text_left = text_elem['left']
        is_in_white_box = False
        # Look for white rectangles near this text
        for rect in rectangles:
            if rect['bg_color'] == 'white_0':
                # Check if text is inside this rectangle
                if (rect['left'] <= text_left <= rect['left'] + rect['width'] and
                    rect['top'] <= text_top <= rect['top'] + rect['height']):
                    text_item['backgroundColor'] = 'white_0'
                    text_item['isContentCenter'] = True
                    is_in_white_box = True
                    # Texts in white boxes should NOT have navigateTo (only buttons do)
                    break
        
        # isContentCenter is already set if text is in white box
        if 'isContentCenter' not in text_item and text_elem.get('is_center', False):
            text_item['isContentCenter'] = True
        
        # Use is_white flag if available, otherwise check color
        # Only set isTextWhite if it's actually white, don't set it to False explicitly
        # NEVER mark black text as white
        is_actually_white = text_elem.get('is_white', False)
        is_actually_black = text_elem.get('is_black', False)
        normalized_color = text_elem.get('color')
        
        # NEVER mark black text as white
        if is_actually_black or normalized_color == 'black_0':
            # Don't set isTextWhite - text is black
            pass
        elif is_actually_white or normalized_color == 'white_0':
            # Only set isTextWhite if text is actually white AND not black
            text_item['isTextWhite'] = True
        
        # Add fontWeight if available and significant
        if text_elem.get('font_weight') and text_elem['font_weight'] >= 700:
            text_item['fontWeight'] = str(text_elem['font_weight'])
        
        data_array.append(text_item)
    
    # Now add button items to data array
    data_array.extend(button_items)
    
    # Sort data array by top position to maintain visual order
    def get_top_for_item(item):
        return item.get('_top', 9999)
    
    data_array.sort(key=get_top_for_item)
    
    # Remove temporary _top field before finalizing
    for item in data_array:
        if '_top' in item:
            del item['_top']
    
    # If we have data items, add them
    if data_array:
        contenido['data'] = data_array
    
    # Extract navigation buttons (but NEVER include "Atrás")
    navigate_buttons = []
    
    # Look for other navigation buttons (NOT "Atrás")
    nav_button_texts = ['Ver manejo', 'Ver Manejo', 'Recomendación', 'Seguimiento', 'Continuar', 'Registrar']
    for nav_text in nav_button_texts:
        for button in buttons:
            if nav_text.lower() in button['text'].lower():
                # Get navigateTo from button if available
                button_nav = get_navigate_to(screen_id, button['text'])
                navigate_buttons.append({
                    'text': nav_text, 
                    'button': button_nav if button_nav else ''
                })
                break
    
    if navigate_buttons:
        contenido['navigate'] = navigate_buttons[0]
    
    # Extract footer - most result/info screens use v2
    has_footer_indicator = 'footer' in html_block.lower() or 'v2' in html_block.lower()
    is_result_screen = any(keyword in screen_id.upper() for keyword in ['RESULT', 'INFO', 'FINAL'])
    has_navigate_button = 'navigate' in contenido and contenido['navigate'].get('text') not in ['', 'Atrás']
    
    if has_footer_indicator or is_result_screen or has_navigate_button:
        contenido['footer'] = 'v2'
    
    return contenido

def main():
    # Read the screens file
    with open('screens_code.txt', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into individual screens
    screen_ids = re.findall(r'<div data-layer="(VALLESIF_\w+)"', content)
    
    screens_data = []
    
    for i, screen_id in enumerate(screen_ids):
        # Find the start of this screen
        start_pattern = f'<div data-layer="{screen_id}"'
        start_idx = content.find(start_pattern)
        
        if start_idx == -1:
            continue
        
        # Find the end - either next screen or end of content
        if i < len(screen_ids) - 1:
            next_id = screen_ids[i + 1]
            end_pattern = f'<div data-layer="{next_id}"'
            end_idx = content.find(end_pattern, start_idx)
            if end_idx == -1:
                end_idx = len(content)
        else:
            end_idx = len(content)
        
        # Extract HTML block for this screen
        html_block = content[start_idx:end_idx]
        
        # Parse the screen
        try:
            contenido = parse_screen(html_block, screen_id)
            
            # Debug for VALLESIF_GES_2
            if screen_id == 'VALLESIF_GES_2':
                print(f"[DEBUG MAIN {screen_id}] appColor después de parse_screen: {contenido.get('appColor')}")
            
            # Determine if this screen should terminate the visit
            terminar_visita = 0
            if any(keyword in screen_id.upper() for keyword in ['RESULT', 'FINAL', 'EGRESO']):
                if 'EGRESO_SEGURO' in screen_id.upper() or 'FINAL' in screen_id.upper():
                    terminar_visita = 1
            
            data = {
                'id': screen_id,
                'tipo': screen_id,
                'id_encuesta': 1,
                'contenido': contenido,
                'terminar_visita': terminar_visita,
                'orden': 0,
                'activo': 1,
                'alarma': 0
            }
            
            # Debug for VALLESIF_GES_2
            if screen_id == 'VALLESIF_GES_2':
                print(f"[DEBUG MAIN {screen_id}] appColor en data antes de append: {data['contenido'].get('appColor')}")
            
            screens_data.append(data)
            
            # Debug for VALLESIF_GES_2
            if screen_id == 'VALLESIF_GES_2':
                last_item = screens_data[-1]
                print(f"[DEBUG MAIN {screen_id}] appColor en screens_data después de append: {last_item['contenido'].get('appColor')}")
            print(f"Parsed {screen_id}")
        except Exception as e:
            print(f"Error parsing {screen_id}: {e}")
            import traceback
            traceback.print_exc()
    
    # Create Postman collection
    collection = {
        'info': {
            'name': 'Syphilis Screens Insert Collection',
            'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'
        },
        'item': []
    }
    
    for screen_data in screens_data:
        item = {
            'name': f"Insert Screen {screen_data['id']}",
            'request': {
                'auth': {
                    'type': 'bearer',
                    'bearer': [
                        {
                            'key': 'token',
                            'value': '{{token}}',
                            'type': 'string'
                        }
                    ]
                },
                'method': 'POST',
                'header': [
                    {
                        'key': 'Content-Type',
                        'value': 'application/json',
                        'type': 'text'
                    }
                ],
                'body': {
                    'mode': 'raw',
                    'raw': json.dumps(screen_data, ensure_ascii=False, indent=2)
                },
                'url': {
                    'raw': '{{base_url}}/content/update',
                    'host': ['{{base_url}}'],
                    'path': ['content', 'update']
                },
                'description': f"Inserta o actualiza la pantalla {screen_data['id']} en la tabla encuesta_datos"
            },
            'response': []
        }
        collection['item'].append(item)
    
    # Write collection to file
    with open('Syphilis_Screens_Insert_Collection.json', 'w', encoding='utf-8') as f:
        json.dump(collection, f, ensure_ascii=False, indent=2)
    
    print(f"\nGenerated collection with {len(collection['item'])} screens")

if __name__ == '__main__':
    main()
