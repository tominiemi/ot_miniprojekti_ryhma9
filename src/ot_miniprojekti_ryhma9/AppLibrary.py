# pylint: disable=invalid-name,consider-using-with
import io
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from robot.api import logger

from ot_miniprojekti_ryhma9.syotto import Syote


class AppLibrary:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._tiedosto = Path(self._tmp.name) / "testViitteet.json"
        self._syote = Syote()
        self._inputs = []
        self._queue = []
        self._prompts = []
        self._output = ""

    def input(self, value):
        self._inputs.append(value)

    def _fake_input(self, prompt=""):
        self._prompts.append(prompt)
        if "(optional" in prompt:
            return ""
        if not self._queue:
            raise AssertionError(
                f"App asked for more input than given. Prompts so far: {self._prompts}"
            )
        return self._queue.pop(0)

    def run_application(self):
        self._queue = [*self._inputs, "exit", "n"]
        self._prompts = []
        puskuri = io.StringIO()
        with patch("builtins.input", self._fake_input), redirect_stdout(puskuri):
            self._syote.kysy_syotetta(self._tiedosto)
        logger.info("Prompts:\n" + "\n".join(self._prompts))
        self._output = puskuri.getvalue()
        self._inputs = []

    def output_should_contain(self, value):
        if value not in self._output:
            raise AssertionError(f'Output "{value}" is not in {self._output}')