"""Générer le compte rendu avec reportlab (outil de remise, hors image IA)."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                               PageBreak, Image, Preformatted, KeepTogether)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports'
DATA = json.loads((OUT / 'validation.json').read_text())
METRICS = DATA['ai']['metrics']
REPO = 'https://github.com/Alexkode/tp-microservices-docker'
FONTDIR = Path('/System/Library/Fonts/Supplemental')
if (FONTDIR / 'Arial.ttf').exists():
    pdfmetrics.registerFont(TTFont('Body', str(FONTDIR / 'Arial.ttf')))
    pdfmetrics.registerFont(TTFont('BodyBold', str(FONTDIR / 'Arial Bold.ttf')))
    pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold', italic='Body', boldItalic='BodyBold')
    FONT, BOLD = 'Body', 'BodyBold'
else:
    FONT, BOLD = 'Helvetica', 'Helvetica-Bold'
NAVY = colors.HexColor('#15314b')
MONO = 'Courier'
if (FONTDIR / 'Courier New.ttf').exists():
    pdfmetrics.registerFont(TTFont('Mono', str(FONTDIR / 'Courier New.ttf')))
    MONO = 'Mono'
BLUE = colors.HexColor('#137c9c')
PALE = colors.HexColor('#eef5f8')
GREY = colors.HexColor('#596774')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyFR', fontName=FONT, fontSize=10, leading=14, spaceAfter=8, textColor=NAVY))
styles.add(ParagraphStyle(name='TitleFR', fontName=BOLD, fontSize=30, leading=34, spaceAfter=16, textColor=NAVY))
styles.add(ParagraphStyle(name='H1FR', fontName=BOLD, fontSize=20, leading=24, spaceAfter=12, textColor=NAVY))
styles.add(ParagraphStyle(name='H2FR', fontName=BOLD, fontSize=12, leading=16, spaceBefore=9, spaceAfter=6, textColor=BLUE))
styles.add(ParagraphStyle(name='SmallFR', fontName=FONT, fontSize=8.3, leading=11, spaceAfter=6, textColor=GREY))
styles.add(ParagraphStyle(name='CaptionFR', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER, spaceAfter=10, textColor=GREY))
styles.add(ParagraphStyle(name='CodeFR', fontName=MONO, fontSize=7.2, leading=9.7, backColor=PALE, borderPadding=8, spaceAfter=12))
styles.add(ParagraphStyle(name='CellFR', fontName=FONT, fontSize=8.5, leading=11, textColor=NAVY))
styles.add(ParagraphStyle(name='CellHeadFR', fontName=BOLD, fontSize=8.5, leading=11, textColor=colors.white))
story = []


def p(s, style='BodyFR'):
    story.append(Paragraph(s, styles[style]))


def title(k, s):
    p(k.upper(), 'SmallFR')
    p(s, 'H1FR')


def code(s):
    story.append(Preformatted(escape(s.strip()), styles['CodeFR']))


def table(rows, widths):
    cells = [[Paragraph(escape(str(c)), styles['CellHeadFR' if i == 0 else 'CellFR']) for c in row] for i, row in enumerate(rows)]
    t = Table(cells, colWidths=widths, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NAVY), ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, PALE]),
        ('LEFTPADDING', (0,0), (-1,-1), 8), ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LINEBELOW', (0,0), (-1,0), 0.5, NAVY),
    ]))
    story.extend([t, Spacer(1, 10)])


def picture(name, caption, max_h=290):
    img = Image(str(OUT / name))
    ratio = min(475 / img.imageWidth, max_h / img.imageHeight)
    img.drawWidth = img.imageWidth * ratio
    img.drawHeight = img.imageHeight * ratio
    story.extend([img, Spacer(1, 5), Paragraph(caption, styles['CaptionFR'])])


def page():
    story.append(PageBreak())


def diagram():
    d = Drawing(475, 137)
    def box(x,y,w,h,t,sub):
        d.add(Rect(x,y,w,h,rx=5,fillColor=PALE,strokeColor=BLUE,strokeWidth=0.8))
        d.add(String(x+w/2,y+h-18,t,textAnchor='middle',fontName=BOLD,fontSize=10,fillColor=NAVY))
        d.add(String(x+w/2,y+12,sub,textAnchor='middle',fontName=FONT,fontSize=8,fillColor=GREY))
    def arrow(x,y,x2,y2):
        d.add(Line(x,y,x2,y2,strokeColor=BLUE,strokeWidth=1.2))
        d.add(Polygon([x2,y2,x2-6,y2+3,x2-6,y2-3],fillColor=BLUE,strokeColor=BLUE))
    box(0,78,120,50,'Navigateur','127.0.0.1:8082 / 8083')
    box(177,78,120,50,'WordPress','Apache + PHP :80')
    box(355,78,120,50,'MySQL 5.7','DNS mysql :3306')
    arrow(120,103,177,103); arrow(297,103,355,103)
    box(0,5,120,50,'Éditeur local','workspace/')
    box(177,5,120,50,'Conteneur IA','Jupyter + noyau Python')
    box(355,5,120,50,'Production','Même image + train.py')
    arrow(120,30,177,30); arrow(297,30,355,30)
    return d


# Page 1
p('CY TECH · ING3-HPDA · CLOUD FOR DATA ANALYTICS', 'SmallFR')
story.append(Spacer(1, 22))
p('Microservices<br/>avec Docker', 'TitleFR')
p('Compte rendu technique · 29 novembre 2026', 'H2FR')
p('Réseaux, volumes, orchestration et environnement de développement IA. Réalisation des exercices 2.1, 2.2 et 3, avec le bonus Docker Model Runner.')
story.append(Spacer(1, 13))
story.append(diagram())
story.append(Spacer(1, 15))
table([
    ['Partie', 'Réalisation', 'Résultat vérifié'],
    ['2.1 · Dockerfiles', 'MySQL 5.7 + WordPress, docker run', 'SQL, HTTP, réseau et persistance'],
    ['2.2 · Compose', 'Deux services et deux volumes nommés', 'Démarrage ordonné et recréation'],
    ['3 · Stack IA', 'JupyterLab, PyTorch, TensorFlow, sklearn', 'Notebook exécuté et modèles validés'],
    ['3 · Production', 'Code embarqué, même image que le dev', 'Code de sortie 0, résultats conservés'],
    ['4 · Bonus', 'SmolLM2 via Docker Model Runner', 'Inférence locale réellement exécutée'],
], [85, 207, 183])
p('Livrables', 'H2FR')
p('Le dépôt contient les trois Dockerfiles, les fichiers Compose, les scripts, le notebook exécuté, les métriques et les captures. Les mots de passe locaux et les données des volumes sont exclus de Git.')
p(f'Dépôt privé : <link href="{REPO}" color="#137c9c">{REPO}</link>', 'SmallFR')
p(f'Environnement mesuré : macOS ARM64 ; Docker Engine {DATA["docker"]} ; Python Linux {METRICS["python"]} / {METRICS["architecture"]}. Les résultats ne sont pas extrapolés à un cluster GPU.', 'SmallFR')

# Page 2
page(); title('Exercice 2.1', 'Relier WordPress et MySQL')
p('Un Dockerfile est fourni par image. La base imposée par le sujet est <b>mysql:5.7</b>. Le second Dockerfile part de <b>wordpress:6.8.3-php8.3-apache</b>. Les références de base sont fixées par digest. MySQL utilise linux/amd64 sur ce poste ARM64.')
code('''python3 scripts/setup.py
bash scripts/manual.sh up
# Le script effectue notamment :
docker build --platform linux/amd64 -t tp-ms-mysql:5.7 wordpress/mysql
docker build -t tp-ms-wordpress:6.8.3 wordpress/wordpress
docker network create tp-ms-manual
# Deux volumes, puis MySQL, attente SQL, puis WordPress.
docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' \\
  tp-ms-manual-wordpress''')
p('Les commandes <b>docker run</b> complètes se trouvent dans <b>scripts/manual.sh</b> : alias <b>mysql</b>, variables d’identification, volumes et publication de <b>127.0.0.1:8082:80</b>. Le contrôle MySQL exécute SELECT 1 avec l’utilisateur WordPress ; le contrôle PHP vérifie aussi la liaison applicative à la base.')
picture('wordpress-manual.png', 'Figure 1 · Formulaire d’installation servi par le montage manuel, port 8082. Aucun compte administrateur n’a été créé.', 285)
p('Le navigateur atteint le port publié sur le poste. L’IP interne obtenue avec docker inspect appartient au réseau de la VM Docker Desktop ; le nom DNS mysql sert à la communication entre conteneurs. [1]', 'SmallFR')

# Page 3
page(); title('Exercice 2.2', 'Orchestrer la même application')
p('Le fichier <b>wordpress/docker-compose.yml</b> regroupe les services, le réseau backend et les volumes. Cet extrait montre les deux points essentiels : attendre une base prête et conserver ses données.')
code('''services:
  mysql:
    platform: linux/amd64
    build: ./mysql
    volumes:
      - mysql-data:/var/lib/mysql
    networks: [backend]
  wordpress:
    build: ./wordpress
    depends_on:
      mysql:
        condition: service_healthy
    ports:
      - "127.0.0.1:${WORDPRESS_PORT:-8083}:80"
    volumes:
      - wordpress-data:/var/www/html
    networks: [backend]''')
code('''docker compose --env-file .env -f wordpress/docker-compose.yml \\
  up -d --build --wait
# Le fichier complet fournit aussi les variables, réseaux et volumes.''')
picture('wordpress-compose.png', 'Figure 2 · La variante Compose expose le même formulaire sur le port 8083.', 205)
p('La condition service_healthy attend le contrôle SQL défini dans l’image MySQL. Les volumes /var/lib/mysql et /var/www/html sont indépendants de la durée de vie des conteneurs. Le test a recréé les deux conteneurs sans supprimer ces volumes. [2, 3]', 'SmallFR')

# Page 4
page(); title('Exercice 3 · Prérequis', 'Une pile IA locale et isolée')
p('Le second PDF fourni présente les versions ci-dessous comme une suggestion d’environnement. Le TP autorise le choix des outils. La pile réalisée inclut tous les outils cités, avec des versions plus récentes, testées sur Linux ARM64.')
table([
    ['Outil', 'Suggestion du PDF', 'Version de la pile testée'],
    ['Python', '3.7', METRICS['python']],
    ['PyTorch', '1.12', METRICS['versions']['torch']],
    ['ipykernel', '6.16.2', '6.30.1'],
    ['TensorFlow', '2.11.0', METRICS['versions']['tensorflow']],
    ['pandas', '1.3.5', METRICS['versions']['pandas']],
    ['scikit-learn', '1.0.2', METRICS['versions']['scikit-learn']],
    ['Jupyter', 'Méta-paquet 1.0.0', 'JupyterLab 4.4.10 ; Server 2.21.1'],
], [125, 135, 215])
p('Choix de construction', 'H2FR')
p('Le Dockerfile part de python:3.11-slim-bookworm sur Docker Hub. Il installe les bibliothèques, Git, un compilateur et ipykernel. Les versions directes sont fixées dans ai/requirements.txt ; PyTorch provient de son dépôt de roues CPU. Le noyau « Python (AI4Industry) » est enregistré pendant la construction.')
p('L’utilisateur student exécute Jupyter sans droits root. Le conteneur isole les paquets du Python du poste, conformément à l’objectif d’isolation du PDF. Le jeton vient du fichier .env généré localement. Le serveur n’est publié que sur l’interface locale.')
p('Compatibilité et portée', 'H2FR')
p('Python 3.7 n’est plus maintenu depuis juin 2023. [4] Le choix de Python 3.11 évite de reconstruire une ancienne pile pour ce poste. Ce livrable ne reproduit donc pas à l’identique l’environnement historique recommandé.')
p('La pile est validée sur CPU. Aucun accès à PlaFRIM, tutoriel individuel ni exécution GPU n’est attesté ici. Le document install_plafrim.md cité dans les prérequis n’a pas été fourni. Une adaptation au cluster exige ses instructions, un compte et une validation sur ses ressources.')
p('Les paquets apt et les dépendances transitives ne sont pas tous verrouillés. Le relevé pip freeze livré décrit l’environnement réellement exécuté ; il ne garantit pas un build identique octet par octet sur toutes les architectures.', 'SmallFR')

# Page 5
page(); title('Exercice 3 · Modèles', 'Tester du code réellement entraîné')
p('Le code est écrit sur le poste dans <b>workspace/train.py</b>. Le bind mount ./workspace:/workspace le rend immédiatement visible dans le conteneur. Le test a prouvé les deux sens du partage : création d’un fichier sur le poste, lecture dans Docker, modification dans Docker puis lecture sur le poste.')
code('''docker compose up -d --build --wait
docker compose exec ai-lab python train.py
python3 scripts/lab_url.py''')
p('Le script utilise Iris, inclus dans scikit-learn. Une forêt aléatoire est entraînée sur 75 % des données, puis évaluée sur 38 observations distinctes avec découpage stratifié et graine fixe. Le modèle sauvegardé est rechargé et ses prédictions sont comparées.')
p('PyTorch et TensorFlow entraînent ensuite chacun une régression sur y = 3x + 2, avec 250 mises à jour par descente de gradient. Les paramètres appris sont sauvegardés. La prédiction attendue pour x = 2 vaut 8.')
table([
    ['Vérification', 'Mesure en développement', 'Critère'],
    ['Iris / RandomForest', f'{METRICS["iris_test_accuracy"]*100:.2f} % (35 / 38)', 'Exactitude ≥ 90 %'],
    ['PyTorch / x = 2', f'{METRICS["torch_prediction_x2"]:.8f}', 'Écart à 8 ≤ 0,05'],
    ['TensorFlow / x = 2', f'{METRICS["tensorflow_prediction_x2"]:.8f}', 'Écart à 8 ≤ 0,05'],
], [155, 190, 130])
picture('iris.png', 'Figure 3 · Visualisation du jeu Iris, générée par le programme dans le conteneur.', 215)
p('Sorties : iris-model.joblib, torch-linear.pt, tensorflow-linear.npz, metrics.json et iris.png. Elles sont écrites dans workspace/artifacts/ en développement.', 'SmallFR')

# Page 6
page(); title('Exercice 3 · Usage', 'Du notebook à l’image de production')
picture('jupyter-notebook.png', 'Figure 4 · Notebook ouvert dans JupyterLab après exécution avec le noyau du conteneur.', 340)
p('Le notebook livré contient quatre cellules de code exécutées sans erreur. Il affiche les versions, lance l’entraînement, présente les métriques et le graphique. L’authentification Jupyter et l’accès au fichier train.py via l’API ont également été vérifiés.')
p('Développement dans VS Code', 'H2FR')
p('La configuration Dev Containers rejoint le service ai-lab. Les extensions Python, Jupyter et debugpy sont déclarées ; workspace/.vscode/launch.json fournit un lancement de train.py. Cette configuration est fournie, mais les clics dans VS Code n’ont pas été testés.')
p('Production : réutiliser exactement l’image construite', 'H2FR')
code('''docker compose build ai-lab
docker compose -f docker-compose.prod.yml up --no-build \\
  --abort-on-container-exit --exit-code-from trainer''')
p('Le code train.py est incorporé à l’image par COPY. Le service trainer réutilise cette image sans reconstruire, sans monter les sources du poste et sans lancer Jupyter. Le volume nommé artifacts conserve les modèles et les métriques sous /artifacts. Le test compare les identifiants d’image : ils sont identiques entre développement et production.')
p('L’exécution de production s’est terminée avec le code 0 et les mêmes critères de validation satisfaits. Les fichiers metrics-development.json et metrics-production.json livrent les mesures complètes.', 'SmallFR')

# Page 7
page(); title('Vérification et bonus', 'Des preuves reproductibles')
code('python3 scripts/verify.py --persistence --bonus')
table([
    ['Test d’intégration', 'Résultat'],
    ['Configuration des trois fichiers Compose', 'Valide'],
    ['MySQL 5.7 + requête via WordPress, deux montages', 'Réussi'],
    ['Formulaire d’installation HTTP, ports 8082 et 8083', 'HTTP 200, champ de titre présent'],
    ['Conteneurs supprimés puis recréés, deux montages', 'Nouveaux identifiants de conteneurs'],
    ['Ligne SQL et fichier WordPress après recréation', 'Conservés dans chaque montage'],
    ['Partage des sources hôte / conteneur', 'Lecture et écriture dans les deux sens'],
    ['pip check et notebook ipykernel', 'Aucun conflit ; 4 cellules exécutées'],
    ['Entraînement développement et production', 'Seuils atteints ; production exit 0'],
    ['Image dev / production et sources', 'Même image ; aucun bind mount en production'],
    ['Docker Model Runner', 'Réponse locale non vide'],
], [320, 155])
p('Bonus 4 · Docker Model Runner', 'H2FR')
code('''docker model version
docker model pull ai/smollm2:360M-Q4_K_M
docker model run ai/smollm2:360M-Q4_K_M \\
  'Explain in one sentence what a Docker container is.' ''')
p('Le moteur local a exécuté SmolLM2, un petit modèle quantifié. La commande ne nécessite pas de clé d’API externe. La version du moteur et la réponse brute sont conservées dans bonus-dmr.txt. La procédure suit le guide officiel Docker. [5]')
p('<b>Réponse effectivement obtenue :</b> ' + escape(DATA['bonus']['response']), 'SmallFR')
p('Ce résultat démontre le fonctionnement de l’inférence locale. La formulation du modèle peut être approximative et n’est pas utilisée comme définition de référence.', 'SmallFR')

# Page 8
page(); title('Remise', 'Cloner et reconstruire le projet')
p(f'<link href="{REPO}" color="#137c9c">{REPO}</link><br/>Dépôt GitHub privé ; l’accès doit être accordé à la personne chargée de la correction.')
code('''git clone https://github.com/Alexkode/tp-microservices-docker.git
cd tp-microservices-docker
python3 scripts/setup.py
docker compose up -d --build --wait
python3 scripts/lab_url.py
# Les deux parties WordPress :
bash scripts/manual.sh up
docker compose --env-file .env -f wordpress/docker-compose.yml \\
  up -d --build --wait''')
clone_file = OUT / 'reproduction.json'
if clone_file.exists():
    clone = json.loads(clone_file.read_text())
    p('Vérification depuis un clone Git propre', 'H2FR')
    p('Un clone séparé du dépôt distant a été utilisé pour construire et démarrer la pile IA sous un autre nom de projet et sur le port 8890. Le serveur est devenu healthy, son API a répondu HTTP 200, et train.py était accessible après authentification. Les entraînements ont atteint les mêmes résultats. Les conteneurs temporaires ont ensuite été retirés. La preuve complète est dans reproduction.json.')
else:
    p('La reconstruction du projet est vérifiée par les scripts de construction et les tests d’intégration. La procédure de clone est fournie pour une personne disposant d’un accès au dépôt.')
p('Organisation des livrables', 'H2FR')
code('''wordpress/              Deux Dockerfiles et Compose WordPress/MySQL
ai/                     Dockerfile IA, paquets et configuration Jupyter
workspace/              Programme, notebook exécuté et débogage VS Code
.devcontainer/          Environnement VS Code
scripts/                Initialisation, démarrage, validation et bonus
reports/                Compte rendu, captures et résultats sans secrets
README.md               Commandes détaillées et limites''')
p('Arrêt et conservation', 'H2FR')
p('scripts/manual.sh down et docker compose down retirent les conteneurs en préservant les volumes. Les commandes du TP n’utilisent pas down -v. Les identifiants générés sont stockés uniquement dans .env, exclu du dépôt et de l’archive. Changer .env ne change pas automatiquement les utilisateurs d’une base déjà initialisée.')
p('Références', 'H2FR')
for n, label, url in [
    (1, 'Docker Desktop : réseau', 'https://docs.docker.com/desktop/features/networking/'),
    (2, 'Compose : ordre de démarrage', 'https://docs.docker.com/compose/how-tos/startup-order/'),
    (3, 'Docker : volumes', 'https://docs.docker.com/engine/storage/volumes/'),
    (4, 'Python : versions et fin de support', 'https://devguide.python.org/versions/'),
    (5, 'Docker Model Runner : démarrage', 'https://docs.docker.com/ai/model-runner/get-started/'),
    (6, 'Jupyter Server : API REST', 'https://jupyter-server.readthedocs.io/en/latest/developers/rest-api.html'),
]:
    p(f'[{n}] <link href="{url}" color="#137c9c">{label}</link>', 'SmallFR')
p('Sujets fournis : TP_MicroservicesDocker.pdf (3 pages) ; ai4industry-prerequis-informatiques.pdf (1 page). Ils ont été lus intégralement et ne sont pas republiés dans le dépôt.', 'SmallFR')


def decorate(canvas, doc):
    canvas.saveState()
    width, height = doc.pagesize
    canvas.setStrokeColor(colors.HexColor('#d5e2e9'))
    canvas.line(20*mm, height-15*mm, width-20*mm, height-15*mm)
    canvas.setFont(FONT, 8)
    canvas.setFillColor(GREY)
    canvas.drawString(20*mm, height-11*mm, 'TP MICROSERVICES AVEC DOCKER · 2026-2027')
    canvas.line(20*mm, 16*mm, width-20*mm, 16*mm)
    canvas.drawString(20*mm, 11*mm, 'Compte rendu · vérifications du 29 novembre 2026')
    canvas.drawRightString(width-20*mm, 11*mm, str(doc.page))
    canvas.restoreState()

pdf = OUT / 'Compte_rendu_TP_Microservices_Docker.pdf'
doc = SimpleDocTemplate(str(pdf), pagesize=(210*mm,297*mm), rightMargin=20*mm,
                        leftMargin=20*mm, topMargin=23*mm, bottomMargin=23*mm,
                        title='TP Microservices avec Docker - Compte rendu', author='Alexkode')
doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
print(pdf)
