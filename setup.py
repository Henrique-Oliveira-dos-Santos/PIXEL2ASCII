from pathlib import Path
from setuptools import Extension, find_packages, setup
from setuptools.command.build_ext import build_ext


class OptionalBuildExt(build_ext):
    """Permite instalar o programa mesmo sem compilador C disponível."""
    def run(self):
        try:
            super().run()
        except Exception as exc:
            print(f"\nAVISO: núcleo C nativo não compilado ({exc}). Usando NumPy/Python.\n")

    def build_extension(self, ext):
        try:
            super().build_extension(ext)
        except Exception as exc:
            print(f"\nAVISO: falha ao compilar {ext.name}: {exc}. Usando alternativa Python.\n")


root = Path(__file__).parent
c_file = root / "pixel2ascii" / "_fastcore.c"
extensions = []
if c_file.exists():
    extensions.append(Extension("pixel2ascii._fastcore", ["pixel2ascii/_fastcore.c"], optional=True))

setup(
    name="pixel2ascii",
    version="1.2.0",
    description="Conversor de imagem, GIF e vídeo para arte ASCII",
    packages=find_packages(),
    ext_modules=extensions,
    cmdclass={"build_ext": OptionalBuildExt},
    python_requires=">=3.10",
    include_package_data=True,
)
