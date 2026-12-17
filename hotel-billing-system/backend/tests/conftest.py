import os
import tempfile

# Importing main.py creates an app; point it away from the real database.
os.environ["BILLING_DB"] = os.path.join(tempfile.mkdtemp(), "import.db")
