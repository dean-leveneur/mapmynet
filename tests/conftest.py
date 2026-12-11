"""Configuration pytest pour mapmynet.

Insère la racine du dépôt dans sys.path pour pouvoir importer algo.modele.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
