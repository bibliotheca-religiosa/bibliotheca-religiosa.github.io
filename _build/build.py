#!/usr/bin/env python3
"""Genera el sitio estático de Bibliotheca Religiosa a partir de _build/data.json.

Uso (desde la raíz del repositorio):  python3 _build/build.py
Para añadir un opúsculo: copiar PDF a opuscula/pdf/, tapa a opuscula/img/,
añadir la entrada en data.json y volver a ejecutar este script.
Para añadir una colección: nueva entrada en "collections" (id = carpeta).
"""
import json, os, html, hashlib, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, '_build', 'data.json'), encoding='utf-8'))
SITE = 'https://bibliotheca-religiosa.github.io'
LANGS = ['es', 'it', 'fr', 'en', 'de', 'pt', 'uk', 'ar', 'zh']
RTL = {'ar'}  # lenguas que se escriben de derecha a izquierda

# Aviso en la ficha de una obra con "revision": true en data.json
REVISION = {'es': 'Texto en revisión', 'it': 'Testo in revisione', 'fr': 'Texte en cours de révision', 'en': 'Text under revision',
            'de': 'Text in Überarbeitung', 'pt': 'Texto em revisão', 'uk': 'Текст на доопрацюванні', 'ar': 'نصّ قيد المراجعة', 'zh': '文本修订中'}

def rev_label(it, lang):
    # "revision": true -> aviso general; {"es": "En corrección"} -> aviso propio, que sale también en la lista de la serie
    r = it['revision']
    return r.get(lang, r.get(it['orig'], REVISION[lang])) if isinstance(r, dict) else REVISION[lang]


def ver(path):
    # sufijo ?v=… para que el navegador no use una hoja de estilo vieja
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:8]
LNAME = {'es': 'Español', 'it': 'Italiano', 'fr': 'Français', 'en': 'English', 'de': 'Deutsch', 'pt': 'Português', 'uk': 'Українська', 'ar': 'العربية', 'zh': '中文'}

T = {
 'tagline': {'de': 'Studien zum Ordensleben und zum Kirchenrecht', 'es': 'Estudios sobre la vida religiosa y el derecho canónico',
             'it': 'Studi sulla vita religiosa e sul diritto canonico',
             'fr': 'Études sur la vie religieuse et le droit canonique',
             'en': 'Studies on religious life and canon law'},
 'langs': {'es': 'Publicaciones en español, italiano, francés, inglés y alemán.',
           'it': 'Pubblicazioni in italiano, spagnolo, francese, inglese e tedesco.',
           'fr': 'Publications en français, italien, espagnol, anglais et allemand.',
           'en': 'Publications in English, Italian, Spanish, French and German.',
           'de': 'Veröffentlichungen auf Deutsch, Italienisch, Spanisch, Französisch und Englisch.'},
 'tr_pending': {'es': 'Traducciones en preparación', 'it': 'Traduzioni in preparazione', 'fr': 'Traductions en préparation',
                'en': 'Translations in preparation', 'de': 'Übersetzungen in Vorbereitung'},
 'pending': {'es': 'Edición en español en preparación', 'it': 'Edizione italiana in preparazione',
             'fr': 'Édition française en préparation', 'en': 'English edition in preparation',
             'de': 'Deutsche Ausgabe in Vorbereitung'},
 'collections': {'de': 'Opuscula · Reihen', 'es': 'Opuscula · Series', 'it': 'Opuscula · Serie', 'fr': 'Opuscula · Séries', 'en': 'Opuscula · Series'},
 'opuscula_intro': {'es': 'Todos los escritos de la biblioteca se publican como <i>opuscula</i>, en series temáticas.',
                    'it': 'Tutti gli scritti della biblioteca sono pubblicati come <i>opuscula</i>, in serie tematiche.',
                    'fr': 'Tous les écrits de la bibliothèque sont publiés sous forme d’<i>opuscula</i>, en séries thématiques.',
                    'en': 'All the writings of the library are published as <i>opuscula</i>, in thematic series.',
                    'de': 'Alle Schriften der Bibliothek erscheinen als <i>Opuscula</i> in thematischen Reihen.'},
 'all_series': {'es': 'Todas las series', 'it': 'Tutte le serie', 'fr': 'Toutes les séries', 'en': 'All series', 'de': 'Alle Reihen'},
 'opus': {'de': 'Opusculum', 'es': 'Opúsculo', 'it': 'Opuscolo', 'fr': 'Opuscule', 'en': 'Opusculum'},
 'n_opus': {'de': ('Opusculum', 'Opuscula'), 'es': ('opúsculo', 'opúsculos'), 'it': ('opuscolo', 'opuscoli'),
            'fr': ('opuscule', 'opuscules'), 'en': ('opusculum', 'opuscula')},
 'download': {'de': 'PDF herunterladen', 'es': 'Descargar el PDF', 'it': 'Scarica il PDF', 'fr': 'Télécharger le PDF', 'en': 'Download the PDF'},
 'ed1': {'de': 'Erstausgabe', 'es': 'Primera edición', 'it': 'Prima edizione', 'fr': 'Première édition', 'en': 'First edition'},
 'ed2': {'de': 'Diese Ausgabe', 'es': 'Esta edición', 'it': 'Questa edizione', 'fr': 'Cette édition', 'en': 'This edition'},
 'pages': {'de': 'Seiten', 'es': 'páginas', 'it': 'pagine', 'fr': 'pages', 'en': 'pages'},
 'other': {'de': 'In anderen Sprachen', 'es': 'En otras lenguas', 'it': 'In altre lingue', 'fr': 'En d’autres langues', 'en': 'In other languages'},
 'toc': {'de': 'Inhalt', 'es': 'Índice', 'it': 'Indice', 'fr': 'Sommaire', 'en': 'Contents'},
 'part': {'de': 'Teil', 'es': 'Parte', 'it': 'Parte', 'fr': 'Partie', 'en': 'Part'},
 'chapter': {'de': 'Kapitel', 'es': 'Capítulo', 'it': 'Capitolo', 'fr': 'Chapitre', 'en': 'Chapter'},
 'excerpt': {'de': 'Beginn der Einleitung', 'es': 'Comienzo de la introducción', 'it': 'Inizio dell’introduzione',
             'fr': 'Début de l’introduction', 'en': 'Opening of the introduction'},
 'about': {'de': 'Über die Autorin', 'es': 'Sobre la autora', 'it': 'L’autrice', 'fr': 'À propos de l’autrice', 'en': 'About the author'},
 'orig': {'es': 'Texto original', 'it': 'Testo originale', 'fr': 'Texte original', 'en': 'Original text', 'de': 'Originaltext'},
 'transl': {  # [lengua de la página][lengua original]
   'es': {'fr': 'Traducción del francés', 'it': 'Traducción del italiano'},
   'it': {'fr': 'Traduzione dal francese', 'es': 'Traduzione dallo spagnolo'},
   'fr': {'it': 'Traduit de l’italien', 'es': 'Traduit de l’espagnol'},
   'en': {'fr': 'Translated from the French', 'it': 'Translated from the Italian', 'es': 'Translated from the Spanish'},
   'de': {'fr': 'Aus dem Französischen übersetzt', 'it': 'Aus dem Italienischen übersetzt', 'es': 'Aus dem Spanischen übersetzt'}},
 'browse': {'de': 'Im Buch blättern', 'es': 'Hojear el libro', 'it': 'Sfoglia il libro', 'fr': 'Feuilleter le livre', 'en': 'Browse the book'},
 'search': {'es': 'Buscar en los documentos', 'it': 'Cerca nei documenti', 'fr': 'Rechercher dans les documents',
            'en': 'Search the documents', 'de': 'In den Dokumenten suchen'},
 'search_ph': {'es': 'Palabras o «frase exacta»', 'it': 'Parole o «frase esatta»', 'fr': 'Mots ou « phrase exacte »',
               'en': 'Words or "exact phrase"', 'de': 'Wörter oder „genauer Wortlaut“'},
 'search_btn': {'es': 'Buscar', 'it': 'Cerca', 'fr': 'Rechercher', 'en': 'Search', 'de': 'Suchen'},
 'search_lang': {'es': 'Documentos en', 'it': 'Documenti in', 'fr': 'Documents en', 'en': 'Documents in', 'de': 'Dokumente auf'},
 'search_help': {'es': 'Se busca en el texto completo de los documentos. Las mayúsculas y los acentos no cuentan.',
                 'it': 'La ricerca avviene nel testo completo dei documenti. Maiuscole e accenti non contano.',
                 'fr': 'La recherche porte sur le texte intégral des documents. Majuscules et accents sont ignorés.',
                 'en': 'Searches the full text of the documents. Capitals and accents are ignored.',
                 'de': 'Durchsucht wird der vollständige Text der Dokumente. Groß-/Kleinschreibung und Akzente zählen nicht.'},
 'search_js': {  # textos que usa assets/buscar.js
   'es': {'loading': 'Cargando el índice…', 'none': 'Ningún resultado.', 'n1': 'resultado', 'nn': 'resultados', 'in': 'en', 'docs1': 'documento', 'docsn': 'documentos', 'para': 'n.', 'page': 'pág.', 'open': 'Abrir', 'more': 'Ver más resultados'},
   'it': {'loading': 'Caricamento dell’indice…', 'none': 'Nessun risultato.', 'n1': 'risultato', 'nn': 'risultati', 'in': 'in', 'docs1': 'documento', 'docsn': 'documenti', 'para': 'n.', 'page': 'p.', 'open': 'Apri', 'more': 'Altri risultati'},
   'fr': {'loading': 'Chargement de l’index…', 'none': 'Aucun résultat.', 'n1': 'résultat', 'nn': 'résultats', 'in': 'dans', 'docs1': 'document', 'docsn': 'documents', 'para': 'n.', 'page': 'p.', 'open': 'Ouvrir', 'more': 'Plus de résultats'},
   'en': {'loading': 'Loading the index…', 'none': 'No results.', 'n1': 'result', 'nn': 'results', 'in': 'in', 'docs1': 'document', 'docsn': 'documents', 'para': 'no.', 'page': 'p.', 'open': 'Open', 'more': 'More results'},
   'de': {'loading': 'Index wird geladen …', 'none': 'Keine Treffer.', 'n1': 'Treffer', 'nn': 'Treffer', 'in': 'in', 'docs1': 'Dokument', 'docsn': 'Dokumenten', 'para': 'Nr.', 'page': 'S.', 'open': 'Öffnen', 'more': 'Weitere Treffer'}},
 'browse_doc': {'de': 'Im Dokument blättern', 'es': 'Hojear el documento', 'it': 'Sfoglia il documento', 'fr': 'Feuilleter le document', 'en': 'Browse the document'},
 'zin': {'de': 'Vergrößern', 'es': 'Ampliar', 'it': 'Ingrandisci', 'fr': 'Agrandir', 'en': 'Zoom in'},
 'zout': {'de': 'Verkleinern', 'es': 'Reducir', 'it': 'Riduci', 'fr': 'Réduire', 'en': 'Zoom out'},
 'prev': {'de': 'Zurück', 'es': 'Anterior', 'it': 'Precedente', 'fr': 'Précédente', 'en': 'Previous'},
 'next': {'de': 'Weiter', 'es': 'Siguiente', 'it': 'Successiva', 'fr': 'Suivante', 'en': 'Next'},
 'back': {'de': 'Zurück zur Beschreibung', 'es': 'Volver a la ficha', 'it': 'Torna alla scheda', 'fr': 'Retour à la fiche', 'en': 'Back to details'},
 'home': {'de': 'Startseite', 'es': 'Inicio', 'it': 'Home', 'fr': 'Accueil', 'en': 'Home'},
 'motto_ref': {'de': 'Eph 1,10', 'es': 'Ef 1, 10', 'it': 'Ef 1,10', 'fr': 'Ep 1, 10', 'en': 'Eph 1:10'},
 'see_coll': {'de': 'Zur Reihe', 'es': 'Ver la colección', 'it': 'Vedi la collana', 'fr': 'Voir la collection', 'en': 'View the collection'},
 'read': {'de': 'Zur Beschreibung', 'es': 'Ver la ficha', 'it': 'Vai alla scheda', 'fr': 'Voir la fiche', 'en': 'View details'},
 'excerpt_doc': {'de': 'Beginn des Textes', 'es': 'Comienzo del texto', 'it': 'Inizio del testo', 'fr': 'Début du texte', 'en': 'Opening of the text'},
 'doc': {'de': 'Dokument', 'es': 'Documento', 'it': 'Documento', 'fr': 'Document', 'en': 'Document'},
 'n_doc': {'de': ('Dokument', 'Dokumente'), 'es': ('documento', 'documentos'), 'it': ('documento', 'documenti'),
           'fr': ('document', 'documents'), 'en': ('document', 'documents')},
 'doctypes': {
   'constituciones': {'es': 'Constituciones', 'it': 'Costituzioni', 'fr': 'Constitutions', 'en': 'Constitutions', 'de': 'Konstitutionen'},
   'directorios': {'es': 'Directorios', 'it': 'Direttori', 'fr': 'Directoires', 'en': 'Directories', 'de': 'Direktorien'},
   'reglamentos': {'es': 'Reglamentos', 'it': 'Regolamenti', 'fr': 'Règlements', 'en': 'Regulations', 'de': 'Ordnungen'},
   'instructivo': {'es': 'Instructivos', 'it': 'Istruzioni pratiche', 'fr': 'Instructions pratiques', 'en': 'Practical instructions', 'de': 'Praktische Anweisungen'},
   'lineamientos': {'es': 'Lineamientos', 'it': 'Linee guida', 'fr': 'Lignes directrices', 'en': 'Guidelines', 'de': 'Leitlinien'},
   'ratio': {'es': 'Ratio', 'it': 'Ratio', 'fr': 'Ratio', 'en': 'Ratio', 'de': 'Ratio'},
   'praxis': {'es': 'Praxis', 'it': 'Praxis', 'fr': 'Praxis', 'en': 'Praxis', 'de': 'Praxis'},
   'otros': {'es': 'Otros documentos', 'it': 'Altri documenti', 'fr': 'Autres documents', 'en': 'Other documents', 'de': 'Weitere Dokumente'},
   'conclusiones': {'es': 'Conclusiones de los Capítulos', 'it': 'Conclusioni dei Capitoli', 'fr': 'Conclusions des Chapitres', 'en': 'Conclusions of the Chapters', 'de': 'Beschlüsse der Kapitel'},
   'cartas': {'es': 'Cartas circulares', 'it': 'Lettere circolari', 'fr': 'Lettres circulaires', 'en': 'Circular letters', 'de': 'Rundschreiben'},
   'boletin': {'es': 'Boletín Oficial', 'it': 'Bollettino Ufficiale', 'fr': 'Bulletin officiel', 'en': 'Official Bulletin', 'de': 'Amtsblatt'},
   'reminiscencias': {'es': 'Reminiscencias', 'it': 'Reminiscenze', 'fr': 'Réminiscences', 'en': 'Reminiscences', 'de': 'Reminiszenzen'},
   'fundador': {'es': 'Escritos del fundador', 'it': 'Scritti del fondatore', 'fr': 'Écrits du fondateur', 'en': 'Writings of the founder', 'de': 'Schriften des Gründers'}},
 'cover': {'de': 'Umschlag von', 'es': 'Tapa de', 'it': 'Copertina di', 'fr': 'Couverture de', 'en': 'Cover of'},
}

# Portugués (pt, norma de Brasil) y ucraniano (uk), añadidos el 19-12-2026 (Maria)
T_PT_UK = {
 'tagline': ('Estudos sobre a vida religiosa e o direito canônico', 'Студії про чернече життя та канонічне право'),
 'tr_pending': ('Traduções em preparação', 'Переклади готуються'),
 'pending': ('Edição em português em preparação', 'Українське видання готується'),
 'collections': ('Opuscula · Séries', 'Opuscula · Серії'),
 'opuscula_intro': ('Todos os escritos da biblioteca são publicados como <i>opuscula</i>, em séries temáticas.',
                    'Усі твори бібліотеки виходять друком як <i>opuscula</i>, у тематичних серіях.'),
 'all_series': ('Todas as séries', 'Усі серії'),
 'opus': ('Opúsculo', 'Opusculum'),
 'n_opus': (('opúsculo', 'opúsculos'), ('opusculum', 'opuscula')),
 'download': ('Baixar o PDF', 'Завантажити PDF'),
 'ed1': ('Primeira edição', 'Перше видання'),
 'ed2': ('Esta edição', 'Це видання'),
 'pages': ('páginas', 'с.'),
 'other': ('Em outras línguas', 'Іншими мовами'),
 'toc': ('Sumário', 'Зміст'),
 'part': ('Parte', 'Частина'),
 'chapter': ('Capítulo', 'Розділ'),
 'excerpt': ('Início da introdução', 'Початок вступу'),
 'about': ('Sobre a autora', 'Про авторку'),
 'orig': ('Texto original', 'Оригінальний текст'),
 'transl': ({'fr': 'Tradução do francês', 'it': 'Tradução do italiano', 'es': 'Tradução do espanhol'},
            {'fr': 'Переклад з французької', 'it': 'Переклад з італійської', 'es': 'Переклад з іспанської'}),
 'browse': ('Folhear o livro', 'Гортати книгу'),
 'search': ('Pesquisar nos documentos', 'Пошук у документах'),
 'search_ph': ('Palavras ou “frase exata”', 'Слова або «точна фраза»'),
 'search_btn': ('Pesquisar', 'Шукати'),
 'search_lang': ('Documentos em', 'Документи мовою'),
 'search_help': ('A pesquisa abrange o texto completo dos documentos. Maiúsculas e acentos não contam.',
                 'Пошук ведеться в повному тексті документів. Великі літери та наголоси не враховуються.'),
 'search_js': ({'loading': 'Carregando o índice…', 'none': 'Nenhum resultado.', 'n1': 'resultado', 'nn': 'resultados', 'in': 'em', 'docs1': 'documento', 'docsn': 'documentos', 'para': 'n.', 'page': 'p.', 'open': 'Abrir', 'more': 'Mais resultados'},
               {'loading': 'Завантаження покажчика…', 'none': 'Нічого не знайдено.', 'n1': 'результат', 'nn': 'результатів', 'in': 'у', 'docs1': 'документі', 'docsn': 'документах', 'para': '№', 'page': 'с.', 'open': 'Відкрити', 'more': 'Більше результатів'}),
 'browse_doc': ('Folhear o documento', 'Гортати документ'),
 'zin': ('Ampliar', 'Збільшити'),
 'zout': ('Reduzir', 'Зменшити'),
 'prev': ('Anterior', 'Попередня'),
 'next': ('Seguinte', 'Наступна'),
 'back': ('Voltar à ficha', 'Повернутися до опису'),
 'home': ('Início', 'Головна'),
 'motto_ref': ('Ef 1,10', 'Еф 1, 10'),
 'see_coll': ('Ver a coleção', 'Переглянути серію'),
 'read': ('Ver a ficha', 'Переглянути опис'),
 'excerpt_doc': ('Início do texto', 'Початок тексту'),
 'doc': ('Documento', 'Документ'),
 'n_doc': (('documento', 'documentos'), ('документ', 'документи')),
 'cover': ('Capa de', 'Обкладинка:'),
}
DOCTYPES_PT_UK = {
 'constituciones': ('Constituições', 'Конституції'),
 'directorios': ('Diretórios', 'Директорії'),
 'reglamentos': ('Regulamentos', 'Регламенти'),
 'instructivo': ('Instruções práticas', 'Практичні інструкції'),
 'lineamientos': ('Diretrizes', 'Настанови'),
 'ratio': ('Ratio', 'Ratio'),
 'praxis': ('Praxis', 'Praxis'),
 'otros': ('Outros documentos', 'Інші документи'),
 'conclusiones': ('Conclusões dos Capítulos', 'Рішення Капітул'),
 'cartas': ('Cartas circulares', 'Циркулярні листи'),
 'boletin': ('Boletim Oficial', 'Офіційний бюлетень'),
 'reminiscencias': ('Reminiscências', 'Ремінісценції'),
 'fundador': ('Escritos do fundador', 'Писання засновника'),
}
for k, (pt, uk) in T_PT_UK.items():
    T[k]['pt'], T[k]['uk'] = pt, uk
for k, (pt, uk) in DOCTYPES_PT_UK.items():
    T['doctypes'][k]['pt'], T['doctypes'][k]['uk'] = pt, uk
T['langs'] = {
 'es': 'Publicaciones en español, italiano, francés, inglés, alemán, portugués y ucraniano.',
 'it': 'Pubblicazioni in italiano, spagnolo, francese, inglese, tedesco, portoghese e ucraino.',
 'fr': 'Publications en français, italien, espagnol, anglais, allemand, portugais et ukrainien.',
 'en': 'Publications in English, Italian, Spanish, French, German, Portuguese and Ukrainian.',
 'de': 'Veröffentlichungen auf Deutsch, Italienisch, Spanisch, Französisch, Englisch, Portugiesisch und Ukrainisch.',
 'pt': 'Publicações em português, italiano, espanhol, francês, inglês, alemão e ucraniano.',
 'uk': 'Видання українською, італійською, іспанською, французькою, англійською, німецькою та португальською мовами.'}

# Árabe (ar), añadido el 19-12-2026 (Maria). Árabe estándar moderno, terminología católica
# (Biblia: abreviaturas de la traducción jesuita; «vida religiosa» = الحياة الرهبانية).
T_AR = {
 'tagline': 'دراسات في الحياة الرهبانية والقانون الكنسي',
 'tr_pending': 'الترجمات قيد الإعداد',
 'pending': 'الطبعة العربية قيد الإعداد',
 'collections': 'Opuscula · السلاسل',
 'opuscula_intro': 'تُنشر جميع مؤلفات المكتبة بصفة <i>opuscula</i> (كتيّبات)، في سلاسل بحسب الموضوع.',
 'all_series': 'جميع السلاسل',
 'opus': 'Opusculum',
 'n_opus': ('opusculum', 'opuscula'),
 'download': 'تنزيل ملف PDF',
 'ed1': 'الطبعة الأولى',
 'ed2': 'هذه الطبعة',
 'pages': 'صفحة',
 'other': 'بلغات أخرى',
 'toc': 'المحتويات',
 'part': 'القسم',
 'chapter': 'الفصل',
 'excerpt': 'مطلع المقدّمة',
 'about': 'عن المؤلّفة',
 'orig': 'النصّ الأصلي',
 'transl': {'fr': 'مترجم عن الفرنسية', 'it': 'مترجم عن الإيطالية', 'es': 'مترجم عن الإسبانية'},
 'browse': 'تصفّح الكتاب',
 'search': 'البحث في الوثائق',
 'search_ph': 'كلمات أو «عبارة بعينها»',
 'search_btn': 'بحث',
 'search_lang': 'الوثائق باللغة',
 'search_help': 'يجري البحث في النصّ الكامل للوثائق، ولا تُحتسب الحروف الكبيرة ولا علامات التشكيل.',
 'search_js': {'loading': 'جارٍ تحميل الفهرس…', 'none': 'لا نتائج.', 'n1': 'نتيجة', 'nn': 'نتيجة', 'in': 'في', 'docs1': 'وثيقة', 'docsn': 'وثائق', 'para': 'رقم', 'page': 'ص.', 'open': 'فتح', 'more': 'مزيد من النتائج'},
 'browse_doc': 'تصفّح الوثيقة',
 'zin': 'تكبير',
 'zout': 'تصغير',
 'prev': 'السابقة',
 'next': 'التالية',
 'back': 'العودة إلى البطاقة',
 'home': 'الرئيسية',
 'motto_ref': 'أف 1: 10',
 'see_coll': 'عرض السلسلة',
 'read': 'عرض البطاقة',
 'excerpt_doc': 'مطلع النصّ',
 'doc': 'وثيقة',
 'n_doc': ('وثيقة', 'وثائق'),
 'cover': 'غلاف',
}
DOCTYPES_AR = {
 'constituciones': 'الدستور', 'directorios': 'الأدلّة', 'reglamentos': 'الأنظمة', 'instructivo': 'التعليمات العملية',
 'lineamientos': 'الخطوط التوجيهية', 'ratio': 'Ratio', 'praxis': 'Praxis', 'otros': 'وثائق أخرى',
 'conclusiones': 'مقرّرات المجامع العامة', 'cartas': 'الرسائل الدورية', 'boletin': 'النشرة الرسمية', 'reminiscencias': 'ذكريات', 'fundador': 'كتابات المؤسِّس',
}
for k, v in T_AR.items():
    T[k]['ar'] = v
for k, v in DOCTYPES_AR.items():
    T['doctypes'][k]['ar'] = v
T['langs'] = {
 'es': 'Publicaciones en español, italiano, francés, inglés, alemán, portugués, ucraniano y árabe.',
 'it': 'Pubblicazioni in italiano, spagnolo, francese, inglese, tedesco, portoghese, ucraino e arabo.',
 'fr': 'Publications en français, italien, espagnol, anglais, allemand, portugais, ukrainien et arabe.',
 'en': 'Publications in English, Italian, Spanish, French, German, Portuguese, Ukrainian and Arabic.',
 'de': 'Veröffentlichungen auf Deutsch, Italienisch, Spanisch, Französisch, Englisch, Portugiesisch, Ukrainisch und Arabisch.',
 'pt': 'Publicações em português, italiano, espanhol, francês, inglês, alemão, ucraniano e árabe.',
 'uk': 'Видання українською, італійською, іспанською, французькою, англійською, німецькою, португальською та арабською мовами.',
 'ar': 'منشورات بالعربية والإيطالية والإسبانية والفرنسية والإنكليزية والألمانية والبرتغالية والأوكرانية.'}

# Sección «Libri» (Maria, 19-12-2026): obras extensas fuera de las series de Opuscula
T['liber'] = {'es': 'Libro', 'it': 'Libro', 'fr': 'Livre', 'en': 'Book', 'de': 'Buch', 'pt': 'Livro', 'uk': 'Книга', 'ar': 'كتاب'}
T['n_lib'] = {'es': ('libro', 'libros'), 'it': ('libro', 'libri'), 'fr': ('livre', 'livres'), 'en': ('book', 'books'),
              'de': ('Buch', 'Bücher'), 'pt': ('livro', 'livros'), 'uk': ('книга', 'книги'), 'ar': ('كتاب', 'كتب')}
T['opuscula_intro'] = {
 'es': 'Los escritos breves de la biblioteca se publican como <i>opuscula</i>, en series temáticas; las obras extensas, en <i>Libri</i>.',
 'it': 'Gli scritti brevi della biblioteca sono pubblicati come <i>opuscula</i>, in serie tematiche; le opere più ampie, in <i>Libri</i>.',
 'fr': 'Les écrits brefs de la bibliothèque sont publiés sous forme d’<i>opuscula</i>, en séries thématiques ; les ouvrages plus longs, dans <i>Libri</i>.',
 'en': 'The shorter writings of the library are published as <i>opuscula</i>, in thematic series; the longer works, in <i>Libri</i>.',
 'de': 'Die kürzeren Schriften der Bibliothek erscheinen als <i>Opuscula</i> in thematischen Reihen, die umfangreicheren Werke in <i>Libri</i>.',
 'pt': 'Os escritos breves da biblioteca são publicados como <i>opuscula</i>, em séries temáticas; as obras extensas, em <i>Libri</i>.',
 'uk': 'Коротші твори бібліотеки виходять друком як <i>opuscula</i>, у тематичних серіях; більші праці — у <i>Libri</i>.',
 'ar': 'تُنشر المؤلفات القصيرة في المكتبة بصفة <i>opuscula</i> (كتيّبات)، في سلاسل بحسب الموضوع؛ أما المؤلفات المطوّلة ففي <i>Libri</i>.'}

# Chino mandarín (zh), añadido el 1-1-2027 (Maria). Caracteres simplificados; terminología católica de
# las versiones chinas publicadas por la Santa Sede (CIC, Vita consecrata); Biblia: siglas de Sigao (思高).
T_ZH = {
 'tagline': '修会生活与教会法研究',
 'tr_pending': '译本准备中',
 'pending': '中文版准备中',
 'collections': 'Opuscula · 系列',
 'all_series': '全部系列',
 'opus': 'Opusculum',
 'n_opus': ('opusculum', 'opuscula'),
 'download': '下载 PDF',
 'ed1': '初版',
 'ed2': '本版',
 'pages': '页',
 'other': '其他语言',
 'toc': '目录',
 'part': '部分',
 'chapter': '章',
 'excerpt': '导言开头',
 'about': '关于作者',
 'orig': '原文',
 'transl': {'fr': '译自法文', 'it': '译自意大利文', 'es': '译自西班牙文'},
 'browse': '翻阅',
 'search': '检索文献',
 'search_ph': '词语或“完整短语”',
 'search_btn': '检索',
 'search_lang': '文献语言',
 'search_help': '检索范围为文献全文，不区分大小写及重音符号。',
 'search_js': {'loading': '正在载入索引…', 'none': '没有结果。', 'n1': '条结果', 'nn': '条结果', 'in': '，见于', 'docs1': '份文献', 'docsn': '份文献', 'para': '编号', 'page': '页', 'open': '打开', 'more': '更多结果'},
 'browse_doc': '翻阅文献',
 'zin': '放大',
 'zout': '缩小',
 'prev': '上一页',
 'next': '下一页',
 'back': '返回简介',
 'home': '首页',
 'motto_ref': '弗 1:10',
 'see_coll': '查看系列',
 'read': '查看简介',
 'excerpt_doc': '正文开头',
 'doc': '文献',
 'n_doc': ('份文献', '份文献'),
 'cover': '封面：',
 'langs': '出版语言：中文、意大利文、西班牙文、法文、英文、德文、葡萄牙文、乌克兰文和阿拉伯文。',
 'liber': '书籍',
 'n_lib': ('本书', '本书'),
 'opuscula_intro': '本文库的短篇著作以 <i>opuscula</i>（小册子）形式按主题系列出版；篇幅较长的著作收入 <i>Libri</i>（书籍）。',
}
DOCTYPES_ZH = {
 'constituciones': '会宪', 'directorios': '指南', 'reglamentos': '规章', 'instructivo': '工作指引',
 'lineamientos': '准则', 'ratio': 'Ratio', 'praxis': 'Praxis', 'otros': '其他文献',
 'conclusiones': '大会决议', 'cartas': '通函', 'boletin': '公报', 'reminiscencias': '回忆', 'fundador': '创会人著作',
}
for k, v in T_ZH.items():
    T[k]['zh'] = v
for k, v in DOCTYPES_ZH.items():
    T['doctypes'][k]['zh'] = v

def numlabel(c, lang):
    return T['liber' if c.get('kind') == 'libri' else 'opus'][lang]

def e(s):
    return html.escape(s, quote=True)

def ti(s):
    # como e(), pero deja pasar <i>…</i> (latín en cursiva en los títulos)
    return e(s).replace('&lt;i&gt;', '<i>').replace('&lt;/i&gt;', '</i>')

def plain(s):
    return s.replace('<i>', '').replace('</i>', '')

def rel(depth, path):
    return '../' * depth + path

def page(lang, depth, title, desc, body, alts, ogimg=None, canon='', cls='', accent=None, noindex=False):
    """alts: dict lang -> path (relative to site root) of the same page in each language."""
    p = lambda x: rel(depth, x)
    switch = ' '.join(
        f'<a href="{p(alts[l])}" lang="{l}" hreflang="{l}"' + (' aria-current="true"' if l == lang else '') + f'>{l.upper()}</a>'
        for l in LANGS if l in alts)
    hreflang = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{alts[l]}">' for l in alts)
    og = f'<meta property="og:image" content="{SITE}/{ogimg}">' if ogimg else ''
    return f'''<!DOCTYPE html>
<html lang="{'zh-Hans' if lang == 'zh' else lang}"{' dir="rtl"' if lang in RTL else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{og}
<link rel="canonical" href="{SITE}/{canon}">{chr(10) + '<meta name="robots" content="noindex, nofollow">' if noindex else ''}
{hreflang}
<link rel="icon" href="{p('assets/img/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{p('assets/img/favicon.ico')}" sizes="any">
<link rel="apple-touch-icon" href="{p('assets/img/favicon-180.png')}">
<link rel="stylesheet" href="{p('assets/fonts.css')}?v={ver('assets/fonts.css')}?v={ver('assets/fonts.css')}">
<link rel="stylesheet" href="{p('assets/site.css')}?v={ver('assets/site.css')}?v={ver('assets/site.css')}">
<script defer src="{p('assets/visitas.js')}"></script>
</head>
<body class="{cls}"{accent_style(accent)}>
<header class="top">
<a class="brand" href="{p(lang + '/')}">Bibliotheca Religiosa</a>
<nav class="menu">{menu(lang, depth)}</nav>
<nav class="langs" aria-label="{ {'es':'Idioma','it':'Lingua','fr':'Langue','en':'Language','de':'Sprache','pt':'Idioma','uk':'Мова','ar':'اللغة','zh':'语言'}[lang] }">{switch}</nav>
</header>
<main>
{body}
</main>
<footer>
<div class="fin">
<a class="brand" href="{p(lang + '/')}">Bibliotheca Religiosa</a>
<p class="ftag">{T['tagline'][lang]}</p>
</div>
<nav class="fmenu">{menu(lang, depth)}</nav>
<nav class="flangs">{switch}</nav>
<p class="fcopy">{copyright_line(lang, COPY_SITE_YEAR)}</p>
</footer>
</body>
</html>
'''

# Pie de derechos (Maria, 16-12-2026): «© 2027 M. Simmermacher. …» solo en el pie del sitio
# (no en las fichas). En los PDF de sus opúsculos va en la página de créditos.
AUTHOR = 'María Vergine dei Tramonti Simmermacher, SSVM'
COPY_SITE_YEAR = '2027'
COPY_ITEM_YEAR = '2027'
SHORT = 'M. Simmermacher'  # Maria, 16-12: nombre abreviado en las líneas ©
RIGHTS = {'es': 'Todos los derechos reservados.', 'it': 'Tutti i diritti riservati.',
          'fr': 'Tous droits réservés.', 'en': 'All rights reserved.', 'de': 'Alle Rechte vorbehalten.',
          'pt': 'Todos os direitos reservados.', 'uk': 'Усі права застережено.', 'ar': 'جميع الحقوق محفوظة.', 'zh': '保留所有权利。'}

def copyright_line(lang, year, who=AUTHOR):
    return f'© {year} {e(who.replace(AUTHOR, SHORT))}. {RIGHTS[lang]}'

def item_copyright(c, it, lang):
    if c.get('kind') == 'documenta':
        return ''
    a = it['author'].get(lang, it['author'][it['orig']]) if isinstance(it['author'], dict) else it['author']
    if AUTHOR not in a:
        return ''
    return '<p class="bcopy">' + copyright_line(lang, COPY_ITEM_YEAR, a) + '</p>'

def accent_style(color):
    # cada colección puede tener su color (p. ej. azul para Opuscula de Sanctis)
    return f' style="--red:{color}"' if color else ''

def logo_img(c, depth, cls='clogo'):
    w, h = c.get('logo_size', [551, 64])
    return (f'<img class="{cls}" src="{rel(depth, c["logo"])}" alt="{e(c["name"])}" width="{w}" height="{h}" '
            f'style="--lw:{w / 551:.3f}">')

def opus_colls():
    return [c for c in DATA['collections'] if c.get('kind') not in ('documenta', 'libri')]

def libri_colls():
    return [c for c in DATA['collections'] if c.get('kind') == 'libri']

def doc_colls():
    return [c for c in DATA['collections'] if c.get('kind') == 'documenta']

def menu(lang, depth):
    # Inicio · OPUSCULA: De Vita Religiosa · De Sanctis · ... | Documenta SSVM
    series = ''.join(f'<a class="mser" href="{rel(depth, lang + "/" + c["id"] + "/")}">{c["short"]}</a>' for c in opus_colls())
    docs = ''.join(f'<span class="mgroup"><a class="mhead" href="{rel(depth, lang + "/" + c["id"] + "/")}">{c["short"]}</a></span>' for c in libri_colls() + doc_colls())
    return (f'<a href="{rel(depth, lang + "/")}">{T["home"][lang]}</a>'
            f'<span class="mgroup"><a class="mhead" href="{rel(depth, lang + "/series/")}">Opuscula</a>{series}</span>{docs}')

# Sitio oculto a los buscadores (Maria, 01-01-2027: «que esté lo más escondido posible»).
# write() pone la etiqueta en TODA página HTML, también en las futuras. Para volver a
# aparecer en Google: OCULTO = False y ejecutar build.py (rehace también robots.txt).
OCULTO = True
ROBOTS = '<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">'

def ocultar(content):
    if not OCULTO or 'name="robots"' in content:
        return content
    nuevo = content.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + ROBOTS, 1)
    assert nuevo != content, 'página sin <meta charset="utf-8">: no se puede poner noindex'
    return nuevo

# Las páginas HTML NO se bloquean aquí: Google tiene que poder leerlas para ver el noindex.
# Los PDF, imágenes e índices no admiten esa etiqueta y solo se pueden bloquear.
# No hay sitemap, a propósito.
ROBOTS_TXT = '''User-agent: *
Disallow: /*.pdf$
Disallow: /*.jpg$
Disallow: /*.png$
Disallow: /*.svg$
Disallow: /documenta/buscar/

User-agent: Googlebot-Image
User-agent: GPTBot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: CCBot
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: PerplexityBot
User-agent: Bytespider
User-agent: Amazonbot
User-agent: Meta-ExternalAgent
User-agent: ia_archiver
User-agent: archive.org_bot
Disallow: /
'''

def write(path, content):
    if path.endswith('.html'):
        content = ocultar(content)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)

def fsize(path):
    b = os.path.getsize(os.path.join(ROOT, path))
    return f'{b / 1048576:.1f} MB'.replace('.', ',')

def has(it, lang):
    return lang in it['pdf']

def fb(it, lang):
    # lengua que se muestra si el opúsculo aún no existe en esta lengua
    return lang if has(it, lang) else it['orig']

def item_alts(c, it, suffix=''):
    return {l: (item_path(c, it, l) + suffix if has(it, l) else f"{l}/{c['id']}/") for l in LANGS}

def item_path(coll, it, lang):
    return f"{lang}/{coll['id']}/{it['slug'][lang]}/"

def n_items(coll, lang):
    n = len(coll['items'])
    w = T['n_doc' if coll.get('kind') == 'documenta' else 'n_lib' if coll.get('kind') == 'libri' else 'n_opus'][lang][0 if n == 1 else 1]
    return f'{n} {w}'

def cover(it, lang, depth, cls='cover'):
    return (f'<img class="{cls}" src="{rel(depth, it["cover"][lang])}" '
            f'alt="{e(T["cover"][lang] + " " + plain(it["title"][lang]))}" width="825" height="1275" loading="lazy">')

# ---------- subsección «Cartas circulares» de Documenta (Maria, 19-12-2026) ----------
_CF = os.path.join(ROOT, '_build', 'circulares.json')
CIRC = json.load(open(_CF)) if os.path.exists(_CF) else {'govs': []}
CC = {
 'intro': {'es': 'Cartas circulares de las Superioras Generales del Instituto, agrupadas por gobierno y ordenadas por año. Elija un tema para ver solo las cartas de ese tema; cada carta se abre en el visor, en su página del volumen.',
           'it': 'Lettere circolari delle Superiore Generali dell’Istituto, raggruppate per governo e ordinate per anno. Scegliete un tema per vedere solo le lettere di quel tema; ogni lettera si apre nel visore, alla sua pagina del volume.',
           'fr': 'Lettres circulaires des Supérieures générales de l’Institut, groupées par gouvernement et classées par année. Choisissez un thème pour ne voir que les lettres de ce thème ; chaque lettre s’ouvre dans la visionneuse, à sa page du volume.',
           'en': 'Circular letters of the Superiors General of the Institute, grouped by term of government and arranged by year. Choose a theme to see only the letters on that theme; each letter opens in the viewer at its page in the volume.',
           'de': 'Rundschreiben der Generaloberinnen des Instituts, nach Amtszeit gruppiert und nach Jahren geordnet. Wählen Sie ein Thema, um nur die Briefe zu diesem Thema zu sehen; jeder Brief öffnet sich im Betrachter auf seiner Seite des Bandes.',
           'pt': 'Cartas circulares das Superioras Gerais do Instituto, agrupadas por governo e ordenadas por ano. Escolha um tema para ver só as cartas desse tema; cada carta se abre no visualizador, na sua página do volume.',
           'uk': 'Циркулярні листи генеральних настоятельок Інституту, згруповані за періодами правління та впорядковані за роками. Оберіть тему, щоб бачити лише листи з цієї теми; кожен лист відкривається у переглядачі на своїй сторінці тому.'},
 'all': {'es': 'Todas', 'it': 'Tutte', 'fr': 'Toutes', 'en': 'All', 'de': 'Alle', 'pt': 'Todas', 'uk': 'Усі'},
 'sg': {'es': 'Superiora General', 'it': 'Superiora Generale', 'fr': 'Supérieure générale', 'en': 'Superior General', 'de': 'Generaloberin', 'pt': 'Superiora Geral', 'uk': 'Генеральна настоятелька'},
 'n': {'es': 'cartas', 'it': 'lettere', 'fr': 'lettres', 'en': 'letters', 'de': 'Briefe', 'pt': 'cartas', 'uk': 'листів'},
 'vol': {'es': 'Ficha y PDF del volumen', 'it': 'Scheda e PDF del volume', 'fr': 'Fiche et PDF du volume', 'en': 'Volume details and PDF', 'de': 'Beschreibung und PDF des Bandes', 'pt': 'Ficha e PDF do volume', 'uk': 'Опис і PDF тому'},
 'p': {'es': 'p.', 'it': 'p.', 'fr': 'p.', 'en': 'p.', 'de': 'S.', 'pt': 'p.', 'uk': 'с.'},
 'orig': {'it': 'Le lettere sono nel loro originale spagnolo; la traduzione è in preparazione.', 'fr': 'Les lettres sont dans leur original espagnol ; la traduction est en préparation.',
          'en': 'The letters are in their original Spanish; the translation is in preparation.', 'de': 'Die Briefe liegen im spanischen Original vor; die Übersetzung ist in Vorbereitung.',
          'pt': 'As cartas estão no original espanhol; a tradução está em preparação.', 'uk': 'Листи подано в іспанському оригіналі; переклад готується.'},
 'link': {'es': 'Ver las cartas por año y por tema', 'it': 'Vedi le lettere per anno e per tema', 'fr': 'Voir les lettres par année et par thème', 'en': 'Browse the letters by year and theme',
          'de': 'Briefe nach Jahr und Thema ansehen', 'pt': 'Ver as cartas por ano e por tema', 'uk': 'Переглянути листи за роками й темами'},
 'month': {'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre', 'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre',
           'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre', 'en': 'January February March April May June July August September October November December',
           'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember', 'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',
           'uk': 'січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня'},
 'temas': {
  'gob': {'es': 'Gobierno', 'it': 'Governo', 'fr': 'Gouvernement', 'en': 'Government', 'de': 'Leitung', 'pt': 'Governo', 'uk': 'Управління'},
  'cg': {'es': 'Capítulo General', 'it': 'Capitolo Generale', 'fr': 'Chapitre général', 'en': 'General Chapter', 'de': 'Generalkapitel', 'pt': 'Capítulo Geral', 'uk': 'Генеральна капітула'},
  'cp': {'es': 'Capítulos provinciales', 'it': 'Capitoli provinciali', 'fr': 'Chapitres provinciaux', 'en': 'Provincial Chapters', 'de': 'Provinzkapitel', 'pt': 'Capítulos provinciais', 'uk': 'Провінційні капітули'},
  'conf': {'es': 'Conferencia General', 'it': 'Conferenza Generale', 'fr': 'Conférence générale', 'en': 'General Conference', 'de': 'Generalkonferenz', 'pt': 'Conferência Geral', 'uk': 'Генеральна конференція'},
  'vc': {'es': 'Vida contemplativa', 'it': 'Vita contemplativa', 'fr': 'Vie contemplative', 'en': 'Contemplative life', 'de': 'Kontemplatives Leben', 'pt': 'Vida contemplativa', 'uk': 'Споглядальне життя'},
  'com': {'es': 'Comunicaciones', 'it': 'Comunicazioni', 'fr': 'Communications', 'en': 'Communications', 'de': 'Kommunikation', 'pt': 'Comunicações', 'uk': 'Комунікації'},
  'est': {'es': 'Estudios', 'it': 'Studi', 'fr': 'Études', 'en': 'Studies', 'de': 'Studium', 'pt': 'Estudos', 'uk': 'Навчання'},
  'sec': {'es': 'Secretaría', 'it': 'Segreteria', 'fr': 'Secrétariat', 'en': 'Secretariat', 'de': 'Sekretariat', 'pt': 'Secretaria', 'uk': 'Секретаріат'},
  'ref': {'es': 'Reflexiones y crónicas', 'it': 'Riflessioni e cronache', 'fr': 'Réflexions et chroniques', 'en': 'Reflections and chronicles', 'de': 'Betrachtungen und Chroniken', 'pt': 'Reflexões e crônicas', 'uk': 'Роздуми і хроніки'},
  'var': {'es': 'Varios', 'it': 'Varie', 'fr': 'Divers', 'en': 'Miscellaneous', 'de': 'Verschiedenes', 'pt': 'Diversos', 'uk': 'Різне'}},
}

CC_AR = {
 'intro': 'رسائل دورية للرئيسات العامّات في المعهد، مجمّعة بحسب فترات الحكم ومرتّبة بحسب السنة. اختر موضوعًا لعرض رسائل هذا الموضوع وحدها؛ وتُفتح كلّ رسالة في أداة العرض، في صفحتها من المجلّد.',
 'all': 'الكلّ', 'sg': 'الرئيسة العامّة', 'n': 'رسالة', 'vol': 'بطاقة المجلّد وملف PDF', 'p': 'ص.',
 'orig': 'الرسائل بلغتها الإسبانية الأصلية؛ والترجمة قيد الإعداد.',
 'link': 'عرض الرسائل بحسب السنة والموضوع',
 'month': 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر',
}
for k, v in CC_AR.items():
    CC[k]['ar'] = v
for k, v in {'gob': 'الحكم', 'cg': 'المجمع العام', 'cp': 'المجامع الإقليمية', 'conf': 'المؤتمر العام', 'vc': 'الحياة التأمّلية',
             'com': 'الاتصالات', 'est': 'الدراسات', 'sec': 'الأمانة العامة', 'ref': 'تأمّلات وأخبار', 'var': 'متفرّقات'}.items():
    CC['temas'][k]['ar'] = v

CC_ZH = {
 'intro': '本修会历任总会长的通函，按任期分组，并按年份排列。选择一个主题，即可只看该主题的通函；每封通函都会在阅览器中打开，显示其在该卷中的页面。',
 'all': '全部', 'sg': '总会长', 'n': '封通函', 'vol': '该卷简介及 PDF', 'p': '页',
 'orig': '通函为西班牙文原文；译本准备中。',
 'link': '按年份和主题查看通函',
 'month': '1月 2月 3月 4月 5月 6月 7月 8月 9月 10月 11月 12月',
}
for k, v in CC_ZH.items():
    CC[k]['zh'] = v
for k, v in {'gob': '治理', 'cg': '总会议', 'cp': '省会议', 'conf': '总会谘议会', 'vc': '默观生活',
             'com': '通讯', 'est': '学业', 'sec': '秘书处', 'ref': '省思与纪事', 'var': '杂项'}.items():
    CC['temas'][k]['zh'] = v

def cc_date(x, lang):
    y, m, d = x['iso'].split('-')
    mo = CC['month'][lang].split()[int(m) - 1]
    if lang == 'zh':
        s = y + '年' + ('' if x['prec'] == 'y' else mo + ('' if x['prec'] == 'm' else f'{int(d)}日'))
    elif x['prec'] == 'y':
        s = y
    elif x['prec'] == 'm':
        s = f'{mo} de {y}' if lang in ('es', 'pt') else (y if lang == 'uk' else f'{mo} {y}')
    else:
        dd = str(int(d))
        s = {'es': f'{dd} de {mo} de {y}', 'pt': f'{dd} de {mo} de {y}', 'en': f'{mo} {dd}, {y}', 'de': f'{dd}. {mo} {y}'}.get(lang, f'{dd} {mo} {y}')
    return f'[{s}]' if x['approx'] else s

CC_JS = ("(function(){var bs=document.querySelectorAll('.cchip');bs.forEach(function(b){b.addEventListener('click',function(){"
         "var t=b.dataset.t;bs.forEach(function(x){x.classList.toggle('on',x===b)});"
         "document.querySelectorAll('.cl').forEach(function(l){l.hidden=!!t&&l.dataset.t!==t});"
         "document.querySelectorAll('.cy').forEach(function(s){s.hidden=!s.querySelector('.cl:not([hidden])')});})})})();")

def build_circulares(lang):
    c = next(iter(doc_colls()), None)
    if not c or not CIRC['govs']:
        return
    d = 3
    temas = CC['temas']
    used = [t for t in temas if any(x['tema'] == t for g in CIRC['govs'] for x in g['letters'])]
    chips = f'<button class="cchip on" data-t="">{CC["all"][lang]}</button>' + ''.join(
        f'<button class="cchip" data-t="{t}">{temas[t][lang]}</button>' for t in used)
    govs = []
    for g in CIRC['govs']:
        it = next(i for i in c['items'] if i['cover'].get('es', '').endswith(g['item'] + '-es.jpg'))
        fl = lang if has(it, lang) else it['orig']
        base = rel(d, item_path(c, it, fl))
        years = {}
        for x in g['letters']:
            years.setdefault(x['iso'][:4], []).append(x)
        ys = []

        def lbase(x):
            # carta publicada como item propio (fuera del volumen): enlace a su visor
            if not x.get('item'):
                return base, fl
            xi = next(i for i in c['items'] if i['cover'].get('es', '').endswith(x['item'] + '-es.jpg'))
            xfl = lang if has(xi, lang) else xi['orig']
            return rel(d, item_path(c, xi, xfl)), xfl
        for y, xs in years.items():
            li = ''.join(
                f'<li class="cl" data-t="{x["tema"]}"><span class="cd">{e(cc_date(x, lang))}</span> '
                f'<a href="{lbase(x)[0]}hojear/#{x.get("pg", {}).get(lbase(x)[1], x["page"])}" lang="{lbase(x)[1]}">{e(x.get("t", {}).get(lbase(x)[1], x["title"]))}</a> '
                f'<span class="ct">{temas[x["tema"]][lang]}</span> <span class="cp">{CC["p"][lang]} {x.get("pg", {}).get(lbase(x)[1], x["page"])}</span></li>'
                for x in xs)
            ys.append(f'<section class="cy"><h3>{y}</h3><ol class="cletters">{li}</ol></section>')
        head = f'{e(g["name"])} <span class="cgy">\u00b7 {CC["sg"][lang]} \u00b7 {g["years"]}</span>'
        govs.append(f'<section class="cgov">\n<h2 class="dtype">{head}</h2>\n'
                    f'<p class="cvol"><a href="{base}">{CC["vol"][lang]}</a> \u00b7 {len(g["letters"])} {CC["n"][lang]}</p>\n'
                    + ''.join(ys) + '\n</section>')
    note = '' if lang == 'es' or all(has(it, lang) for it in c['items'] if any(it['cover'].get('es', '').endswith(g['item'] + '-es.jpg') for g in CIRC['govs'])) else f'<p class="cnote">{CC["orig"][lang]}</p>'
    body = (f'<div class="chead">\n<p class="crumb"><a href="../">{c["name"]}</a></p>\n'
            f'<h1 class="ctitle">{T["doctypes"]["cartas"][lang]}</h1>\n<p class="cdesc">{CC["intro"][lang]}</p>\n{note}\n'
            f'<p class="cchips">{chips}</p>\n</div>\n' + ''.join(govs) + f'\n<script>{CC_JS}</script>')
    write(f'{lang}/{c["id"]}/cartas-circulares/index.html',
          page(lang, d, f'{T["doctypes"]["cartas"][lang]} \u00b7 {c["name"]} \u00b7 Bibliotheca Religiosa', CC['intro'][lang], body,
               {l: f'{l}/{c["id"]}/cartas-circulares/' for l in LANGS}, canon=f'{lang}/{c["id"]}/cartas-circulares/', accent=c.get('color')))

# ---------- raíz: elección de lengua ----------
def build_root():
    rows = '\n'.join(
        f'<li><a href="{l}/" lang="{l}" hreflang="{l}"><span class="ln">{LNAME[l]}</span>'
        f'<span class="tl">{T["tagline"][l]}</span></a></li>' for l in LANGS)
    alts = {l: f'{l}/' for l in LANGS}
    hreflang = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{l}/">' for l in LANGS)
    write('index.html', f'''<!DOCTYPE html>
<html lang="la">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bibliotheca Religiosa</title>
<meta name="description" content="{e(T['tagline']['es'])} · {e(T['tagline']['fr'])}">
<link rel="canonical" href="{SITE}/">
{hreflang}
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="assets/img/favicon-180.png">
<link rel="stylesheet" href="assets/fonts.css?v={ver('assets/fonts.css')}">
<link rel="stylesheet" href="assets/site.css?v={ver('assets/site.css')}">
<script defer src="assets/visitas.js"></script>
</head>
<body class="root">
<main>
<h1 class="libname">Bibliotheca<br>Religiosa</h1>
<div class="rule"></div>
<ul class="choose">
{rows}
</ul>
</main>
</body>
</html>
''')
    # atajos /opuscula/ etc.: elección de lengua para cada colección
    for c in DATA['collections']:
        rows = '\n'.join(f'<li><a href="../{l}/{c["id"]}/" lang="{l}"><span class="ln">{LNAME[l]}</span></a></li>' for l in LANGS)
        write(f'{c["id"]}/index.html', f'''<!DOCTYPE html>
<html lang="la">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(c['name'])} · Bibliotheca Religiosa</title>
<link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/fonts.css?v={ver('assets/fonts.css')}">
<link rel="stylesheet" href="../assets/site.css?v={ver('assets/site.css')}">
<script defer src="../assets/visitas.js"></script>
</head>
<body class="root">
<main>
{logo_img(c, 1)}
<ul class="choose short">
{rows}
</ul>
</main>
</body>
</html>
''')

# ---------- portada de la biblioteca ----------
def coll_cards(lang, up='', band=False):
    # tarjetas de las series; up='../' desde /{lang}/series/
    cards = []
    for c in (DATA['collections'] if band and not up else opus_colls()):
        books = ''.join(f'''<a class="book-card" href="{up}{('' if has(it, lang) else '../' + fb(it, lang) + '/') + c['id'] + '/' + it['slug'][fb(it, lang)]}/">{cover(it, fb(it, lang), 1 + (1 if up else 0), "thumb")}
<span class="bc-num">{it['num']}</span><span class="bc-title" lang="{fb(it, lang)}">{ti(it['title'][fb(it, lang)])}</span>
<span class="bc-sub">{ti(it['subtitle'][fb(it, lang)]) if has(it, lang) else T['pending'][lang]}</span></a>''' for it in c['items'])
        if c.get('kind') == 'documenta':
            books = ''.join(f'''<a class="book-card" href="{up}{c['id']}/{it['slug'][fb(it, lang)]}/">{cover(it, fb(it, lang), 1 + (1 if up else 0), "thumb")}
<span class="bc-title" lang="{fb(it, lang)}">{ti(it['title'][fb(it, lang)])}</span></a>''' for it in c['items'][:6] if has(it, fb(it, lang)) and has(it, lang)) if any(has(it, lang) for it in c['items']) else ''.join(f'''<a class="book-card" href="{up}{c['id']}/">{cover(it, it['orig'], 1 + (1 if up else 0), "thumb")}
<span class="bc-title" lang="{it['orig']}">{ti(it['title'][it['orig']])}</span></a>''' for it in c['items'][:6])
        cards.append(f'''<section class="coll{' band band-tint' if band else ''}"{accent_style(c.get('color'))}>
<a class="clogo-link" href="{up}{c['id']}/">{logo_img(c, 1 + (1 if up else 0))}</a>
<p class="cdesc">{c['desc'][lang]}</p>
<div class="books">{books}</div>
<p class="center"><a class="button ghost" href="{up}{c['id']}/">{T['see_coll'][lang]}</a></p>
</section>''')
    return ''.join(cards)

def build_home(lang):
    langs = ' '.join(f'<a href="../{l}/" lang="{l}"' + (' aria-current="true"' if l == lang else '') + f'>{LNAME[l]}</a>' for l in LANGS)
    body = f'''<section class="band band-cream hero">
<h1 class="libname">Bibliotheca<br>Religiosa</h1>
<div class="rule"></div>
<p class="tagline">{T['tagline'][lang]}</p>
</section>
<section class="band band-red">
<blockquote class="motto"><p>Instaurare omnia in Christo</p><cite>{T['motto_ref'][lang]}</cite></blockquote>
</section>
<section class="band band-white opus-head">
<h2 class="libname small-name"><a href="series/">Opuscula</a></h2>
<p class="cdesc center-block">{T['opuscula_intro'][lang]}</p>
</section>
{coll_cards(lang, band=True)}
<section class="band band-black">
<p class="biglangs">{langs}</p>
</section>'''
    write(f'{lang}/index.html', page(lang, 1, 'Bibliotheca Religiosa', T['tagline'][lang], body,
                                     {l: f'{l}/' for l in LANGS}, canon=f'{lang}/', cls='home'))

# ---------- página «Opuscula»: todas las series ----------
def build_series(lang):
    body = f'''<section class="band band-white opus-head">
<h1 class="libname small-name">Opuscula</h1>
<p class="cdesc center-block">{T['opuscula_intro'][lang]}</p>
</section>
{coll_cards(lang, '../', band=True)}'''
    write(f'{lang}/series/index.html',
          page(lang, 2, 'Opuscula · Bibliotheca Religiosa', T['opuscula_intro'][lang].replace('<i>', '').replace('</i>', ''), body,
               {l: f'{l}/series/' for l in LANGS}, canon=f'{lang}/series/', cls='home series'))

# ---------- buscador de los Documenta ----------
def search_langs():
    d = os.path.join(ROOT, 'documenta', 'buscar')
    return [l for l in LANGS if os.path.exists(os.path.join(d, f'index-{l}.json'))]

def search_form(lang, action):
    if not search_langs():
        return ''
    return (f'<form class="dsearch" action="{action}" role="search">'
            f'<input type="search" name="q" placeholder="{e(T["search_ph"][lang])}" aria-label="{T["search"][lang]}">'
            f'<button class="button">{T["search_btn"][lang]}</button></form>')

def build_search(lang):
    sl = search_langs()
    docs = [c for c in DATA['collections'] if c.get('kind') == 'documenta']
    if not sl or not docs:
        return
    c = docs[0]
    d = 3
    default = lang if lang in sl else ('es' if 'es' in sl else sl[0])
    opts = ''.join(f'<option value="{l}"' + (' selected' if l == default else '') + f'>{LNAME[l]}</option>' for l in sl)
    body = f'''<div class="chead">
<p class="crumb"><a href="../">{e(c['name'])}</a></p>
<h1 class="libname search-title">{T['search'][lang]}</h1>
<form class="dsearch big" role="search">
<input type="search" name="q" placeholder="{e(T['search_ph'][lang])}" aria-label="{T['search'][lang]}" autofocus>
<select name="l" aria-label="{T['search_lang'][lang]}">{opts}</select>
<button class="button">{T['search_btn'][lang]}</button>
</form>
<p class="small">{T['search_help'][lang]}</p>
</div>
<div class="sresults" aria-live="polite" data-index="{rel(d, 'documenta/buscar/')}" data-root="{rel(d, '')}" data-t='{e(json.dumps(T["search_js"][lang], ensure_ascii=False))}'></div>
<script src="{rel(d, 'assets/buscar.js')}?v={ver('assets/buscar.js')}"></script>'''
    write(f'{lang}/{c["id"]}/buscar/index.html',
          page(lang, d, f'{T["search"][lang]} · {c["name"]}', T['search_help'][lang], body,
               {l: f'{l}/{c["id"]}/buscar/' for l in LANGS}, canon=f'{lang}/{c["id"]}/buscar/', accent=c.get('color')))

# ---------- página de colección ----------
def build_collection(lang, c):
    rows = []
    for it in c['items']:
        if has(it, lang):
            href = it['slug'][lang] + '/'
            links = f'''<a href="{href}">{T['read'][lang]}</a> · <a href="../../{it['pdf'][lang]}" download>PDF</a>'''
            sub = ti(it['subtitle'][lang])
        else:
            o = it['orig']
            href = f"../../{o}/{c['id']}/{it['slug'][o]}/"
            links = T['pending'][lang] + '. ' + T['other'][lang] + ': ' + ' · '.join(
                f'<a href="../../{it["pdf"][l]}" download lang="{l}">{LNAME[l]}</a>' for l in LANGS if has(it, l))
            sub = ti(it['subtitle'][o])
        fl = fb(it, lang)
        rows.append(f'''<li class="entry">
<a href="{href}">{cover(it, fl, 2, 'thumb')}</a>
<div>
{'' if c.get('kind') == 'documenta' else '<p class="num">' + numlabel(c, lang) + ' ' + it['num'] + '</p>'}
<h2 class="ititle" lang="{fl}"><a href="{href}">{ti(it['title'][fl])}</a></h2>
<p class="isub" lang="{fl}">{sub}</p>{('<p class="brev">' + rev_label(it, lang) + '</p>') if isinstance(it.get('revision'), dict) else ''}
<p class="iauth">{e(it['author'][fl] if isinstance(it['author'],dict) else it['author'])}</p>
<p class="ilinks">{links}</p>
</div>
</li>''')
    if c.get('kind') == 'documenta':
        groups = []
        for ty in T['doctypes']:
            rr = [r for r, it in zip(rows, c['items']) if it.get('type') == ty]
            if rr:
                extra = f'<p class="clink"><a class="button ghost" href="cartas-circulares/">{CC["link"][lang]} \u2192</a></p>\n' if ty == 'cartas' and CIRC['govs'] else ''
                groups.append(f'<h2 class="dtype">{T["doctypes"][ty][lang]}</h2>\n' + extra + '<ol class="entries">\n' + ''.join(rr) + '\n</ol>')
        nav = ' · '.join(f'<a href="#t-{ty}">{T["doctypes"][ty][lang]}</a>' for ty in T['doctypes'] if any(it.get('type') == ty for it in c['items']))
        groups = [g.replace('<h2 class="dtype">', f'<h2 class="dtype" id="t-{ty}">', 1) for g, ty in zip(groups, [t for t in T['doctypes'] if any(it.get('type') == t for it in c['items'])])]
        body = f'''<div class="chead">
<h1>{logo_img(c, 2, 'clogo big')}</h1>
<p class="cdesc">{c['desc'][lang]}</p>
{search_form(lang, 'buscar/')}
<p class="dnav">{nav}</p>
</div>
{''.join(groups)}'''
    else:
        body = f'''<div class="chead">
{'' if c.get('kind') == 'libri' else '<p class="crumb"><a href="../series/" title="' + T['all_series'][lang] + '">Opuscula</a></p>'}
<h1>{logo_img(c, 2, 'clogo big')}</h1>
<p class="cdesc">{c['desc'][lang]}</p>
</div>
<ol class="entries">
{''.join(rows)}
</ol>'''
    write(f'{lang}/{c["id"]}/index.html',
          page(lang, 2, f'{c["name"]} · Bibliotheca Religiosa', c['desc'][lang], body,
               {l: f'{l}/{c["id"]}/' for l in LANGS}, canon=f'{lang}/{c["id"]}/', accent=c.get('color')))

# ---------- ficha de un opúsculo ----------

# Nivel de cada entrada del índice de la ficha (1 = subtítulo, con sangría). Maria, 17-12-2026.
TOPW=re.compile(r'^(introducci|introduzion|introduction|einleitung|einführung|conclusi|conclusion|schluss|epílogo|epilogo|épilogue|epilogue|epilog|anexo|annex|anhang|nota$|note$|anmerkung|prólogo|prologo|prologue|prolog|prefacio|prefazione|préface|preface|vorwort|índice|indice|index|siglas|sigle|abbrev|abkürz|conclusiones|apéndice|appendice|appendix|bibliograf)',re.I)
def _plain(s): return re.sub(r'<[^>]+>','',s).strip()
def levels(toc):
    ts=[_plain(t) for n,t in toc]
    nums=[re.match(r'^(\d+)\.\s',t).group(1) for t in ts if re.match(r'^\d+\.\s',t)]
    restart=len(nums)!=len(set(nums))
    out=[];seen=False
    for (n,t),p in zip(toc,ts):
        if n=='sub': out.append(1);continue
        if n: out.append(0);seen=False;continue
        if re.match(r'^([a-z]|[A-Z])[\).]\s',p) and not re.match(r'^[IVX]+\.',p): out.append(1);continue
        if re.match(r'^\d+\.?\s',p): out.append(0);seen=True;continue
        if re.match(r'^(conclu|epílog|epilog|épilog|schluss|nota de actual|exclama|perspectiva|prospettiva|apéndice|appendice|appendix|anhang)',p,re.I): out.append(0);seen=False;continue
        if re.match(r'^(anexo|annex|allegat)',p,re.I): out.append(0);seen=True;continue
        if seen and not restart and not TOPW.match(p): out.append(1);continue
        out.append(0)
    return out

def build_item(lang, c, it):
    if not has(it, lang):
        return
    d = 3
    lab = T.get(it.get('toclabel', 'chapter'), T['chapter'])[lang]
    def nlab(n):  # chino: 第一部分, 第2章
        if lang == 'zh':
            return '第' + {'I': '一', 'II': '二', 'III': '三', 'IV': '四', 'V': '五', 'VI': '六', 'VII': '七', 'VIII': '八', 'IX': '九', 'X': '十'}.get(n, n) + lab
        return lab + ' ' + n
    toc = '\n'.join(
        (f'<li class="sub">{t}</li>' if lv else f'<li><span class="tn">{n if " " in n or n in ("Excursus", "Exkurs", "Екскурс", "Excurso", "استطراد", "附论") else nlab(n)}</span>{t}</li>' if n else f'<li class="plain">{t}</li>')
        for (n, t), lv in zip(it['toc'][lang], levels(it['toc'][lang])))
    others = '\n'.join(
        f'<li><a href="{rel(d, it["pdf"][l])}" download lang="{l}">{LNAME[l]}</a> · '
        f'<a href="{rel(d, item_path(c, it, l))}" lang="{l}"><i>{e(plain(it["title"][l]))}</i></a></li>'
        for l in LANGS if l != lang and has(it, l)) or f'<li class="pend">{T["tr_pending"][lang]}</li>'
    origin = T['orig'][lang] if lang == it['orig'] else T['transl'][lang].get(it['orig'], '')
    about = '\n'.join(f'<p>{p}</p>' for p in it.get('about', {}).get(lang, []))
    # Año de la primera edición del texto y, si es distinto, de esta edición
    yr = it.get('year', {})
    sp = '\u202f' if lang == 'fr' else ''
    years = ''
    first = yr.get('first')
    if isinstance(first, dict):  # texto por lengua
        first = first.get(lang, first.get(it['orig'], ''))
    if first:
        years = f"<br>{T['ed1'][lang]}{sp}: {first}"
        if yr.get('this') and yr['this'] != first:
            years += f" · {T['ed2'][lang]}{sp}: {yr['this']}"
    body = f'''<p class="crumb"><a href="../">{c['name']}</a></p>
<article class="book">
<div class="bcover">{cover(it, lang, d)}</div>
<div class="binfo">
{'' if c.get('kind') == 'documenta' else '<p class="num">' + numlabel(c, lang) + ' ' + it['num'] + '</p>'}
<h1 class="btitle">{ti(it['title'][lang])}</h1>
<p class="bsub">{ti(it['subtitle'][lang])}</p>{('<p class="brev">' + rev_label(it, lang) + '</p>') if it.get('revision') else ''}
<p class="bauth">{e(it['author'].get(lang,it['author'][it['orig']]) if isinstance(it['author'],dict) else it['author'])}</p>{('<p class="bpref">' + e(it['preface'][lang]) + '</p>') if lang in it.get('preface', {}) else ''}
<p class="dl"><a class="button" href="{rel(d, it['pdf'][lang])}" download>{T['download'][lang]}</a>{(' <a class="button ghost" href="hojear/">' + T['browse_doc' if c.get('kind') == 'documenta' else 'browse'][lang] + '</a>') if can_view(c, it, lang) else ''}
<span class="meta">{it['pages'][lang]} {T['pages'][lang]} · {fsize(it['pdf'][lang])}{' · ' + origin if origin else ''}{years}</span></p>{('<p class="firsted">' + (it['firsted'].get(lang, '') if isinstance(it['firsted'], dict) else it['firsted']) + '</p>') if it.get('firsted') and (not isinstance(it['firsted'], dict) or lang in it['firsted']) else ''}
{extra_dl(it, lang, d)}<h2 class="label">{T['other'][lang]}</h2>
<ul class="others">
{others}
</ul>
</div>
</article>
<section class="text">
<h2 class="label">{T['toc'][lang]}</h2>
<ol class="toc">
{toc}
</ol>
<h2 class="label">{T['excerpt_doc' if c.get('kind') == 'documenta' else 'excerpt'][lang]}</h2>
<blockquote class="excerpt"><p>{it['excerpt'][lang]}</p></blockquote>
{('<h2 class="label">' + T['about'][lang] + '</h2>' + chr(10) + '<div class="about">' + chr(10) + about + chr(10) + '</div>') if about else ''}
</section>'''
    title = f'{plain(it["title"][lang])} · {c["name"]}'
    write(item_path(c, it, lang) + 'index.html',
          page(lang, d, title, plain(it['subtitle'][lang]), body,
               item_alts(c, it), ogimg=it['cover'][lang], canon=item_path(c, it, lang), accent=c.get('color'), noindex=bool(it.get('noindex'))))

def extra_dl(it, lang, d):
    # Descarga adicional opcional (p. ej. facsímil de un manuscrito): it['extra'] = {pdf, pages, label{lang}, note{lang}}
    x = it.get('extra')
    if not x: return ''
    lab = x['label'].get(lang, x['label'][it['orig']])
    note = x.get('note', {}).get(lang, '')
    return (f'<p class="dl extra"><a class="button ghost" href="{rel(d, x["pdf"])}" download>{lab}</a>'
            f'<span class="meta">{x["pages"]} {T["pages"][lang]} · {fsize(x["pdf"])}{(" · " + note) if note else ""}</span></p>\n')

def can_view(c, it, lang):
    return lang in (it.get('leaves') or {}) or ((c.get('kind') == 'documenta' or it.get('pdfview')) and lang in it.get('pdf', {}))

def build_viewer(lang, c, it):
    if not can_view(c, it, lang):
        return
    d = 4
    if lang in (it.get('leaves') or {}):
        lv = it['leaves'][lang]
        src = f'data-dir="{rel(d, lv['dir'])}/" data-n="{lv['n']}"'
        n = lv['n']
    else:  # documenta: el visor dibuja las páginas desde el PDF (pdf.js), sin la tapa ni la blanca
        n = max(1, it['pages'][lang] - 2) if isinstance(it.get('pages', {}).get(lang), int) else 1
        src = f'data-pdf="{rel(d, it['pdf'][lang])}" data-skip="2" data-n="{n}" data-lib="{rel(d, 'assets/pdfjs/')}"'
        if it.get('pdfview'): src += f' data-wm="{c.get("color", "#6E1F2B")}"'
    body = f'''<div class="viewer" {src}>
<div class="vbar">
<a class="vback" href="../">{'→' if lang in RTL else '←'} {T['back'][lang]}</a>
<span class="vtitle"><i>{e(plain(it['title'][lang]))}</i></span>
<span class="vzoom"><button class="vzout" aria-label="{T['zout'][lang]}" title="{T['zout'][lang]}">−</button><button class="vzin" aria-label="{T['zin'][lang]}" title="{T['zin'][lang]}">+</button></span>
<span class="vcount" aria-live="polite"></span>
</div>
<div class="stage" oncontextmenu="return false">
<button class="vnav vprev" aria-label="{T['prev'][lang]}">‹</button>
<div class="scroll"><div class="spread"><img class="leaf l" alt=""><img class="leaf r" alt=""></div></div>
<button class="vnav vnext" aria-label="{T['next'][lang]}">›</button>
</div>
<input class="vrange" type="range" min="1" max="{n}" value="1" aria-label="Página">
</div>
<script src="{rel(d, 'assets/hojear.js')}?v={ver('assets/hojear.js')}"></script>'''
    write(item_path(c, it, lang) + 'hojear/index.html',
          page(lang, d, f'{T["browse"][lang]} · {plain(it["title"][lang])}', plain(it['subtitle'][lang]), body,
               item_alts(c, it, 'hojear/'), canon=item_path(c, it, lang) + 'hojear/', accent=c.get('color'), noindex=bool(it.get('noindex'))))

# el índice del buscador se rehace siempre, para que siga a los PDF de los Documenta
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location('search_index', os.path.join(ROOT, '_build', 'search_index.py'))
_si = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_si); _si.main()

# ---------- redirecciones de direcciones antiguas (p. ej. obras pasadas a «Libri», 19-12-2026) ----------
def build_redirects():
    for r in DATA.get('redirects', []):
        for suf in ('', 'hojear/'):
            to = SITE + '/' + r['to'] + suf
            write(r['from'] + suf + 'index.html', f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Bibliotheca Religiosa</title>
<meta http-equiv="refresh" content="0; url={to}">
<link rel="canonical" href="{to}"><meta name="robots" content="noindex">
</head><body><p><a href="{to}">{to}</a></p></body></html>
''')

write('robots.txt', ROBOTS_TXT if OCULTO else 'User-agent: *\nDisallow:\n')
build_root()
build_redirects()
for lang in LANGS:
    build_home(lang)
    build_series(lang)
    build_search(lang)
    build_circulares(lang)
    for c in DATA['collections']:
        build_collection(lang, c)
        for it in c['items']:
            build_item(lang, c, it)
            build_viewer(lang, c, it)
# Marca de agua en los PDF de descarga (Maria, 16-12-2026): idempotente,
# solo marca los PDF nuevos o recompuestos.
try:
    _spec = _ilu.spec_from_file_location('watermark', os.path.join(ROOT, '_build', 'watermark.py'))
    _wm = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_wm)
    _wm.main([])
except ImportError as e:
    print('AVISO: PDF sin marca de agua; instale pikepdf reportlab fonttools brotli:', e)
print('ok')
