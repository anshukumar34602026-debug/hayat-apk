import urllib.parse
from kivy.app import App
from kivy.clock import mainthread
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.utils import platform

class HayatLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=15, **kwargs)
        self.lbl = Label(text="Hayat Voice Assistant", size_hint_y=None, height=60)
        self.add_widget(self.lbl)

        self.inp = TextInput(hint_text="बोलो या टाइप करो...", size_hint_y=None, height=60)
        self.add_widget(self.inp)

        btn = Button(text="🎙️ बोलकर चलाएं (Mic)", size_hint_y=None, height=80)
        btn.bind(on_press=self.start_voice)
        self.add_widget(btn)

        if platform == "android":
            self.init_voice()

    def init_voice(self):
        try:
            from android.permissions import Permission, request_permissions
            from android import activity
            request_permissions([Permission.RECORD_AUDIO])
            activity.bind(on_activity_result=self.on_result)
        except Exception as e:
            self.lbl.text = str(e)

    def start_voice(self, *args):
        if platform != "android":
            return
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Intent = autoclass("android.content.Intent")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")

            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN")
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Hayat सुन रही है...")
            PythonActivity.mActivity.startActivityForResult(intent, 9001)
        except Exception as e:
            self.lbl.text = "Mic Error: " + str(e)

    @mainthread
    def on_result(self, req_code, res_code, intent):
        if req_code == 9001 and intent:
            from jnius import autoclass
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            res = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            if res and res.size() > 0:
                text = res.get(0)
                self.inp.text = text
                if "youtube" in text.lower() or "open" in text.lower():
                    self.lbl.text = "YouTube खोल रहा हूँ..."
                    self.open_yt(text)

    def open_yt(self, text):
        query = text.lower().replace("hayat", "").replace("youtube", "").replace("open", "").replace("kar do", "").strip()
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query) if query else "https://www.youtube.com"
        if platform == "android":
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            PythonActivity.mActivity.startActivity(intent)

class HayatApp(App):
    def build(self):
        return HayatLayout()

if __name__ == "__main__":
    HayatApp().run()
    
