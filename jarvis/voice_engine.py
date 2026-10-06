"""Isolated local Vosk/Piper process. No microphone or network API is used."""
import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import wave


def verify(root):
    model_root = root / '.runtime' / 'voice-engines'
    if model_root.resolve() != model_root.absolute():
        raise ValueError('Model directory redirected')
    manifest = json.loads((root / 'voice_models.json').read_text(encoding='utf-8'))
    for name, expected in manifest['files'].items():
        path = model_root / name
        if path.resolve() != path.absolute() or not path.resolve().is_relative_to(model_root.resolve()):
            raise ValueError('Model path outside fixed directory')
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Voice model changed')
    return model_root


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['inventory','recognize','synthesize'])
    parser.add_argument('--root',required=True,type=Path)
    parser.add_argument('--input',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    models=verify(args.root)
    if args.action=='inventory':
        result={'recognizer':'Vosk '+version('vosk'), 'synthesizer':'browser localService voice only',
                'language':'en-US', 'models_verified':True, 'network_fallback':False}
    elif args.action=='recognize':
        from vosk import Model, KaldiRecognizer, SetLogLevel
        SetLogLevel(-1)
        model=Model(str(models/'vosk-model-small-en-us-0.15'))
        recognizer=KaldiRecognizer(model,16000)
        recognizer.SetWords(True)
        pieces=[]
        with wave.open(str(args.input),'rb') as audio:
            while data:=audio.readframes(4000):
                if recognizer.AcceptWaveform(data):pieces.append(json.loads(recognizer.Result()))
        pieces.append(json.loads(recognizer.FinalResult()))
        words=[w for piece in pieces for w in piece.get('result',[])]
        result={'text':' '.join(p['text'] for p in pieces if p.get('text')),
                'confidence':sum(w['conf'] for w in words)/len(words) if words else 0}
    else:
        raise ValueError('Speech playback is handled by an explicitly selected local browser voice.')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
