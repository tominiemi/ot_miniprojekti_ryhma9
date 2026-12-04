# pylint: disable=invalid-name,consider-using-with
import io
import os
import re
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from robot.api import logger

from ot_miniprojekti_ryhma9.syotto import Syote

# Muokkauksen kysymys on muotoa "title [Clean Code]: "
EDIT_PROMPT = re.compile(r"^(\w+) \[.*\]: $", re.DOTALL)


class AppLibrary:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._tiedosto = Path(self._tmp.name) / "testViitteet.json"
        self._syote = Syote()
        self._inputs = []
        self._optional = {}
        self._edits = {}
        self._queue = []
        self._prompts = []
        self._output = ""

    def input(self, value):
        """Adds an answer for the next prompt the application asks."""
        self._inputs.append(value)

    def input_optional(self, field, value):
        """Sets the answer for an optional field prompt, e.g. volume."""
        self._optional[field] = value

    def input_edit(self, field, value):
        """Sets the new value for one field in an edit; other fields stay unchanged."""
        self._edits[field] = value

    def _fake_input(self, prompt=""):
        self._prompts.append(prompt)
        if "(optional" in prompt:
            field = prompt.split(" (optional")[0]
            return self._optional.get(field, "")
        edit_match = EDIT_PROMPT.match(prompt)
        if edit_match:
            return self._edits.get(edit_match.group(1), "")
        if not self._queue:
            raise AssertionError(
                f"App asked for more input than given. Prompts so far: {self._prompts}"
            )
        return self._queue.pop(0)

    def run_application(self):
        self._queue = [*self._inputs, "exit"]
        self._prompts = []
        puskuri = io.StringIO()
        vanha_hakemisto = os.getcwd()
        os.chdir(self._tmp.name)
        try:
            with patch("builtins.input", self._fake_input), redirect_stdout(puskuri):
                self._syote.kysy_syotetta(self._tiedosto)
        finally:
            os.chdir(vanha_hakemisto)
        logger.info("Prompts:\n" + "\n".join(self._prompts))
        self._output = puskuri.getvalue()
        self._inputs = []
        self._optional = {}
        self._edits = {}

    def output_should_contain(self, value):
        if value not in self._output:
            raise AssertionError(f'Output "{value}" is not in {self._output}')

    def bib_file_should_exist(self):
        if not (Path(self._tmp.name) / "viitteet.bib").exists():
            raise AssertionError("viitteet.bib was not created")

    def get_bib_file(self):
        return (Path(self._tmp.name) / "viitteet.bib").read_text(encoding="utf-8")
