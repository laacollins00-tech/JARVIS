import base64,io,wave,unittest
from unittest.mock import patch
import test_dashboard as fixtures
from jarvis.voice import validate_wav
from jarvis.errors import FoundationError

def clip():
    output=io.BytesIO()
    with wave.open(output,'wb') as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000);wav.writeframes(b'\0'*3200)
    return output.getvalue()

class VoiceTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown
    def test_pcm_validation(self):
        validate_wav(clip())
        for data in [b'bad',clip()[:-2],b'0'*480101]:
            with self.assertRaises(FoundationError):validate_wav(data)
    def test_private_mode_and_audience(self):
        for private,audience in [(True,True),(False,False),(0,True),(False,1)]:
            with self.assertRaises(FoundationError):self.app.voice.process('synthesize','test',private,audience)
    def test_recognition_requires_review_and_cleans_temp(self):
        with patch.object(self.app.voice,'_run',return_value={'text':'test phrase','confidence':.8}):
            r=self.app.voice.process('recognize',base64.b64encode(clip()).decode(),False,True)
        self.assertTrue(r['review_required']);self.assertFalse(r['sent_to_chat'])
        self.assertEqual(list(self.app.voice.root.iterdir()),[])
    def test_failure_cleans_temp(self):
        with patch.object(self.app.voice,'_run',side_effect=FoundationError('voice_engine','unavailable')):
            with self.assertRaises(FoundationError):self.app.voice.process('recognize',base64.b64encode(clip()).decode(),False,True)
        self.assertEqual(list(self.app.voice.root.iterdir()),[])
    def test_revocation_during_recognition(self):
        def process(*args):
            self.app.policy.stop()
            return {'text':'must not return','confidence':.9}
        with patch.object(self.app.voice,'_run',side_effect=process):
            with self.assertRaises(FoundationError):self.app.voice.process('recognize',base64.b64encode(clip()).decode(),False,True)
    def test_cancellation_withholds_result(self):
        with patch.object(self.app.voice,'_run',return_value={'text':'test','confidence':.8}):
            with self.assertRaises(FoundationError):self.app.voice.process('recognize',base64.b64encode(clip()).decode(),False,True,lambda:True)
    def test_speech_authorization_returns_text_without_cloud(self):
        r=self.app.voice.process('synthesize','Local test',False,True)
        self.assertEqual(r['text'],'Local test')
        self.assertEqual(r['engine'],'browser-localService-only')
        self.assertFalse(r['automatic_playback'])
    def test_text_limit(self):
        with self.assertRaises(FoundationError):self.app.voice.process('synthesize','x'*1001,False,True)

if __name__=='__main__':unittest.main()
