"""Explicit local WAV recognition/synthesis; never opens a microphone itself."""
import base64
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4
import wave

from .errors import FoundationError
from .policy import check


def validate_wav(data):
    check(type(data) is bytes and 44 <= len(data) <= 480100, 'voice_audio_limit')
    try:
        with wave.open(io.BytesIO(data), 'rb') as audio:
            check(audio.getnchannels() == 1 and audio.getsampwidth() == 2
                  and audio.getframerate() == 16000 and audio.getcomptype() == 'NONE'
                  and 0 < audio.getnframes() <= 240000, 'voice_audio_format')
            check(len(audio.readframes(audio.getnframes())) == audio.getnframes()*2, 'voice_audio_truncated')
    except (wave.Error, EOFError):
        raise FoundationError('voice_audio_format', 'Only 16kHz mono PCM WAV clips up to 15 seconds are supported.')


class Voice:
    def __init__(self, artifacts):
        self.artifacts = artifacts
        self.root = artifacts.project / '.runtime' / 'voice'

    def _run(self, action, input_file=None, output_file=None, cancelled=lambda:False):
        command = [sys.executable, '-m', 'jarvis.voice_engine', action, '--root', str(self.artifacts.project)]
        if input_file:command += ['--input', str(input_file)]
        if output_file:command += ['--output', str(output_file)]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        deadline = time.monotonic() + 25
        try:
            while True:
                if cancelled() or time.monotonic() >= deadline:
                    raise FoundationError('voice_cancelled', 'Voice processing stopped or timed out.')
                try:
                    out, err = process.communicate(timeout=.1)
                    break
                except subprocess.TimeoutExpired:
                    continue
            check(process.returncode == 0 and len(out) < 20000, 'voice_engine_unavailable')
            return json.loads(out.decode('utf-8-sig'))
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def inventory(self):
        try:
            return {'engine': 'Vosk + browser local voices', 'available': True,
                    **self._run('inventory'), 'operator_checks': self.acceptance(),
                    'live_hardware_probe': False}
        except Exception:
            return {'available': False, 'engine': 'Vosk + browser local voices',
                    'operator_checks': self.acceptance(), 'live_hardware_probe': False}

    def acceptance(self):
        try:
            record=json.loads((self.artifacts.project/'.runtime/voice-acceptance.json').read_text(encoding='utf-8'))
            return {k:record[k] for k in ('microphone','audible_reply','stop','private_mode','tab_hide','scope')}
        except (OSError,ValueError,KeyError,TypeError):
            return {'scope':'No operator acceptance recorded for this installation.'}

    def process(self, action, value, private_mode, audience_confirmed, cancelled=lambda:False):
        check(action in {'recognize','synthesize'}, 'voice_action')
        check(private_mode is False and audience_confirmed is True, 'voice_private_mode_or_audience')
        self.artifacts._access()
        if action == 'recognize':
            check(type(value) is str and len(value) <= 640136, 'voice_audio_limit')
            try:data = base64.b64decode(value, validate=True)
            except ValueError:raise FoundationError('voice_audio_format', 'Invalid audio encoding.')
            validate_wav(data)
        else:
            check(type(value) is str and 1 <= len(value) <= 1000
                  and all(ord(c) >= 32 or c in '\r\n\t' for c in value), 'voice_text_limit')
            check(not cancelled(), 'voice_cancelled')
            return {'text':value,'engine':'browser-localService-only','automatic_playback':False}
        self.root.mkdir(parents=True, exist_ok=True)
        check(self.root.resolve() == self.root and not self.root.is_junction(), 'voice_path')
        identity = uuid4().hex
        source = self.root / (identity + ('.wav' if action == 'recognize' else '.txt'))
        output = self.root / (identity + '-output.wav')
        try:
            with source.open('xb') as stream:stream.write(data)
            result = self._run(action, source, output, cancelled)
            self.artifacts._access()
            check(not cancelled(), 'voice_cancelled')
            if action == 'recognize':
                check(type(result.get('text')) is str and len(result['text']) <= 2000
                      and type(result.get('confidence')) in (float,int)
                      and 0 <= result['confidence'] <= 1, 'voice_engine_output')
                return {**result, 'review_required': True, 'sent_to_chat': False,
                        'notice': 'Review the transcript before Send. Recognition is not authorization.'}
        finally:
            # Only the two generated paths in this checked temporary directory.
            for path in (source, output):
                if path.exists():path.unlink()
