#!/usr/bin/env python3
"""Patch index.html with article content from docx."""

import re

with open('article_content.html', 'r', encoding='utf-8') as f:
    article = f.read()

fixes = {
    '<b><b>': '<b>', '</b></b>': '</b>',
    '<i><i>': '<i>', '</i></i>': '</i>',
    'blisterul': 'vezica urinară', 'PASULUL': 'PASUL',
    'atac de cord': 'infarct', 'ajuta': 'ajută',
    'patrunjel': 'pătrunjel', 'sanatoasa': 'sănătoasă',
    'intareste': 'întărește', 'imunitara': 'imunitară',
    'calmeaza': 'calmează', 'inflamatia': 'inflamația',
    'restabileste': 'restabilește', 'acasa': 'acasă',
    'cistita cronica': 'cistita cronică', 'reanaliza': 'reanaliză',
    'ADEVARATA': 'ADEVĂRATĂ', 'INTELIGENTEA': 'INTELIGENȚA',
    'ARTIFICIALA': 'ARTIFICIALĂ', 'ŞTIU': 'ȘTIU', 'Merisor': 'Merișor',
    'CISTITA': 'CISTITĂ', 'RETETA': 'REȚETĂ', 'DEZVLUIT': 'DEZVĂLUIT',
    'IN 5 ANI': 'ÎN 5 ANI', 'DAR TAC': 'DAR TAC', 'Preţ': 'Preț',
    '<b> PASUL': '<b>PASUL', 'Primește pachetul': 'Primiți pachetul',
    'simți o ușurare': 'simțiți o ușurare',
}
for old, new in fixes.items():
    article = article.replace(old, new)

lines = article.split('\n')
h1_line = lines[0] if lines else ''
h2_line = lines[1] if len(lines) > 1 else ''
article_body = '\n'.join(lines[2:]) if len(lines) > 2 else ''

tags_section = '''												<div style="display: flex; flex-direction: column;">
																	
																	<b><div class="tabF" style="display: flex; gap: 10px; margin-bottom: 15px; font-size: 15px;">
																		<span style="background-color: rgb(255, 112, 112); color: white; padding: 5px; ">INTERVIU EXCLUSIV</span>
																		<span style="background-color: grey; color: white; padding: 5px;">SĂNĂTATE</span>
																		<span style="background-color: grey; color: white; padding: 5px;">TEHNOLOGIE</span>
																	</div></b>

																	<b><div class="tapF2" style="display: flex; flex-direction: row; gap: 10px; ">
																		<span><span offset="-3" class="alx-date" ></span> •</span>
																		<span style="text-decoration: underline;"> 9 minute de lectură </span> 
																		<span >• Vizualizări: 312 847</span>
																	</div> </b>

																</div>
'''

footer_before_form = '''
												<br>
												<h1><b>ATENȚIE! AU MAI RĂMAS DOAR 50 DE PACHETE CU REDUCERE LA 111 RON</b></h1>
												<p><b>Completați formularul acum, înainte să se epuizeze</b> </p>

'''

indent = '\t\t\t\t\t\t\t\t\t\t\t\t'
indented_h1 = indent + h1_line if h1_line.strip() else ''
indented_h2 = indent + h2_line if h2_line.strip() else ''
indented_article = '\n'.join(indent + line if line.strip() else line for line in article_body.split('\n'))

with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

new_title = 'Inteligența artificială a lui Elon Musk a dezvăluit adevărata rețetă împotriva cistitei: 66% dintre femeile cu cistită mor în 5 ani'
html = re.sub(r'<title>.*?</title>', f'<title>{new_title}</title>', html, flags=re.DOTALL)

pattern = r'(</style>\s*)(<h1\s+style="text-align: center; font-weight: normal; font-size: 50px; margin-bottom: 40px;">.*?</h1>\s*<div style="display: flex; flex-direction: column;">.*?</div>\s*)(.*?)(\s*<span id="oneform"></span>)'

def replacer(m):
    return m.group(1) + indented_h1 + '\n' + tags_section + '\n' + indented_h2 + '\n' + indented_article + footer_before_form + m.group(4)

new_html, count = re.subn(pattern, replacer, html, count=1, flags=re.DOTALL)
if count != 1:
    raise SystemExit(f'Replacement failed, count={count}')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

with open('index.html') as f:
    content = f.read()
assert content.count('oneform') == 1
assert 'Elon Musk' in content
assert 'order_form' in content
print('index.html updated successfully')
