#!/usr/bin/env python3
"""Convert docx JSON to HTML article content in Romanian."""

import json
import re
import html
import time
from deep_translator import GoogleTranslator

translator = GoogleTranslator(source='ru', target='ro')
cache = {}

REPLACEMENTS_AFTER = {
    'Mosc': 'Musk',
    'Mosca': 'Musk',
    'Moscul': 'Musk',
    'Elon Mosc': 'Elon Musk',
    'Elon Musk': 'Elon Musk',
    'Nakhodka': 'Descoperire',
    'thdy': 'anii',
    'fataleeu': 'fatale',
    'nutone': 'fără',
    'paciențifara': 'pacienți fără',
    'standardtratament': 'tratament standard',
    'Decomparaţie': 'Comparativ cu',
    'picantsimptomedispăreacomplet': 'simptomele acute dispar complet',
    'Prinan': 'După un an',
    'În 10ani': 'După 10 ani',
    'PASULUL': 'PASUL',
    'blisterul': 'vezica urinara',
    'atac de cord': 'infarct',
    'ajuta': 'ajută',
    'patrunjel': 'pătrunjel',
    'sanatoasa': 'sănătoasă',
    'intareste': 'întărește',
    'imunitara': 'imunitară',
    'calmeaza': 'calmează',
    'inflamatia': 'inflamația',
    'restabileste': 'restabilește',
    'acasa': 'acasă',
    'Preţ': 'Preț',
    'cistita cronica': 'cistita cronică',
    'reanaliza': 'reanaliză',
    'Etajulînvață': 'Primiți',
    'cutiagol': 'cutia este goală',
    'euîncrezător': 'sunt încrezător',
    'ECăa fostparazit': 'A fost un parazit',
    'asemănător legumelor': 'stare vegetativă',
    'Am ajuns, nu pentru sănătate': 'profit, nu pentru sănătate',
    'Următoarele nu au fost publicate': 'Acest studiu nu a fost publicat',
    'Context științificxAI': 'Context științific xAI',
    'canceridivs': 'recidive',
    'radistruge': 'distruge',
    'intareste sistemul imunitara': 'întărește bariera imunitară',
    'restaurareformarea': 'restaurarea',
    'reliefzi': 'Ușurare zi',
    'Completdispariţie': 'Dispariție completă a',
    'Biofilmdistrus': 'Biofilm distrus',
    'Pe termen lungvindeca': 'Vindecare pe termen lung',
    'ramanesubmembrana mucoasa': 'rămâne sub mucoasă',
    'microscopieconfirmă': 'microscopie confirmă',
    'Dartemporar': 'dar temporar',
    'Darpermanent': 'dar permanent',
    'recidivain': 'recidivă în',
    'distrugepolizaharide': 'distruge polisaharidele',
    'B 4.2orisuperior': 'de 4,2 ori mai mare',
    'B 5.8datăsuperior': 'de 5,8 ori mai mare',
    'În 6.3orisuperior': 'de 6,3 ori mai mare',
    'În 7.1datăsuperior': 'de 7,1 ori mai mare',
    'Cazuri specifice (pe care le-am găsitxAI': 'Cazuri specifice (pe care le-a găsit xAI',
    'certificate de deces': 'certificate de deces',
    'pt40': 'timp de 40',
    'xAIanalizat': 'xAI a analizat',
    'xAIdescoperit': 'xAI a descoperit',
    'xAIa modelat': 'xAI a modelat',
    'xAIAm găsit': 'xAI a găsit',
    'protocol aprobatxAI': 'protocol aprobat de xAI',
    'Moscpeconferințea': 'Musk la conferință',
    'șiinflamația': 'și inflamația',
    'și OMS)': 'și OMS)',
}

PROTECT = [
    ('Cystiolla', '§CYST§'),
    ('CYSTIOLLA', '§CYSTU§'),
    ('Cystomorph Parasitus', '§PARA§'),
    ('xAI', '§XAI§'),
    ('D-манноза', '§DMAN§'),
    ('D-маннозу', '§DMAN§'),
    ('D-маннозы', '§DMAN§'),
    ('D-маннозе', '§DMAN§'),
    ('Elon Musk', '§ELON§'),
    ('111 RON', '§P111§'),
    ('780 RON', '§P780§'),
    ('FDA', '§FDA§'),
    ('ВОЗ', '§WHO§'),
]

UNPROTECT = {
    '§CYST§': 'Cystiolla',
    '§CYSTU§': 'CYSTIOLLA',
    '§PARA§': 'Cystomorph Parasitus',
    '§XAI§': 'xAI',
    '§DMAN§': 'D-manoză',
    '§ELON§': 'Elon Musk',
    '§P111§': '111 RON',
    '§P780§': '780 RON',
    '§FDA§': 'FDA',
    '§WHO§': 'OMS',
}

def protect_text(text):
    for orig, ph in PROTECT:
        text = text.replace(orig, ph)
    return text

def unprotect_text(text):
    for ph, orig in UNPROTECT.items():
        text = text.replace(ph, orig)
    for bad, good in REPLACEMENTS_AFTER.items():
        text = text.replace(bad, good)
    return text

def translate_all(texts):
    unique = []
    seen = set()
    for t in texts:
        t = t.strip()
        if t and t not in seen:
            seen.add(t)
            unique.append(t)
    
    chunk_size = 15
    for start in range(0, len(unique), chunk_size):
        chunk = unique[start:start+chunk_size]
        protected_chunk = [protect_text(t) for t in chunk]
        print(f'  batch {start//chunk_size + 1}/{(len(unique)+chunk_size-1)//chunk_size}...')
        try:
            results = translator.translate_batch(protected_chunk)
        except Exception as e:
            print(f'  batch error: {e}, falling back')
            results = []
            for c in protected_chunk:
                try:
                    results.append(translator.translate(c))
                except Exception:
                    results.append(c)
                time.sleep(0.2)
        for orig, result in zip(chunk, results):
            cache[orig] = unprotect_text(result or orig)
        time.sleep(0.5)

def translate(text):
    text = text.strip()
    if not text:
        return text
    return cache.get(text, text)

def para_plain(para):
    return ''.join(r.get('text', '') for r in para['runs'] if r.get('type') != 'image')

def format_text(text, bold=False, italic=False, align=None, color=None, bg=None):
    text = translate(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = html.escape(text)
    text = text.replace('&lt;b&gt;', '<b>').replace('&lt;/b&gt;', '</b>')
    if bold and '<b>' not in text:
        text = f'<b>{text}</b>'
    if italic:
        text = f'<i>{text}</i>'
    text = re.sub(r'(?<!["/>])(Cystiolla)(?!</a>)', r'<a href="#" style="color: skyblue;">\1</a>', text)
    styles = []
    if color:
        styles.append(f'color: {color}')
    if bg:
        styles.append(f'background-color: {bg}')
    if styles:
        text = f'<span style="{"; ".join(styles)}">{text}</span>'
    return text

def para_has_images(para):
    return any(r.get('type') == 'image' for r in para['runs'])

def para_images_html(para):
    parts = []
    for r in para['runs']:
        if r.get('type') == 'image':
            parts.append(f'<p style="text-align: center;"><img src="images/{r["src"]}" style="max-width: 700px; width: 100%;" loading="lazy"></p>')
    return ''.join(parts)

def para_is_all_bold(para):
    text_runs = [r for r in para['runs'] if r.get('type') != 'image' and r.get('text', '').strip()]
    return text_runs and all(r.get('bold') for r in text_runs)

def para_is_all_italic(para):
    text_runs = [r for r in para['runs'] if r.get('type') != 'image' and r.get('text', '').strip()]
    return text_runs and all(r.get('italic') for r in text_runs)

def get_para_color(para):
    for r in para['runs']:
        if r.get('color') and r['color'] not in ('auto', None):
            return r['color']
    return None

def render_paragraph(para, force_h1=False, force_h2=False):
    text = para_plain(para)
    imgs = para_images_html(para)
    if not text.strip() and imgs:
        return imgs
    
    align = para.get('align')
    style = para.get('style')
    lst = para.get('list')
    bold = para_is_all_bold(para)
    italic = para_is_all_italic(para)
    color = get_para_color(para)
    
    formatted = format_text(text, bold=bold, italic=italic, color=color)
    
    if lst:
        return f'<p>• {formatted}</p>{imgs}'
    
    if force_h1 or style == '1':
        return f'<h1><b>{formatted}</b></h1>{imgs}'
    if force_h2 or style == '2':
        return f'<h1><b>{formatted}</b></h1>{imgs}'
    
    p_style = ' style="text-align: center;"' if align == 'center' else ''
    return f'<p{p_style}>{formatted}</p>{imgs}'

def render_table(table):
    rows_html = []
    for ri, row in enumerate(table['rows']):
        cells_html = []
        for cell in row:
            cell_texts = [para_plain(p) for p in cell['paras']]
            full = ' '.join(t for t in cell_texts if t.strip())
            content = format_text(full, bold=(ri == 0))
            tag = 'th' if ri == 0 else 'td'
            cells_html.append(f'<{tag} style="border: 1px solid #ccc; padding: 8px;">{content}</{tag}>')
        rows_html.append('<tr>' + ''.join(cells_html) + '</tr>')
    return f'<table style="width: 100%; border-collapse: collapse; margin: 15px 0;">{"".join(rows_html)}</table>'

def collect_paragraph_texts(items):
    texts = []
    for item in items:
        if item['type'] == 'table':
            for row in item['rows']:
                for cell in row:
                    for p in cell['paras']:
                        t = para_plain(p).strip()
                        if t:
                            texts.append(t)
        else:
            t = para_plain(item).strip()
            if t:
                texts.append(t)
    return texts

def build_article(items):
    parts = []
    for i, item in enumerate(items):
        if item['type'] == 'table':
            parts.append(render_table(item))
            continue
        
        if i == 0:
            text = para_plain(item)
            formatted = format_text(text, bold=True)
            parts.append(f'<h1 style="text-align: center; font-weight: normal; font-size: 50px; margin-bottom: 40px;"><b>{formatted}</b></h1>')
            continue
        
        if i == 1:
            text = para_plain(item)
            formatted = format_text(text, italic=True)
            parts.append(f'<h2><b><i>{formatted}</i></b></h2>')
            continue
        
        html_block = render_paragraph(item)
        parts.append(html_block)
        
        if item.get('style') == '1' and i > 3:
            parts.append('<br>')
    
    return '\n'.join(parts)

if __name__ == '__main__':
    with open('docx_content.json', 'r', encoding='utf-8') as f:
        items = json.load(f)
    
    texts = collect_paragraph_texts(items)
    print(f'Translating {len(texts)} paragraphs...')
    translate_all(texts)
    print(f'Cached {len(cache)} translations')
    
    article = build_article(items)
    # Fix double bold/italic tags
    article = re.sub(r'<b><b>', '<b>', article)
    article = re.sub(r'</b></b>', '</b>', article)
    article = re.sub(r'<i><i>', '<i>', article)
    article = re.sub(r'</i></i>', '</i>', article)
    with open('article_content.html', 'w', encoding='utf-8') as f:
        f.write(article)
    print(f'Done: {len(article)} chars')
