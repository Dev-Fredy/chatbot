from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout as ChatLayout
from kivy.graphics import Color, Rectangle
import datetime
import spacy
from faq import faqs


nlp = spacy.load("en_core_web_sm")



def get_response(user_input):
    user_doc = nlp(user_input.lower())
    user_lemmas = set([token.lemma_ for token in user_doc if not token.is_stop and not token.is_punct])

    best_match = None
    best_similarity = 0.0
    threshold = 0.5

    for key, response in faqs.items():
        
        key_doc = nlp(key)
        key_lemmas = set([token.lemma_ for token in key_doc if not token.is_stop and not token.is_punct])

        
        vector_sim = user_doc.similarity(key_doc) if user_doc.vector_norm and key_doc.vector_norm else 0.0

        
        lemma_overlap = len(user_lemmas.intersection(key_lemmas)) / len(user_lemmas.union(key_lemmas)) if user_lemmas.union(key_lemmas) else 0.0

        
        combined_sim = 0.7 * vector_sim + 0.3 * lemma_overlap

        if combined_sim > best_similarity:
            best_similarity = combined_sim
            best_match = response

    if best_similarity >= threshold:
        return best_match
    elif best_similarity >= 0.4: 
        return f"I'm not entirely sure, but this might help: {best_match}. For more details, contact the university."
    else:
        return "I'm sorry, I don't have information on that. Please contact the university directly or ask me about the location, admission..."

class ChatBubble(BoxLayout):
    def __init__(self, text, is_user=False, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.padding = [dp(10), dp(5)]
        self.spacing = dp(5)

        
        timestamp = datetime.datetime.now().strftime("%H:%M")
        timestamp_label = Label(
            text=timestamp,
            size_hint_y=None,
            height=dp(20),
            font_size=dp(12),
            color=(0.5, 0.5, 0.5, 1),
            halign='right' if is_user else 'left'
        )

        
        bubble_layout = BoxLayout(orientation='horizontal', size_hint_y=None)
        with bubble_layout.canvas.before:
            Color(0.8, 0.9, 1, 1) if is_user else Color(0.1, 0.5, 0.8, 1)  
            self.rect = Rectangle(size=bubble_layout.size, pos=bubble_layout.pos)

        bubble_layout.bind(size=self._update_rect, pos=self._update_rect)

        label = Label(
            text=text,
            size_hint=(0.9, None),
            halign='left' if is_user else 'right',
            valign='top',
            text_size=(Window.width * 0.7, None),
            color=(0, 0, 0, 1) if is_user else (1, 1, 1, 1),
            font_size=dp(16)
        )
        label.bind(size=label.setter('text_size'))
        label.bind(texture_size=lambda instance, value: self._adjust_height())

        bubble_layout.add_widget(label)

        self.add_widget(timestamp_label)
        self.add_widget(bubble_layout)


        self._adjust_height()

    def _adjust_height(self):
        if len(self.children) >= 2:
            bubble_layout = self.children[0]  
            label = bubble_layout.children[0]
            bubble_layout.height = label.texture_size[1] + dp(20)
            
            self.height = dp(25) + bubble_layout.height

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

class UOKChatbot(App):
    def build(self):
        Window.size = (400, 600)
        Window.clearcolor = (0.95, 0.95, 0.95, 1)

        main_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))


        header_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(80), spacing=dp(10))


        logo = Image(
            source='Gallery/University-of-Kabianga.jpg',
            size_hint=(None, None),
            size=(dp(60), dp(60)),
            pos_hint={'center_y': 0.5}
        )
        header_layout.add_widget(logo)


        title_layout = BoxLayout(orientation='vertical', size_hint_x=1)
        title = Label(
            text="[b]University of Kabianga[/b]",
            size_hint_y=None,
            height=dp(30),
            font_size=dp(20),
            
            color=(0.2, 0.2, 0.2, 1),
            halign='left',
            valign='bottom',
            markup=True
        )
        subtitle = Label(
            text="[color=000000][b]FAQ Chatbot[/b][/color]",
            size_hint_y=None,
            height=dp(25),
            font_size=dp(14),
            color=(0.4, 0.4, 0.4, 1),
            halign='left',
            valign='top',
            markup=True
        )
        title_layout.add_widget(title)
        title_layout.add_widget(subtitle)
        header_layout.add_widget(title_layout)

        main_layout.add_widget(header_layout)

        
        self.chat_layout = ChatLayout(orientation='vertical', size_hint_y=None, spacing=dp(5))
        self.chat_layout.bind(minimum_height=self.chat_layout.setter('height'))

        self.scroll_view = ScrollView(size_hint=(1, None), do_scroll_x=False, do_scroll_y=True)
        self.scroll_view.add_widget(self.chat_layout)
        
        self.scroll_view.height = Window.height - dp(80) - dp(50) - dp(20)
        Window.bind(size=self._update_scroll_height)
        main_layout.add_widget(self.scroll_view)

        
        input_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(5))
        self.text_input = TextInput(
            hint_text="Ask a questions like admission, locations, hostels, fees...",
            multiline=False,
            size_hint_x=0.8,
            font_size=dp(16),

        )
        self.text_input.bind(on_text_validate=self.send_message)

        send_button = Button(
            text="Send",
            size_hint_x=0.2,
            background_color=(0.2, 0.6, 1, 1),
            color=(1, 1, 1, 1),
            font_size=dp(16)
        )
        send_button.bind(on_press=self.send_message)

        input_layout.add_widget(self.text_input)
        input_layout.add_widget(send_button)
        main_layout.add_widget(input_layout)


        self.add_message("Hello there! \nThis is the University of Kabianga FAQ chatbot. \nHow can I help you today?", is_user=False)

        return main_layout

    def send_message(self, instance):
        user_message = self.text_input.text.strip()
        if user_message:
            self.add_message(user_message, is_user=True)
            response = get_response(user_message)
            self.add_message(response, is_user=False)
            self.text_input.text = ""

    def add_message(self, text, is_user=False):
        bubble = ChatBubble(text, is_user=is_user)
        self.chat_layout.add_widget(bubble)
        
        self.chat_layout._trigger_layout()
        
        self.scroll_view.scroll_y = 0

    def _update_scroll_height(self, instance, value):
        self.scroll_view.height = Window.height - dp(80) - dp(50) - dp(20)

if __name__ == '__main__':
    UOKChatbot().run()