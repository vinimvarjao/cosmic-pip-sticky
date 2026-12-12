import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parent.parent / "cosmic-pip-sticky.py"
spec = importlib.util.spec_from_file_location("pip", path)
pip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pip)


class MatchTest(unittest.TestCase):
    def test_video(self):
        for title in ("Picture-in-picture", "Picture in picture", "Picture-in-Picture"):
            self.assertEqual(pip.pip_kind(title, ""), "video")

    def test_meet(self):
        self.assertEqual(pip.pip_kind("Meet: abc-defg-hij", "google-chrome"), "meet")
        self.assertEqual(pip.pip_kind("Meet - Weekly sync", "google-chrome"), "meet")

    def test_regular_windows_are_left_alone(self):
        for title in ("Meet: abc-defg-hij - Google Chrome", "Meet - Google Chrome",
                      "Google Meet - Google Chrome", "Picture-in-picture - Google Search - Google Chrome"):
            self.assertIsNone(pip.pip_kind(title, "google-chrome"))
        self.assertIsNone(pip.pip_kind("Meet: notes", "org.gnome.TextEditor"))


if __name__ == "__main__":
    unittest.main()
