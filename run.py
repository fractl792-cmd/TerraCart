import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.join(ROOT, "terraCart_ecommerce", "terraCart_ecommerce")

if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

os.chdir(APP_ROOT)

from main import TerraCartApp

if __name__ == "__main__":
    app = TerraCartApp()
    app.mainloop()
