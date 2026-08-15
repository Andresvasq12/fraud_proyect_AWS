from pathlib import Path
from setuptools import find_packages, setup

# Nombre del paquete
PACKAGE_NAME = "fraud_model"
ROOT_DIR = Path(__file__).resolve().parent
PACKAGE_DIR = ROOT_DIR / PACKAGE_NAME

# Cargar la versión dinámicamente desde el archivo VERSION dentro del paquete
with open(PACKAGE_DIR / "VERSION", "r", encoding="utf-8") as version_file:
    _version = version_file.read().strip()

# Cargar las dependencias del requirements.txt
def list_reqs(fname="requirements.txt"):
    req_file = ROOT_DIR / fname
    if req_file.exists():
        with open(req_file, "r", encoding="utf-8") as f:
            return f.read().splitlines()
    return []

setup(
    name=PACKAGE_NAME,
    version=_version,
    description="Paquete ejecutable de ML para detección de fraude",
    long_description="Pipeline de preprocesamiento, modelado e inferencia empaquetado para producción.",
    long_description_content_type="text/markdown",
    author="Jordán Vásquez",
    python_requires=">=3.10",
    packages=find_packages(exclude=["tests"]),
    package_data={PACKAGE_NAME: ["VERSION", "config.yml", "trained_models/*.pkl"]},
    install_requires=list_reqs("requirements.txt"),
    extras_require={
        "test": list_reqs("requirements_test.txt"),
    },
    include_package_data=True,
    license="MIT",
    classifiers=[
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: Implementation :: CPython",
    ],
)