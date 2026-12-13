"""Usage: python make_admin.py you@example.com  (register that email first)."""
import sys
from app.main import create_app

found = create_app().state.make_admin(sys.argv[1].lower())
print("Done" if found else "No such user")
