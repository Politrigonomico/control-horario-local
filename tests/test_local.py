import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from control import abrir_programa, compartir_archivo


class OperacionesLocales(unittest.TestCase):
    def test_copia_y_no_sobrescribe(self):
        with tempfile.TemporaryDirectory() as temp:
            origen, destino = Path(temp, 'origen.txt'), Path(temp, 'destino.txt')
            origen.write_text('prueba', encoding='utf8')
            compartir_archivo(str(origen), str(destino))
            self.assertEqual(destino.read_text(encoding='utf8'), 'prueba')
            with self.assertRaises(FileExistsError):
                compartir_archivo(str(origen), str(destino))

    def test_abre_solo_programa_configurado(self):
        with tempfile.TemporaryDirectory() as temp:
            exe = Path(temp, 'prueba.exe')
            exe.write_bytes(b'')
            config = Path(temp, 'programas.json')
            config.write_text(json.dumps({'prueba': str(exe)}), encoding='utf8')
            with patch('control.subprocess.Popen') as proceso:
                abrir_programa('prueba', str(config))
                proceso.assert_called_once_with([str(exe.resolve())], shell=False, cwd=str(exe.parent.resolve()))
                with self.assertRaises(ValueError):
                    abrir_programa('desconocido', str(config))

    def test_rechaza_ruta_de_red(self):
        with self.assertRaises(ValueError):
            compartir_archivo('//servidor/recurso', '//servidor/otro')
