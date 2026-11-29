import unittest
from typing import Any

from ttls.client import (
    TWINKLY_MODES,
    TWINKLY_MUSIC_MOOD_EFFECTS,
    TWINKLY_MUSIC_MOODS,
    TWINKLY_RETURN_CODE,
    TWINKLY_RETURN_CODE_OK,
    Twinkly,
    TwinklyError,
    TwinklyMusic,
)

OK = {TWINKLY_RETURN_CODE: TWINKLY_RETURN_CODE_OK}


class RecordingMixin:
    """Record requests instead of sending them."""

    def __init__(self, *args, responses: dict[str, Any] | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self._api_version = 1
        self.requests: list[tuple[str, str, Any]] = []
        self.responses = responses or {}

    async def _get(self, endpoint: str, **kwargs) -> Any:
        self.requests.append(("GET", endpoint, None))
        return self.responses.get(endpoint, OK)

    async def _post(self, endpoint: str, **kwargs) -> Any:
        self.requests.append(("POST", endpoint, kwargs.get("json")))
        return OK


class TwinklyRecorder(RecordingMixin, Twinkly):
    pass


class TwinklyMusicRecorder(RecordingMixin, TwinklyMusic):
    pass


class TestTwinklyMusicLights(unittest.IsolatedAsyncioTestCase):
    async def test_music_enabled(self):
        enabled = {"enabled": 1, "active": 0, "mode": "auto", **OK}
        client = TwinklyRecorder(host="192.0.2.1", responses={"music/enabled": enabled})
        self.assertEqual(await client.get_music_enabled(), enabled)
        await client.music_off()
        self.assertEqual(client.requests, [("GET", "music/enabled", None), ("POST", "music/enabled", {"enabled": 0})])

    async def test_current_music_effect(self):
        effect = {"effectsuperset_name": "2d", "mood": "pop", "mood_index": 5, "effect_idx": -1, **OK}
        client = TwinklyRecorder(host="192.0.2.1", responses={"music/effects/current": effect})
        self.assertEqual((await client.get_current_music_effect())["mood"], "pop")

    def test_musicreactive_mode(self):
        self.assertIn("musicreactive", TWINKLY_MODES)
        client = Twinkly(host="192.0.2.1")
        client.default_mode = "musicreactive"
        self.assertEqual(client.default_mode, "musicreactive")


class TestTwinklyMusicDongle(unittest.IsolatedAsyncioTestCase):
    def test_base(self):
        client = TwinklyMusic(host="192.0.2.1")
        client._api_version = 1
        self.assertEqual(client.base, "http://192.0.2.1/xmusic/v1")

    async def test_set_music_mode(self):
        client = TwinklyMusicRecorder(host="192.0.2.1")
        await client.set_music_mode(4, 1)
        await client.set_music_mode(5)
        self.assertEqual(
            client.requests,
            [
                ("POST", "music/mode", {"mode": "v2", "config": {"mood_index": 4, "effect_index": 1}}),
                ("POST", "music/mode", {"mode": "v2", "config": {"mood_index": 5, "effect_index": -1}}),
            ],
        )
        with self.assertRaises(ValueError):
            await client.set_music_mode(len(TWINKLY_MUSIC_MOODS))
        with self.assertRaises(ValueError):
            await client.set_music_mode(0, -2)
        with self.assertRaises(ValueError):
            await client.set_music_mode(2, 4)  # Ambient has 4 effects

    async def test_set_music_mode_error(self):
        client = TwinklyMusicRecorder(host="192.0.2.1")

        async def fail(endpoint: str, **kwargs) -> Any:
            return {TWINKLY_RETURN_CODE: TWINKLY_RETURN_CODE_OK + 1}

        client._post = fail
        with self.assertRaises(TwinklyError):
            await client.set_music_mode(4)

    async def test_get_music_mode(self):
        mode = {"mode": "v2", "config": {"mood_index": 5, "effect_index": -1}, **OK}
        client = TwinklyMusicRecorder(host="192.0.2.1", responses={"music/mode": mode})
        self.assertEqual((await client.get_music_mode())["config"]["mood_index"], 5)

    async def test_interview_only_reads_details(self):
        details = {"product_code": "TMD01USB", **OK}
        client = TwinklyMusicRecorder(host="192.0.2.1", responses={"gestalt": details})
        await client.interview()
        self.assertEqual(client.requests, [("GET", "gestalt", None)])
        self.assertEqual(client._details["product_code"], "TMD01USB")

    def test_effect_tables(self):
        for layout in ("2d", "linear"):
            self.assertEqual(list(TWINKLY_MUSIC_MOOD_EFFECTS[layout]), TWINKLY_MUSIC_MOODS)
