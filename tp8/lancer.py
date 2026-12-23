"""Exécute le pipeline en local, sans cluster.

Usage : python lancer.py [seuil] [--cache]
L'écran montre l'essentiel ; le journal complet est dans journal.txt.
"""
import re
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

UTILE = re.compile(r"avis, test|F1|promu|finished with|Skipping|Durée|Error|Traceback")


class Filtre:
    """Écrit tout dans journal.txt et n'affiche que les lignes utiles."""

    def __init__(self, ecran, journal):
        self.ecran, self.journal = ecran, journal

    def write(self, texte):
        self.journal.write(texte)
        for ligne in texte.splitlines():
            if UTILE.search(ligne):
                self.ecran.write(ligne.strip() + "\n")
        return len(texte)

    def flush(self):
        self.ecran.flush()
        self.journal.flush()


journal = open("journal.txt", "w", encoding="utf-8")
sys.stdout = Filtre(sys.stdout, journal)
sys.stderr = Filtre(sys.stderr, journal)

from kfp import local  # noqa: E402  (après la mise en place du filtre)

from pipeline import pipeline_sentiment  # noqa: E402

# Le lanceur KFP utilise normalement sh pour installer KFP et exécuter le
# composant. Sous Windows, KFP est déjà installé dans cet environnement.
# On appelle directement son exécuteur Python avec le même code et les mêmes
# arguments, tout en conservant l'orchestration et le cache de KFP.
if os.name == "nt":
    from kfp.local import subprocess_task_handler  # noqa: E402

    def executer_composant_windows(full_command, env_vars=None):
        index = full_command.index("--executor_input")
        code = full_command[index - 1]
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "ephemeral_component.py")
            with open(chemin, "w", encoding="utf-8") as fichier:
                fichier.write(code)
            environnement = {**os.environ, **(env_vars or {}), "_KFP_RUNTIME": "true"}
            processus = subprocess.run(
                [sys.executable, "-m", "kfp.dsl.executor_main",
                 "--component_module_path", chemin, *full_command[index:]],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", env=environnement,
            )
            print(processus.stdout, end="")
            return processus.returncode

    subprocess_task_handler.run_local_subprocess = executer_composant_windows

options = [a for a in sys.argv[1:] if a != "--cache"]
seuil = float(options[0]) if options else 0.80
cache = "--cache" in sys.argv

local.init(runner=local.SubprocessRunner(use_venv=False), enable_caching=cache)
debut = time.perf_counter()
if os.name == "nt":
    pipeline_sentiment(source=str(Path(__file__).resolve().parent / "data" / "demo_reviews.csv"), seuil=seuil)
else:
    pipeline_sentiment(seuil=seuil)
print(f"Durée : {time.perf_counter() - debut:.1f} s (seuil {seuil}, cache {'actif' if cache else 'inactif'})")
