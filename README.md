# Twinkly Twinkly Little Star

`ttls` is a small package to help you make async requests to Twinkly LEDs. A command line tool (also called `ttls`) is also included, as well as some examples how to create both loadable movies and realtime sequences.

Written based on the [excellent XLED documentation](https://xled-docs.readthedocs.io/en/latest/) by [@scrool](https://github.com/scrool).

## Music

Lights that follow music can be switched with `Twinkly.music_on()` / `music_off()`, and read with `get_music_enabled()` (`enabled` = the lights follow music, `active` = music is coming in). While following music, the lights report the mode `musicreactive`.

Mood and effect are set on the Twinkly Music dongle, which drives all lights that follow it. Use `TwinklyMusic` with the address of the dongle:

```python
music = TwinklyMusic(host="192.0.2.10")
await music.set_music_mode(mood_index=4, effect_index=-1)  # Chillout, shuffle
```

Moods are listed in `TWINKLY_MUSIC_MOODS`, effect names per mood in `TWINKLY_MUSIC_MOOD_EFFECTS` (by light mapping, `2d` or `linear`). From the command line:

```
ttls --host <dongle> music-mood --mood Chillout --effect 1
ttls --host <lights> music --status
```
