"""WSGI entry point for PythonAnywhere.

In the PythonAnywhere "Web" tab, set the WSGI configuration file to this file.
"""

from app import app as application

if __name__ == "__main__":
    application.run(host="0.0.0.0", port=5000)
